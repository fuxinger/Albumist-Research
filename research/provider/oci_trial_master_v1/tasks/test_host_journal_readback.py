import json
import unittest
from host_journal_readback_v1 import compare, TASK

def raw(obj): return json.dumps(obj).encode()
class Controls(unittest.TestCase):
    def setUp(self):
        self.old=dict(commit='a'*40,blob='b'*40,status='SUCCEEDED')
        self.own=dict(commit='c'*40,blob='d'*40,status='STARTED')
        self.local={'old':self.old,TASK:self.own}
        self.remote=dict(schema='albumist-private-receipts-v1',tasks={'old':dict(self.old)})
        self.q=dict(schema='albumist-private-task-v1',tasks=[dict(id=TASK,commit='c'*40,blob='d'*40,path='fixture.py')])
    def check(self): return compare(raw(self.local),raw(self.remote),raw(self.q),'d'*40)
    def test_exact(self): self.assertEqual(self.check(),dict(historical_records=1,historical_states={'SUCCEEDED':1},journal_matches_published=True,own_started_pin_matches=True))
    def test_divergence(self): self.remote['tasks']={}; self.assertFalse(self.check()['journal_matches_published'])
    def test_bad_own_pin(self):
        self.own['blob']='e'*40
        with self.assertRaises(ValueError): self.check()
    def test_already_published(self):
        self.remote['tasks'][TASK]=self.own
        with self.assertRaises(ValueError): self.check()
    def test_missing_own(self):
        del self.local[TASK]
        with self.assertRaises(ValueError): self.check()
    def test_duplicate_queue(self):
        self.q['tasks']*=2
        with self.assertRaises(ValueError): self.check()
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): compare(b'{"a":{},"a":{}}',raw(self.remote),raw(self.q),'d'*40)
    def test_bad_status(self):
        self.old['status']='VERIFIED'
        with self.assertRaises(ValueError): self.check()
if __name__=='__main__': unittest.main()
