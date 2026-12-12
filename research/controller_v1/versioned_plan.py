"""Offline append-only plan evolution with an externally supplied plan pin.
No actual authorization, launch, provider access or live schema migration.
"""
import json
from controller_core import HEX, canonical, digest, require, validate_plan
from unified_archive import UnifiedLedger


def plan_pin(plan):
    by = validate_plan(plan)
    return digest([by[k] for k in sorted(by)])


class VersionedLedger(UnifiedLedger):
    def __init__(self, path, keys, *, legacy_pin, sources_pin, expected_plan):
        require(type(expected_plan) is str and HEX.fullmatch(expected_plan), 'external plan pin')
        self.expected_plan = expected_plan
        super().__init__(path, keys, legacy_pin=legacy_pin, sources_pin=sources_pin)
        self.db.create_function('albumist_versioned_mode', 0, lambda: 1)
        try:
            with self.tx():
                mode = self.db.execute("SELECT value FROM meta WHERE key='versioned_mode'").fetchone()
                if mode is None:
                    require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'populated plan requires reviewed migration')
                    self.db.execute("INSERT INTO meta VALUES ('versioned_mode','v1')")
                else:
                    require(mode[0]=='v1', 'plan version schema')
                self.db.execute('CREATE TABLE IF NOT EXISTS plan_versions(seq INTEGER PRIMARY KEY, pin TEXT UNIQUE NOT NULL, parent TEXT, count INTEGER NOT NULL)')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS versioned_insert_guard BEFORE INSERT ON tasks
                    BEGIN SELECT CASE WHEN albumist_versioned_mode()!=1 THEN RAISE(ABORT,'versioned mode required') END; END''')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS versioned_claim_guard BEFORE UPDATE OF state ON tasks
                    WHEN NEW.state='CLAIMED' BEGIN SELECT CASE WHEN albumist_versioned_mode()!=1 THEN RAISE(ABORT,'versioned mode required') END; END''')
                if self.db.execute("SELECT 1 FROM meta WHERE key='plan'").fetchone():
                    self.check_plan()
        except BaseException:
            self.close()
            raise

    def install_plan(self, plan):
        by = validate_plan(plan)
        pin = plan_pin(plan)
        require(pin == self.expected_plan, 'external plan mismatch')
        with self.tx():
            self.check_history()
            old = self.db.execute("SELECT value FROM meta WHERE key='plan'").fetchone()
            if old:
                self.check_plan()
                return pin
            require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'unbound history')
            require(not self.db.execute('SELECT 1 FROM plan_versions LIMIT 1').fetchone(), 'unbound version history')
            for k,t in sorted(by.items()):
                self.db.execute('INSERT INTO tasks(id,spec,state) VALUES (?,?,?)',(k,canonical(t),'PENDING'))
                self.event(k,'PENDING',{})
            self.db.execute("INSERT INTO meta VALUES ('plan',?)",(pin,))
            self.db.execute('INSERT INTO plan_versions VALUES (1,?,NULL,?)',(pin,len(by)))
            self.check_plan()
        return pin

    def check_plan(self):
        pin = super().check_plan()
        require(pin == self.expected_plan, 'external plan mismatch')
        versions = self.db.execute('SELECT seq,pin,parent,count FROM plan_versions ORDER BY seq').fetchall()
        require(bool(versions), 'missing plan history')
        prev, count = None, 0
        for i,p,parent,n in versions:
            require(i > 0 and parent == prev and n > count and HEX.fullmatch(p), 'version chain')
            prev,count = p,n
        require([v[0] for v in versions]==list(range(1,len(versions)+1)), 'version sequence')
        require(prev==pin and count==self.db.execute('SELECT COUNT(*) FROM tasks').fetchone()[0], 'version head')
        return pin

    def extend_plan(self, plan, *, approved_next_pin):
        """Append only, under a caller-supplied reviewed pin; no claim or launch."""
        by = validate_plan(plan)
        next_pin = plan_pin(plan)
        require(next_pin == approved_next_pin, 'next plan pin mismatch')
        previous = self.expected_plan
        try:
            with self.tx():
                self.check_plan()
                require(not self.db.execute("SELECT 1 FROM tasks WHERE state IN ('CLAIMED','LAUNCHED','UNKNOWN','TERMINAL') LIMIT 1").fetchone(), 'unreconciled active task')
                old = dict(self.db.execute('SELECT id,spec FROM tasks'))
                require(set(old) < set(by) and all(canonical(by[k])==raw for k,raw in old.items()), 'append only')
                for k in sorted(set(by)-set(old)):
                    self.db.execute('INSERT INTO tasks(id,spec,state) VALUES (?,?,?)',(k,canonical(by[k]),'PENDING'))
                    self.event(k,'PENDING',{})
                self.db.execute("UPDATE meta SET value=? WHERE key='plan'",(next_pin,))
                self.db.execute('INSERT INTO plan_versions(pin,parent,count) VALUES (?,?,?)',(next_pin,previous,len(by)))
                self.expected_plan = next_pin
                self.check_plan()
        except BaseException:
            self.expected_plan = previous
            raise
        return next_pin
