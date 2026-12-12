import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger,digest
from release_policy import shadow_decision,snapshot,inspect_snapshot
from test_controller_core import task,gate,finish

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.spec=task('a');self.req=dict(spec=digest(self.spec),provider='existing-oracle-cpu',cpu=2,ram_mib=512,disk_mib=100,runtime_s=60,max_cost_microeur=1000)
        self.ev=dict(request=digest(self.req),observed=100,expires=200,deadline=500,reviewed=True,existing_host=True,no_upgrade=True,exclusive_idle=True,available_cpu=8,available_ram_mib=4096,available_disk_mib=1000,reserve_disk_mib=500,credit_microeur=2000,reserve_credit_microeur=500,remaining_envelope_microeur=1000,bounded_cost_microeur=100)
    def decision(self): return shadow_decision(self.spec,self.req,self.ev,evidence_pin=digest(self.ev),now=110)
    def blocked(self, **kw):
        self.ev.update(kw);self.assertEqual(self.decision()['state'],'BLOCKED')
    def test_valid_no_dispatch(self): self.assertEqual(self.decision(),dict(state='SHADOW_ELIGIBLE',reason='fixture contract satisfied',dispatch_authorized=False))
    def test_stale(self): self.blocked(expires=110)
    def test_future(self): self.blocked(observed=111)
    def test_unknown_credit(self): self.blocked(credit_microeur=None)
    def test_credit_reserve(self): self.blocked(credit_microeur=599)
    def test_envelope(self): self.blocked(remaining_envelope_microeur=99)
    def test_cost_max(self): self.blocked(bounded_cost_microeur=1001)
    def test_disk(self): self.blocked(available_disk_mib=599)
    def test_cpu(self): self.blocked(available_cpu=1)
    def test_ram(self): self.blocked(available_ram_mib=511)
    def test_deadline(self): self.blocked(deadline=169)
    def test_active_writer(self): self.blocked(exclusive_idle=False)
    def test_upgrade(self): self.blocked(no_upgrade=False)
    def test_bool_capacity(self): self.blocked(available_cpu=True)
    def test_wrong_evidence_pin(self): self.assertEqual(shadow_decision(self.spec,self.req,self.ev,evidence_pin='0'*64,now=110)['state'],'BLOCKED')
    def test_other_provider(self):
        self.req['provider']='kaggle';self.ev['request']=digest(self.req);self.assertEqual(self.decision()['state'],'BLOCKED')
    def test_changed_request(self):
        self.req['cpu']=1;self.assertEqual(self.decision()['state'],'BLOCKED')

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name);self.l=Ledger(self.p/'live.db');self.addCleanup(self.l.close)
        self.a=task('a');self.l.install_plan([self.a]);finish(self.l,self.l.claim({'a':gate(self.a)},now=100));self.dest=self.p/'backup.db'
    def test_readonly_recovery(self):
        m=snapshot(self.l,self.dest);self.assertEqual(inspect_snapshot(self.dest,m),dict(states={'a':'VERIFIED'},activation_authorized=False))
    def test_no_overwrite(self):
        self.dest.write_bytes(b'old')
        with self.assertRaises(ValueError):snapshot(self.l,self.dest)
        self.assertEqual(self.dest.read_bytes(),b'old')
    def test_dangling_symlink(self):
        self.dest.symlink_to(self.p/'absent')
        with self.assertRaises(ValueError):snapshot(self.l,self.dest)
        self.assertFalse((self.p/'absent').exists())
    def test_tamper(self):
        m=snapshot(self.l,self.dest);self.dest.write_bytes(b'bad')
        with self.assertRaises(ValueError):inspect_snapshot(self.dest,m)
    def test_active_transaction(self):
        with self.l.tx():
            with self.assertRaises(ValueError):snapshot(self.l,self.dest)
        self.assertFalse(self.dest.exists())

if __name__=='__main__':unittest.main()
