"""Local synthetic-only tests of exact A138 installer; never contact providers."""
import datetime as dt, importlib.util, io, json, os, pathlib, signal, sys, tempfile, types, unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from types import SimpleNamespace as NS
sys.modules['telemetry']=NS(DEADLINE=dt.datetime(2027,1,6,tzinfo=dt.timezone.utc),REMOTE='synthetic',SSH='fixture',BRANCH=b'refs/heads/main')
sys.modules['dulwich']=NS(porcelain=NS())
sys.modules['dulwich.client']=NS(get_transport_and_path=lambda *a,**k:None)
spec=importlib.util.spec_from_file_location('v33',pathlib.Path(__file__).with_name('mission_control_visual_v33.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
old=b'<html>old</html>';new=b'<html>new /api/overview desktop-map mobile-map id="collaboration" id="a137-panel"</html>';server=b'backend never touched'
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=pathlib.Path(self.tmp.name);self.d=self.r/'mission-control-v1';self.d.mkdir();self.p=self.d/'index.html';self.p.write_bytes(old);self.s=self.d/'server.py';self.s.write_bytes(server);self.events=[];self.receipts=[];self.wrong_head=False;self.stop_clone=False;self.bad_new=False;self.fail_new=False;self.kill_new=False;self.publish_fail=False;self.reserve_fail_at=None;self.reserve_calls=0
  def clone(remote,root,branch,ssh_command):
   self.events.append(('clone',branch));p=pathlib.Path(root)/'mission-control';p.mkdir(parents=True);(p/'index-v32.html').write_bytes(b'wrong' if self.bad_new else new)
   if self.stop_clone:(self.r/'a138.stop').touch()
   return NS(head=lambda: b'0'*40 if self.wrong_head else m.CANDIDATE.encode(),close=lambda:None)
  def check(expected):
   self.events.append(('http',expected));self.assertEqual(m.blob(self.p.read_bytes()),expected)
   if expected==m.NEW and self.kill_new:os.kill(os.getpid(),signal.SIGTERM)
   if expected==m.NEW and self.fail_new:raise ValueError('HTTP fixture failed')
   return 8
  def publish(out):
   if self.publish_fail:raise OSError('synthetic receipt transport failure')
   self.receipts.append(out)
  def gate():
   m.need(not any((self.r/n).exists() or (self.r/n).is_symlink() for n in ('a136.stop','a138.stop')),'stop')
  def reserve():
   self.reserve_calls+=1
   if self.reserve_calls==self.reserve_fail_at:raise ValueError("synthetic reserve failure")
  patches=patch.multiple(m,R=self.r,D=self.d,OLD=m.blob(old),NEW=m.blob(new),SERVER=m.blob(server),porcelain=NS(clone=clone),check=check,publish=publish,gate=gate,reserve=reserve)
  patches.start();self.addCleanup(patches.stop)
  self.addCleanup(os.umask,os.umask(0o077))
 def run_main(self):
  with redirect_stdout(io.StringIO()):m.main()
 def unchanged(self):self.assertEqual(self.p.read_bytes(),old);self.assertEqual(self.s.read_bytes(),server);self.assertFalse(self.receipts)
 def test_success(self):
  self.run_main();self.assertEqual(self.p.read_bytes(),new);self.assertEqual(self.s.read_bytes(),server);self.assertEqual((self.d/'visual-v33-backup/index-v32.html').read_bytes(),old);self.assertEqual(self.receipts[0]['checks'],16);self.assertFalse(self.receipts[0]['web_service_restarted'])
 def test_http_failure_rolls_back(self):
  self.fail_new=True
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged();self.assertEqual(self.events[-1],('http',m.OLD))
 def test_term_rolls_back(self):
  self.kill_new=True
  with self.assertRaises(InterruptedError):self.run_main()
  self.unchanged()
 def test_stop_at_start(self):
  (self.r/'a136.stop').touch()
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged();self.assertFalse(self.events)
 def test_stop_after_clone(self):
  self.stop_clone=True
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged();self.assertFalse((self.d/'visual-v33-backup').exists())
 def test_wrong_ref(self):
  self.wrong_head=True
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged()
 def test_wrong_blob(self):
  self.bad_new=True
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged()
 def test_bad_backend(self):
  self.s.write_bytes(b'changed')
  with self.assertRaises(ValueError):self.run_main()
  self.assertEqual(self.p.read_bytes(),old);self.assertFalse(self.events)
 def test_backup_prevents_retry(self):
  (self.d/'visual-v33-backup').mkdir()
  with self.assertRaises(FileExistsError):self.run_main()
  self.unchanged()
 def test_receipt_failure_unknown_not_retry(self):
  self.publish_fail=True
  with self.assertRaises(OSError):self.run_main()
  self.assertEqual(self.p.read_bytes(),new);self.assertEqual((self.d/'visual-v33-backup/index-v32.html').read_bytes(),old);self.assertEqual(self.s.read_bytes(),server);self.assertFalse(self.receipts)
  with self.assertRaises(ValueError):self.run_main()
 def test_reserve_before_clone(self):
  self.reserve_fail_at=1
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged();self.assertFalse(self.events)
 def test_reserve_before_write(self):
  self.reserve_fail_at=3
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged()
 def test_reserve_after_write_rolls_back(self):
  self.reserve_fail_at=4
  with self.assertRaises(ValueError):self.run_main()
  self.unchanged();self.assertEqual(self.events[-1],('http',m.OLD))
if __name__=='__main__':unittest.main(verbosity=2)
