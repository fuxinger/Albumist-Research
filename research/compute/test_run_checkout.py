import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUN = Path(__file__).with_name('run_checkout.py')
FIXTURE = '''import argparse,json,pathlib,sys
p=argparse.ArgumentParser();p.add_argument('--root');p.add_argument('--list',action='store_true');p.add_argument('--profile');p.add_argument('--out');p.add_argument('--jobs');p.add_argument('--timeout');p.add_argument('--prepared');p.add_argument('--resume');p.add_argument('--delta');p.add_argument('--source');p.add_argument('--pin');a=p.parse_args()
mode=pathlib.Path(a.root,'mode').read_text();archive=mode.startswith('archive');names=['archive-replay','archive-fresh'] if archive else ['a','b']
if a.list:
 print(json.dumps({'profiles':{'all':names},'stages':{n:{} for n in names}}));sys.exit(0)
out=pathlib.Path(a.out);out.mkdir();mode=pathlib.Path(a.root,'mode').read_text();print('X'*1000000)
if mode=='missing':sys.exit(1)
records=[{'id':names[0],'status':'PASS'},{'id':names[1],'status':'PASS' if mode!='blocked' else 'BLOCKED'}]
if archive:
 if a.prepared is None:records.insert(0,{'id':'prepare','status':'BLOCKED' if mode=='archive-blocked' else 'PASS'})
 if a.source is None or a.pin is None:records.insert(0,{'id':'restore-source','status':'PASS'})
 if mode=='archive-unknown':records.insert(0,{'id':'unknown','status':'PASS'})
 if mode=='archive-missing':records=[r for r in records if r['id']!='prepare']
 if mode=='archive-provided' and not all((a.prepared,a.resume,a.delta,a.source,a.pin)):sys.exit(1)
if mode=='omitted':records.pop()
(out/'pipeline.json').write_text(json.dumps({'profile':'all','omitted':[],'stages':records}));sys.exit(int(mode in ('blocked','archive-blocked')))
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
            extra=[]
            if mode=='archive-provided':
                for key in ('prepared','resume','delta','source','pin'):extra.extend(['--'+key,str(base/key)])
            result=subprocess.run([sys.executable,str(RUN),'--checkout',str(root),'--expected-head','0'*40 if wrong_pin else head,'--out',str(out)]+extra,capture_output=True,text=True)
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
            if mode in ('omitted','missing','archive-unknown','archive-missing'):self.assertTrue(s['errors'])
            if mode=='archive-complete':self.assertEqual(s['auxiliary'],{'prepare':'PASS','restore-source':'PASS'});self.assertEqual(s['counts']['PASS'],2)
            if mode=='archive-provided':self.assertEqual(s['auxiliary'],{});self.assertEqual(s['counts']['PASS'],2)
            if mode=='archive-blocked':self.assertEqual(s['auxiliary']['prepare'],'BLOCKED');self.assertFalse(s['errors']);self.assertEqual(s['counts']['PASS'],2)
    def test_archive_complete(self):self.run_case('archive-complete',0)
    def test_archive_provided(self):self.run_case('archive-provided',0)
    def test_archive_blocked(self):self.run_case('archive-blocked',1)
    def test_archive_unknown(self):self.run_case('archive-unknown',1)
    def test_archive_missing(self):self.run_case('archive-missing',1)
    def test_complete(self):self.run_case('complete',0)
    def test_blocked(self):self.run_case('blocked',1)
    def test_omitted(self):self.run_case('omitted',1)
    def test_missing(self):self.run_case('missing',1)
    def test_wrong_pin(self):self.run_case('complete',2,wrong_pin=True)
    def test_dirty(self):self.run_case('complete',2,dirty=True)

if __name__=='__main__':unittest.main(verbosity=2)
