import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from oracle_queue_bridge import (GATES, QUEUE, RECEIPTS, prepare, stage, publish,
                                 git, canonical, sha, gitblob)


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.repo=self.root/'checkout'; self.remote=self.root/'remote.git'
        self.repo.mkdir()
        git(self.remote.parent,'init','--bare','--initial-branch=main',str(self.remote))
        git(self.repo,'init','--initial-branch=main')
        git(self.repo,'config','user.name','Local synthetic fixture')
        git(self.repo,'config','user.email','fixture@example.invalid')
        self.source=b'print("fixture")\n'
        self.task=dict(id='new-reviewed-task',path='research/provider/oci_trial_master_v1/tasks/new.py',commit='a'*40,blob=gitblob(self.source))
        old=dict(id='historical',path='research/provider/oci_trial_master_v1/tasks/old.py',commit='b'*40,blob='c'*40)
        self.q=dict(schema='albumist-private-task-v1',tasks=[old])
        self.j=dict(historical=dict(status='SUCCEEDED',exit_code=0,finished_utc='fixture',commit=old['commit'],blob=old['blob']))
        self.r=dict(schema='albumist-private-receipts-v1',tasks=self.j)
        (self.repo/QUEUE).write_bytes(canonical(self.q))
        (self.repo/RECEIPTS).write_bytes(canonical(self.r))
        (self.repo/'unrelated.txt').write_text('must not change')
        git(self.repo,'add','.')
        git(self.repo,'commit','-m','synthetic base')
        self.base=git(self.repo,'rev-parse','HEAD').decode().strip()
        git(self.repo,'remote','add','origin',str(self.remote))
        git(self.repo,'push','origin','main')
        self.now=1797150000
        self.release=dict(schema='albumist-reviewed-oracle-append-v1',base=self.base,queue_sha256=sha(canonical(self.q)),receipts_sha256=sha(canonical(self.r)),history_sha256=sha(canonical(self.j)),task=self.task,source_sha256=sha(self.source),remote_sha256=sha(str(self.remote).encode()),observed=self.now-10,expires=self.now+100,deadline=self.now+2000,gates={k:True for k in GATES},runtime_s=60,credit_microeur=1000,reserve_microeur=900,bounded_cost_microeur=10)

    def prepare(self):
        raw=canonical(self.release)
        return prepare(canonical(self.q),canonical(self.r),canonical(self.j),raw,sha(raw),self.source,base=self.base,now=self.now)

    def head(self):
        return git(self.repo,'ls-remote','--refs','origin','refs/heads/main').decode().split()[0]

    def test_real_git_publish_one_blob(self):
        out=self.prepare(); candidate=stage(self.repo,self.base,out)
        self.assertEqual(self.head(),self.base)
        self.assertEqual(json.loads(out)['tasks'],self.q['tasks']+[self.task])
        publish(self.repo,self.base,candidate,str(self.remote))
        self.assertEqual(self.head(),candidate)
        self.assertEqual(git(self.remote,'show',candidate+':'+QUEUE),out)
        self.assertEqual(git(self.remote,'show',candidate+':'+RECEIPTS),canonical(self.r))
        self.assertEqual(git(self.remote,'show',candidate+':unrelated.txt'),b'must not change')
        self.assertEqual(git(self.repo,'rev-parse','HEAD').decode().strip(),self.base)

    def test_stale_head_blocks(self):
        out=self.prepare(); candidate=stage(self.repo,self.base,out)
        (self.repo/'other').write_text('competing update')
        git(self.repo,'add','other');git(self.repo,'commit','-m','competing');git(self.repo,'push','origin','main')
        other=self.head()
        with self.assertRaises(ValueError):publish(self.repo,self.base,candidate,str(self.remote))
        self.assertEqual(self.head(),other)

    def test_wrong_remote(self):
        candidate=stage(self.repo,self.base,self.prepare())
        with self.assertRaises(ValueError):publish(self.repo,self.base,candidate,str(self.root/'other.git'))
        self.assertEqual(self.head(),self.base)

    def test_missing_credit(self):
        self.release['credit_microeur']=None
        with self.assertRaises(ValueError):self.prepare()

    def test_expired_review(self):
        self.release['expires']=self.now
        with self.assertRaises(ValueError):self.prepare()

    def test_wrong_gate(self):
        self.release['gates']['exclusive_worker_idle']=False
        with self.assertRaises(ValueError):self.prepare()

    def test_worker_launch_gate_missing(self):
        self.release['gates']['worker_launch_gate_verified']=False
        with self.assertRaises(ValueError):self.prepare()

    def test_poll_deadline(self):
        self.release['deadline']=self.now+1000
        with self.assertRaises(ValueError):self.prepare()

    def test_pre_push_recheck(self):
        candidate=stage(self.repo,self.base,self.prepare())
        def fail(): raise ValueError('expired')
        with self.assertRaisesRegex(ValueError,'expired'):
            publish(self.repo,self.base,candidate,str(self.remote),before_push=fail)
        self.assertEqual(self.head(),self.base)

    def test_source_tamper(self):
        self.source+=b'changed'
        with self.assertRaises(ValueError):self.prepare()

    def test_duplicate_blob(self):
        self.j['historical']['blob']=self.task['blob'];self.q['tasks'][0]['blob']=self.task['blob']
        self.release.update(queue_sha256=sha(canonical(self.q)),receipts_sha256=sha(canonical(self.r)),history_sha256=sha(canonical(self.j)))
        with self.assertRaisesRegex(ValueError,'historical replay'):self.prepare()

    def test_pending_queue(self):
        self.q['tasks'].append(dict(self.task,id='pending'))
        self.release['queue_sha256']=sha(canonical(self.q))
        with self.assertRaisesRegex(ValueError,'queue not reconciled'):self.prepare()

    def test_changed_receipt(self):
        self.j['historical']['status']='STARTED'
        self.release.update(receipts_sha256=sha(canonical(self.r)),history_sha256=sha(canonical(self.j)))
        with self.assertRaisesRegex(ValueError,'unresolved historical'):self.prepare()


if __name__=='__main__':unittest.main()
