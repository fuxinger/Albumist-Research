import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUN = Path(__file__).with_name('run_checkout.py')
FIXTURE = '''import argparse,json,pathlib,sys
p=argparse.ArgumentParser();p.add_argument('--root');p.add_argument('--list',action='store_true');p.add_argument('--profile');p.add_argument('--out');p.add_argument('--jobs');p.add_argument('--timeout');a=p.parse_args()
if a.list:
 print(json.dumps({'profiles':{'all':['a','b']},'stages':{'a':{},'b':{}}}));sys.exit(0)
out=pathlib.Path(a.out);out.mkdir();mode=pathlib.Path(a.root,'mode').read_text();print('X'*1000000)
if mode=='missing':sys.exit(1)
records=[{'id':'a','status':'PASS'},{'id':'b','status':'PASS' if mode!='blocked' else 'BLOCKED'}]
if mode=='omitted':records.pop()
(out/'pipeline.json').write_text(json.dumps({'profile':'all','omitted':[],'stages':records}));sys.exit(int(mode=='blocked'))
'''

class CheckoutTests(unittest.TestCase):
    def run_case(self, mode, expected_rc, wrong_pin=False, dirty=False):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);root=base/'repo';root.mkdir();out=base/'out'
            def git(*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
            git('init','-q');git('config','user.name','Fixture');git('config','user.email','fixture@example.invalid')
            script=root/'research/testsuite/pipeline.py';script.parent.mkdir(parents=True);script.write_text(FIXTURE)
            (root/'mode').write_text(mode);git('add','.');git('commit','-qm','fixture');head=git('rev-parse','HEAD')
            if dirty:(root/'untracked').write_text('dirty')
            result=subprocess.run([sys.executable,str(RUN),'--checkout',str(root),'--expected-head','0'*40 if wrong_pin else head,'--out',str(out)],capture_output=True,text=True)
            self.assertEqual(result.returncode,expected_rc,result.stderr)
            if wrong_pin or dirty:
                self.assertFalse(out.exists());return
            self.assertLess(len(result.stdout),1500)
            s=json.loads(result.stdout);self.assertEqual(s,json.loads((out/'summary.json').read_text()));self.assertEqual(s['pass'],expected_rc==0)
            m=out/'manifest.json';self.assertEqual(s['manifest_sha256'],hashlib.sha256(m.read_bytes()).hexdigest())
            for path,entry in json.loads(m.read_text()).items():
                b=(out/path).read_bytes();self.assertEqual(entry,{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
            self.assertGreater((out/'execution.log').stat().st_size,1000000)
            if mode=='blocked':self.assertEqual(s['counts']['BLOCKED'],1);self.assertFalse(s['errors'])
            if mode in ('omitted','missing'):self.assertTrue(s['errors'])
    def test_complete(self):self.run_case('complete',0)
    def test_blocked(self):self.run_case('blocked',1)
    def test_omitted(self):self.run_case('omitted',1)
    def test_missing(self):self.run_case('missing',1)
    def test_wrong_pin(self):self.run_case('complete',2,wrong_pin=True)
    def test_dirty(self):self.run_case('complete',2,dirty=True)

if __name__=='__main__':unittest.main(verbosity=2)
