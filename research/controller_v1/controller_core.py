"""Offline technical pilot only. No dispatch, provider, media or credential access."""
import contextlib
import hashlib
import json
import re
import sqlite3
import time
import uuid

HEX = re.compile(r"[0-9a-f]{64}\Z")
ID = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
ACTIVE = ('CLAIMED', 'LAUNCHED', 'UNKNOWN', 'TERMINAL')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def validate_plan(plan):
    require(type(plan) is list and 0 < len(plan) <= 10000, 'plan bounds')
    by, identities = {}, set()
    for t in plan:
        require(type(t) is dict and set(t) == {'id', 'purpose', 'code', 'input', 'config', 'deps', 'scope'}, 'task fields')
        require(type(t['id']) is str and ID.fullmatch(t['id']) and t['id'] not in by, 'task id')
        require(type(t['purpose']) is str and 0 < len(t['purpose']) <= 256, 'purpose')
        require(t['scope'] == 'synthetic-technical-only', 'scope')
        require(all(type(t[k]) is str and HEX.fullmatch(t[k]) for k in ('code', 'input', 'config')), 'pins')
        require(type(t['deps']) is list and all(type(d) is str for d in t['deps']) and len(set(t['deps'])) == len(t['deps']), 'dependencies')
        identity = digest({k: t[k] for k in ('purpose', 'code', 'input', 'config', 'scope')})
        require(identity not in identities, 'duplicate experiment identity')
        identities.add(identity)
        by[t['id']] = t
    remaining = {k: len(v['deps']) for k, v in by.items()}
    children = {k: [] for k in by}
    for k, t in by.items():
        for d in t['deps']:
            require(d in by, 'unknown dependency')
            children[d].append(k)
    ready = [k for k, n in remaining.items() if not n]
    visited = 0
    while ready:
        k = ready.pop(); visited += 1
        for c in children[k]:
            remaining[c] -= 1
            if not remaining[c]: ready.append(c)
    require(visited == len(by), 'dependency cycle')
    return by


