import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import mission_control_v36 as v


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name)
        self.old={'index.html':b'old html','server.py':b'old server',v.CACHE:b'old cache'}
        self.new={'index.html':b'new html','server.py':b'new server','oracle_pipeline.py':b'module',v.CACHE:b'new cache'}
        v.replace_set(self.d,self.old);self.calls=[]

    def stop(self):self.calls.append('stop')
    def start(self):self.calls.append('start')
    def check(self,new):
        self.calls.append('check-new' if new else 'check-old')
        for n,b in (self.new if new else self.old).items():self.assertEqual((self.d/n).read_bytes(),b)
        if not new:self.assertFalse((self.d/'oracle_pipeline.py').exists())
    def run_tx(self,check=None,before=lambda:None,after=lambda:None):
        v.transaction(self.d,self.old,self.new,self.stop,self.start,check or self.check,before,after)

    def test_success(self):
        self.run_tx();self.assertEqual(self.calls,['stop','start','check-new'])
    def test_http_failure_rollback(self):
        def check(new):
            if new:raise ValueError('synthetic HTTP failure')
            self.check(False)
        with self.assertRaises(ValueError):self.run_tx(check=check)
        self.check(False);self.assertEqual(self.calls[:5],['stop','start','stop','start','check-old'])
    def test_post_gate_rollback(self):
        def after():raise ValueError('reserve lost')
        with self.assertRaises(ValueError):self.run_tx(after=after)
        self.check(False)
    def test_pre_gate_no_change(self):
        def before():raise ValueError('stale')
        with self.assertRaises(ValueError):self.run_tx(before=before)
        self.assertEqual(self.calls,[]);self.check(False)
    def test_partial_write_rollback(self):
        atomic=v.atomic
        def fail(p,b):
            if p.name=='server.py' and b==b'new server':raise OSError('synthetic disk error')
            atomic(p,b)
        with patch.object(v,'atomic',side_effect=fail),self.assertRaises(OSError):self.run_tx()
        self.check(False)
    def test_stale_health(self):
        now=dt.datetime(2026,12,16,3,0,tzinfo=v.UTC)
        v.health_gate({'status':'READY','time':now.isoformat()},now)
        for age in (-1,181):
            with self.assertRaises(ValueError):v.health_gate({'status':'READY','time':(now-dt.timedelta(seconds=age)).isoformat()},now)
        with self.assertRaises(ValueError):v.health_gate({'status':'UNKNOWN'},now)
    def test_symlink_rejected(self):
        p=self.d/'bad';p.symlink_to(self.d/'index.html')
        with self.assertRaises(ValueError):v.owned(p)


if __name__=='__main__':unittest.main()
