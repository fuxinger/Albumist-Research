import unittest
from provider_shadow import evaluate

NOW='2026-12-12T11:22:00Z'
class Tests(unittest.TestCase):
    def test_missing(self):
        r=evaluate({},now=NOW)
        self.assertTrue(all(x['state']=='BLOCKED' and x['dispatch_authorized'] is False for x in r.values()))
    def test_oracle_ready_not_authority(self):
        r=evaluate({'oracle':dict(observed=NOW,heartbeat=NOW,health='READY',queue_consistent=True)},now=NOW)['oracle']
        self.assertIn('current_credit_unverified',r['blockers']);self.assertIn('worker_quiescence_unverified',r['blockers']);self.assertNotIn('host_not_verified_ready',r['blockers'])
    def test_deepnote_editor_not_detached(self):
        r=evaluate({'deepnote':dict(observed=NOW,basic_available=True,editor_stopped=True)},now=NOW)['deepnote']
        self.assertIn('detached_run_inventory_not_clear',r['blockers'])
    def test_deepnote_bool_not_integer(self):
        r=evaluate({'deepnote':dict(observed=NOW,run_inventory_complete=True,active_runs=False)},now=NOW)['deepnote']
        self.assertIn('detached_run_inventory_not_clear',r['blockers'])
    def test_future_and_stale(self):
        for stamp in ('2026-12-12T11:23:00Z','2026-12-12T10:00:00Z'):
            self.assertIn('fresh_observation_missing',evaluate({'oracle':dict(observed=stamp)},now=NOW)['oracle']['blockers'])
    def test_all_gates_still_shadow(self):
        o=dict(observed=NOW,heartbeat=NOW,health='READY',queue_consistent=True,credit_verified=True,local_journal_verified=True,worker_quiescence_verified=True,install_route_verified=True,adapter_verified=True,reviewed_task_verified=True,independent_acceptance=True)
        self.assertEqual(evaluate({'oracle':o},now=NOW)['oracle'],dict(state='SHADOW_ELIGIBLE',blockers=[],dispatch_authorized=False))

if __name__=='__main__': unittest.main()