class Ledger:
    """Single local SQLite authority. Trusted caller, not an auth boundary."""
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=5, isolation_level=None)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, spec TEXT NOT NULL, state TEXT NOT NULL,
            attempt TEXT UNIQUE, receipt TEXT, evidence TEXT);
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, task TEXT NOT NULL REFERENCES tasks(id),
            state TEXT NOT NULL, detail TEXT NOT NULL);
        ''')

    def close(self): self.db.close()

    @contextlib.contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction: self.db.execute('ROLLBACK')
            raise

    def event(self, task, state, detail):
        self.db.execute('INSERT INTO events(task,state,detail) VALUES (?,?,?)', (task,state,canonical(detail)))

    def install_plan(self, plan):
        by = validate_plan(plan)
        pin = digest([by[k] for k in sorted(by)])
        with self.tx():
            old = self.db.execute("SELECT value FROM meta WHERE key='plan'").fetchone()
            if old:
                require(old[0] == pin, 'plan change requires reviewed migration')
                return pin
            require(self.db.execute('SELECT COUNT(*) FROM tasks').fetchone()[0] == 0, 'unbound history')
            for k, t in sorted(by.items()):
                self.db.execute('INSERT INTO tasks(id,spec,state) VALUES (?,?,?)',(k,canonical(t),'PENDING'))
                self.event(k,'PENDING',{})
            self.db.execute("INSERT INTO meta VALUES ('plan',?)",(pin,))
        return pin

    def snapshot(self):
        return {k:s for k,s in self.db.execute('SELECT id,state FROM tasks ORDER BY id')}

    def dependencies_ready(self, spec, states):
        return all(states[d] == 'VERIFIED' for d in spec['deps'])

    def check_plan(self):
        """Detect accidental plan drift; the database is not an external trust anchor."""
        require(self.db.in_transaction, 'plan check requires transaction')
        rows = self.db.execute('SELECT id,spec FROM tasks ORDER BY id').fetchall()
        plan = [json.loads(raw) for _,raw in rows]
        by = validate_plan(plan)
        require([k for k,_ in rows] == sorted(by), 'plan row identity')
        stored = self.db.execute("SELECT value FROM meta WHERE key='plan'").fetchone()
        require(stored is not None and stored[0]==digest([by[k] for k in sorted(by)]), 'plan integrity')
        return stored[0]

    def claim(self, preflight, *, now=None):
        """Return a durable reservation, never launch anything. Gates are test assertions."""
        now = time.time() if now is None else now
        require(type(preflight) is dict, 'preflight schema')
        with self.tx():
            self.check_plan()
            if self.db.execute('SELECT 1 FROM tasks WHERE state IN (?,?,?,?)', ACTIVE).fetchone(): return None
            states = self.snapshot()
            for k, raw in self.db.execute("SELECT id,spec FROM tasks WHERE state='PENDING' ORDER BY id").fetchall():
                spec = json.loads(raw)
                if not self.dependencies_ready(spec, states): continue
                gate = preflight.get(k, {})
                # Explicitly bound to exact spec; fresh bounded technical clearance.
                if not (type(gate) is dict and gate.get('spec') == digest(spec) and gate.get('reviewed') is True
                        and gate.get('cost_ok') is True and gate.get('resources_ok') is True
                        and type(gate.get('valid_until')) in (int,float)
                        and now < gate['valid_until'] <= now+300): continue
                attempt = uuid.uuid4().hex
                self.db.execute("UPDATE tasks SET state='CLAIMED',attempt=? WHERE id=?",(attempt,k))
                self.event(k,'CLAIMED',{'attempt':attempt})
                return {'id':k,'attempt':attempt,'spec':spec}
        return None

    def move(self, task, attempt, before, after, detail):
        row = self.db.execute('SELECT state,attempt FROM tasks WHERE id=?',(task,)).fetchone()
        require(row is not None and row[0] in before and row[1] == attempt, 'state or attempt mismatch')
        self.db.execute('UPDATE tasks SET state=? WHERE id=?',(after,task))
        self.event(task,after,detail)

    def launched(self, task, attempt):
        with self.tx(): self.move(task,attempt,('CLAIMED',),'LAUNCHED',{})

    def uncertain(self, task, attempt):
        with self.tx(): self.move(task,attempt,('CLAIMED','LAUNCHED'),'UNKNOWN',{})

    def terminal(self, task, attempt, receipt):
        """Metadata contract only; actual provider authenticity requires an adapter."""
        with self.tx():
            row = self.db.execute('SELECT spec FROM tasks WHERE id=?',(task,)).fetchone()
            require(row is not None and type(receipt) is dict, 'receipt')
            require(set(receipt)=={'task','attempt','spec','outcome','artifact'}, 'receipt fields')
            require(receipt['task']==task and receipt['attempt']==attempt and receipt['spec']==digest(json.loads(row[0])), 'receipt binding')
            require(receipt['outcome'] in ('PASS','FAIL') and type(receipt['artifact']) is str and HEX.fullmatch(receipt['artifact']), 'receipt outcome')
            self.move(task,attempt,('LAUNCHED','UNKNOWN'),'TERMINAL',{'receipt':digest(receipt)})
            self.db.execute('UPDATE tasks SET receipt=? WHERE id=?',(canonical(receipt),task))

    def verify(self, task, attempt, evidence):
        """Trusted independent evidence assertion; not actual scientific acceptance."""
        with self.tx():
            row = self.db.execute('SELECT receipt FROM tasks WHERE id=?',(task,)).fetchone()
            require(row is not None and row[0] is not None and type(evidence) is dict, 'missing evidence')
            receipt = json.loads(row[0])
            require(set(evidence)=={'receipt','artifact','independent'} and evidence['receipt']==digest(receipt)
                    and evidence['artifact']==receipt['artifact'] and evidence['independent'] is True, 'evidence mismatch')
            final = 'VERIFIED' if receipt['outcome']=='PASS' else 'FAILED'
            self.move(task,attempt,('TERMINAL',),final,{'evidence':digest(evidence)})
            self.db.execute('UPDATE tasks SET evidence=? WHERE id=?',(canonical(evidence),task))

    def backup(self, destination):
        """SQLite consistent snapshot; caller must select authorized storage."""
        with contextlib.closing(sqlite3.connect(destination)) as target:
            self.db.backup(target)
            require(target.execute('PRAGMA integrity_check').fetchone()[0]=='ok', 'backup integrity')
