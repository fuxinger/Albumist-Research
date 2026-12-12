import unittest
from controller_core import digest
from handover import review_legacy


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.history={'old':dict(status='SUCCEEDED',commit='a'*40,blob='b'*40,finished_utc='fixture')}
        self.queue=[dict(id='old',commit='a'*40,blob='b'*40,path='research/provider/oci_trial_master_v1/tasks/fixture.py')]
        self.ev={'old':dict(record=digest(self.history['old']),worker_terminal=True,evidence='c'*64)}

    def review(self, ev=None, **kw):
        return review_legacy(self.history,self.queue,{} if ev is None else ev,**kw)

    def test_remote_only(self):
        r=self.review()
        self.assertEqual(r['reserved_ids'],['old'])
        self.assertEqual(r['unresolved'],['old'])
        self.assertFalse(r['local_matches'])
        self.assertIsNone(r['strict_handover_manifest'])
        self.assertFalse(r['retry_authorized'])

    def test_asserted_worker_not_release(self):
        r=self.review(self.ev)
        self.assertEqual(r['unresolved'],[])
        self.assertIsNone(r['strict_handover_manifest'])
        self.assertFalse(r['dependency_release'])

    def test_complete_still_no_activation(self):
        r=self.review(self.ev,local=self.history,quiescent=True)
        self.assertIsNotNone(r['strict_handover_manifest'])
        self.assertFalse(r['activation_authorized'])

    def test_failed_record_preserved(self):
        self.history['old']['status']='FAILED'
        r=self.review()
        self.assertEqual(r['reserved_ids'],['old'])
        self.assertEqual(r['classifications']['old'],'WORKER_TERMINAL_UNRESOLVED')

    def test_started_never_promoted(self):
        self.history['old']['status']='STARTED'
        self.ev['old']['record']=digest(self.history['old'])
        r=self.review(self.ev,local=self.history,quiescent=True)
        self.assertEqual(r['classifications']['old'],'LAUNCH_UNRESOLVED')
        self.assertIsNone(r['strict_handover_manifest'])

    def test_pending_queue(self):
        self.queue.append(dict(self.queue[0],id='new'))
        r=self.review(self.ev,local=self.history,quiescent=True)
        self.assertEqual(r['pending_queue'],['new'])
        self.assertIsNone(r['strict_handover_manifest'])

    def test_pin_conflict(self):
        self.queue[0]['blob']='d'*40
        r=self.review(self.ev,local=self.history,quiescent=True)
        self.assertEqual(r['conflicting_queue'],['old'])
        self.assertIsNone(r['strict_handover_manifest'])

    def test_replayed_reconciliation(self):
        self.history['old']['blob']='e'*40
        with self.assertRaises(ValueError): self.review(self.ev)

    def test_duplicate_queue(self):
        self.queue*=2
        with self.assertRaises(ValueError): self.review()

    def test_divergence(self):
        r=self.review(self.ev,local={},quiescent=True)
        self.assertFalse(r['local_matches'])
        self.assertIsNone(r['strict_handover_manifest'])

    def test_invalid_path(self):
        self.queue[0]['path']='other.py'
        with self.assertRaises(ValueError): self.review()


if __name__=='__main__': unittest.main()
