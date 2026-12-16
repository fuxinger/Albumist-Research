import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import mission_control_v38 as v


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name)
        self.old={'index.html':b'old html','server.py':b'old server',v.CACHE:b'old cache'}
        self.new={'index.html':b'new html','server.py':b'new server','oracle_pipeline.py':b'module','github_linux.py':b'linux module',v.CACHE:b'new cache'}
        v.replace_set(self.d,self.old);self.calls=[];self.running=False

    def stop(self):self.calls.append('stop')
    def start(self):self.calls.append('start');self.running=(self.d/'server.py').read_bytes()==self.new['server.py']
    def check(self,new):
        self.calls.append('check-new' if new else 'check-old')
        if self.running!=new:raise ValueError('loaded backend mismatch')
        for n,b in (self.new if new else self.old).items():
            if b is None:self.assertFalse((self.d/n).exists())
            else:self.assertEqual((self.d/n).read_bytes(),b)
    def restored(self):
        self.check(False)
        for n in ('oracle_pipeline.py','github_linux.py'):self.assertFalse((self.d/n).exists())
    def tx(self,check=None,before=lambda:None,after=lambda:None):
        v.transaction(self.d,self.old,self.new,self.stop,self.start,check or self.check,before,after)

    def test_success(self):
        self.tx();self.assertEqual(self.calls,['check-new','stop','start','check-new'])
    def test_watchdog_already_started(self):
        self.running=True;self.tx();self.assertEqual(self.calls,['check-new'])
    def test_install_executable_last(self):
        original=v.atomic;order=[]
        def write(p,b):order.append(p.name);original(p,b)
        with patch.object(v,'atomic',side_effect=write):self.tx()
        self.assertEqual(order,['oracle_pipeline.py','github_linux.py','index.html',v.CACHE,'server.py'])
    def test_http_failure_rollback(self):
        def check(new):
            if new:raise ValueError('synthetic HTTP failure')
            self.check(False)
        with self.assertRaises(ValueError):self.tx(check=check)
        self.restored()
    def test_post_gate_rollback(self):
        def after():raise ValueError('reserve lost')
        with self.assertRaises(ValueError):self.tx(after=after)
        self.restored()
    def test_pre_gate_no_change(self):
        def before():raise ValueError('stale')
        with self.assertRaises(ValueError):self.tx(before=before)
        self.assertEqual(self.calls,[]);self.restored()
    def test_partial_write_rollback(self):
        original=v.atomic
        def fail(p,b):
            if p.name=='server.py' and b==b'new server':raise OSError('synthetic disk error')
            original(p,b)
        with patch.object(v,'atomic',side_effect=fail),self.assertRaises(OSError):self.tx()
        self.restored()
    def test_15_minute_health_cadence(self):
        now=dt.datetime(2026,12,16,3,0,tzinfo=v.UTC)
        for age in (0,180,784,900,960):
            v.health_gate({'status':'READY','time':(now-dt.timedelta(seconds=age)).isoformat()},now)
        for age in (-1,961):
            with self.assertRaises(ValueError):v.health_gate({'status':'READY','time':(now-dt.timedelta(seconds=age)).isoformat()},now)
        with self.assertRaises(ValueError):v.health_gate({'status':'UNKNOWN'},now)
    def test_symlink_rejected(self):
        p=self.d/'bad';p.symlink_to(self.d/'index.html')
        with self.assertRaises(ValueError):v.owned(p)
    def test_absent_old_cache_restored_as_absent(self):
        self.old[v.CACHE]=None;(self.d/v.CACHE).unlink()
        def after():raise ValueError('synthetic post gate failure')
        with self.assertRaises(ValueError):self.tx(after=after)
        self.restored()
    def test_old_stale_cache_not_install_blocker(self):
        seen=[]
        old=dict(schema='albumist-mission-control-v2',master=dict(logical_cpus=8,memory_total_gib=48),corpus={},test_track={},test_evidence=[],queue=None,receipts=None,providers={},cache_utc=None)
        def req(port,path,*a,**kw):
            seen.append(path)
            if path in ('/api/queue','/api/receipts'):raise AssertionError('old stale cache endpoint')
            if path.startswith('/?') or path=='/':return b'old html'
            if path=='/health':return json.dumps(dict(service='albumist-mission-control-v2')).encode()
            if path=='/api/overview':return json.dumps(old).encode()
            return b''
        with patch.object(v,'request',side_effect=req),patch.dict(v.OLD,{'index.html':v.blob(b'old html')}):v.check_http(8765,False)
        self.assertNotIn('/api/queue',seen);self.assertNotIn('/api/receipts',seen)


if __name__=='__main__':unittest.main()
