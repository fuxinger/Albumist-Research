"""Fresh offline ledger variant; no live migration, dispatch or provider access."""
import json
from controller_core import Ledger, canonical, digest, require
from verified_controls import keys_checked, verify_release


class ProofLedger(Ledger):
    def __init__(self, path, keys):
        keys_checked(keys)
        super().__init__(path)
        self.keys = dict(keys)
        try:
            # Connection marker prevents accidental use of the old class. It is
            # not a security boundary against a privileged database writer.
            self.db.create_function('albumist_proof_mode', 0, lambda: 1)
            with self.tx():
                mode = self.db.execute("SELECT value FROM meta WHERE key='proof_mode'").fetchone()
                if mode is None:
                    require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'legacy migration required')
                    require(not self.db.execute("SELECT 1 FROM sqlite_master WHERE name='outbox'").fetchone(), 'outbox migration required')
                    self.db.execute("INSERT INTO meta VALUES ('proof_mode','fixture-v1')")
                else:
                    require(mode[0]=='fixture-v1', 'unsupported proof mode')
                self.db.execute('''CREATE TABLE IF NOT EXISTS proof_bundles(
                    task TEXT PRIMARY KEY REFERENCES tasks(id), config TEXT NOT NULL,
                    artifact BLOB NOT NULL, worker TEXT NOT NULL, reviewer TEXT NOT NULL,
                    publisher TEXT NOT NULL, verdict TEXT NOT NULL)''')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS proof_mode_required
                    BEFORE UPDATE OF state ON tasks WHEN NEW.state IN ('CLAIMED','VERIFIED','FAILED')
                    BEGIN SELECT CASE WHEN albumist_proof_mode()!=1 THEN RAISE(ABORT,'proof mode required') END; END''')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS proof_bundle_required
                    BEFORE UPDATE OF state ON tasks WHEN NEW.state IN ('VERIFIED','FAILED')
                    AND NOT EXISTS (SELECT 1 FROM proof_bundles WHERE task=NEW.id)
                    BEGIN SELECT RAISE(ABORT,'proof bundle required'); END''')
                require(not self.db.execute("SELECT 1 FROM tasks WHERE state IN ('VERIFIED','FAILED') AND id NOT IN (SELECT task FROM proof_bundles)").fetchone(), 'missing historical proof')
        except BaseException:
            self.close()
            raise

    def verify(self, task, attempt, evidence):
        raise ValueError('signed proof bundle required')

    def verify_bundle(self, task, attempt, config, raw, worker, reviewer, publisher):
        with self.tx():
            self.check_plan()
            row = self.db.execute('SELECT spec,state,attempt,receipt FROM tasks WHERE id=?',(task,)).fetchone()
            require(row is not None and row[1]=='TERMINAL' and row[2]==attempt and row[3], 'not terminal attempt')
            spec, receipt = json.loads(row[0]), json.loads(row[3])
            verdict = verify_release(spec, attempt, config, raw, worker, reviewer, publisher, self.keys)
            require(receipt == {k:verdict[k] for k in ('task','attempt','spec','outcome','artifact')}, 'ledger receipt mismatch')
            self.db.execute('INSERT INTO proof_bundles VALUES (?,?,?,?,?,?,?)', (task,canonical(config),raw,canonical(worker),canonical(reviewer),canonical(publisher),canonical(verdict)))
            final = 'VERIFIED' if verdict['outcome']=='PASS' else 'FAILED'
            self.move(task,attempt,('TERMINAL',),final,{'proof':verdict['proof']})
            self.db.execute('UPDATE tasks SET evidence=? WHERE id=?',(canonical(verdict),task))
            return verdict

    def dependencies_ready(self, spec, states):
        require(self.db.in_transaction, 'proof gate must run inside reservation transaction')
        if not super().dependencies_ready(spec, states): return False
        todo = list(spec['deps'])
        checked = set()
        while todo:
            dep = todo.pop()
            if dep in checked: continue
            if states.get(dep) != 'VERIFIED': return False
            row = self.db.execute('''SELECT t.spec,t.attempt,t.receipt,t.evidence,b.config,b.artifact,b.worker,b.reviewer,b.publisher,b.verdict
                FROM tasks t JOIN proof_bundles b ON t.id=b.task WHERE t.id=?''',(dep,)).fetchone()
            if row is None: return False
            try:
                parent, attempt, receipt, evidence, config, raw, worker, reviewer, publisher, stored = row
                parent = json.loads(parent)
                verdict = verify_release(parent, attempt, json.loads(config), raw, json.loads(worker), json.loads(reviewer), json.loads(publisher), self.keys)
                if not (parent['id']==dep and verdict['outcome']=='PASS' and verdict==json.loads(stored)==json.loads(evidence)
                        and json.loads(receipt)=={k:verdict[k] for k in ('task','attempt','spec','outcome','artifact')}): return False
                checked.add(dep)
                todo.extend(parent['deps'])
            except (ValueError, KeyError, TypeError, RecursionError):
                return False
        return True
