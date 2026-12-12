"""Offline result integrity and durable publication pilot; no network or dispatch."""
import hashlib
import json
import os
import stat
from controller_core import Ledger, HEX, canonical, digest, require

MAX_BYTES = 65536


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate JSON key')
        obj[key] = value
    return obj


def read_artifact(root_fd, pin):
    require(type(pin) is str and HEX.fullmatch(pin), 'artifact pin')
    fd = os.open(pin + '.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
    with os.fdopen(fd, 'rb') as f:
        before = os.fstat(f.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_size <= MAX_BYTES, 'artifact type/size')
        data = f.read(MAX_BYTES + 1)
        after = os.fstat(f.fileno())
        require(len(data) <= MAX_BYTES and len(data) == before.st_size == after.st_size
                and before.st_mtime_ns == after.st_mtime_ns and before.st_ctime_ns == after.st_ctime_ns, 'artifact changed')
    require(hashlib.sha256(data).hexdigest() == pin, 'artifact digest')
    return data, json.loads(data, object_pairs_hook=unique_fields)


class EvidenceLedger(Ledger):
    """Same ledger transaction; trusted local fixture caller, not authentication."""
    def __init__(self, path):
        super().__init__(path)
        self.db.execute('''CREATE TABLE IF NOT EXISTS outbox(
            id TEXT PRIMARY KEY, task TEXT UNIQUE NOT NULL REFERENCES tasks(id),
            payload TEXT NOT NULL, artifact_bytes BLOB NOT NULL, ack TEXT)''')
        require({r[1] for r in self.db.execute("PRAGMA table_info(outbox)")} ==
                {'id','task','payload','artifact_bytes','ack'}, 'outbox migration required')
        self.db.execute('''CREATE TRIGGER IF NOT EXISTS require_result_outbox
            BEFORE UPDATE OF state ON tasks WHEN NEW.state IN ('VERIFIED','FAILED')
            AND NOT EXISTS (SELECT 1 FROM outbox WHERE task=NEW.id)
            BEGIN SELECT RAISE(ABORT,'verified artifact outbox required'); END''')
        require(not self.db.execute("SELECT 1 FROM tasks WHERE state IN ('VERIFIED','FAILED') AND id NOT IN (SELECT task FROM outbox)").fetchone(), 'legacy verification migration required')

    def verify(self, task, attempt, evidence):
        raise ValueError('artifact verification required')

    def verify_artifact(self, task, attempt, evidence, root_fd, config):
        with self.tx():
            row = self.db.execute('SELECT spec,state,attempt,receipt FROM tasks WHERE id=?',(task,)).fetchone()
            require(row is not None and row[1]=='TERMINAL' and row[2]==attempt and row[3], 'not terminal attempt')
            spec, receipt = json.loads(row[0]), json.loads(row[3])
            require(receipt['task']==task and receipt['attempt']==attempt and receipt['spec']==digest(spec), 'receipt identity')
            require(type(evidence) is dict and set(evidence)=={'receipt','artifact','independent'}
                    and evidence['receipt']==digest(receipt) and evidence['artifact']==receipt['artifact']
                    and evidence['independent'] is True, 'review assertion mismatch')
            require(type(config) is dict and set(config)=={'schema','expected_controls'}
                    and config['schema']=='synthetic-controls-config-v1' and digest(config)==spec['config'], 'configuration identity')
            require(type(config['expected_controls']) is int and 0 < config['expected_controls'] <= 100000, 'expected count')
            data, result = read_artifact(root_fd, receipt['artifact'])
            require(type(result) is dict and set(result)=={'schema','task','attempt','spec','outcome','controls_passed','controls_total'}, 'result schema')
            require(result['schema']=='synthetic-controls-v1' and all(result[k]==receipt[k] for k in ('task','attempt','spec','outcome')), 'result identity')
            passed, total = result['controls_passed'], result['controls_total']
            require(type(passed) is int and type(total) is int and 0 <= passed <= total <= 100000 and total==config['expected_controls'], 'control counts')
            require((receipt['outcome']=='PASS') == (passed==total), 'outcome inconsistent')
            final = 'VERIFIED' if passed==total else 'FAILED'
            payload = dict(schema='technical-publication-v1',task=task,attempt=attempt,spec=receipt['spec'],
                           receipt=digest(receipt),artifact=receipt['artifact'],state=final,controls_passed=passed,controls_total=total)
            key = digest(payload)
            self.db.execute('INSERT INTO outbox(id,task,payload,artifact_bytes) VALUES (?,?,?,?)',(key,task,canonical(payload),data))
            self.move(task,attempt,('TERMINAL',),final,{'evidence':digest(evidence),'publication':key})
            self.db.execute('UPDATE tasks SET evidence=? WHERE id=?',(canonical(evidence),task))
            return key

    def pending(self):
        return [(key,json.loads(raw)) for key,raw in self.db.execute('SELECT id,payload FROM outbox WHERE ack IS NULL ORDER BY id')]

    def retained_artifact(self, key):
        row = self.db.execute('SELECT payload,artifact_bytes FROM outbox WHERE id=?',(key,)).fetchone()
        require(row is not None, 'unknown publication')
        require(hashlib.sha256(row[1]).hexdigest()==json.loads(row[0])['artifact'], 'stored artifact digest')
        return row[1]

    def acknowledge(self, key, readback):
        """Caller supplies exact readback; authentic remote readback is a future adapter."""
        with self.tx():
            row = self.db.execute('SELECT payload,ack FROM outbox WHERE id=?',(key,)).fetchone()
            require(row is not None and digest(readback)==key and canonical(readback)==row[0], 'publication mismatch')
            require(row[1] is None or row[1]==key, 'conflicting acknowledgement')
            self.retained_artifact(key)
            self.db.execute('UPDATE outbox SET ack=? WHERE id=?',(key,key))
