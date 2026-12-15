import datetime as dt
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest
from compute_contract import CAPS, DEADLINE, FLAGS, Journal, plan


class Controls(unittest.TestCase):
    def setUp(self):
        self.now = dt.datetime(2026, 12, 15, tzinfo=dt.timezone.utc)
        self.job = dict(id='k0-reference', profile='app-test', app_commit='a'*40,
                        entry_sha256='b'*64, runtime_sha256='c'*64, input_sha256='d'*64,
                        seconds=600, cpu_threads=4, memory_mib=8192, scratch_mib=1024)
        self.e = dict.fromkeys(FLAGS, True)
        self.e.update(verified_at=self.now, trial_end=DEADLINE, available_cpu_threads=8,
                      available_memory_mib=46080, available_disk_mib=40000)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.j = Journal(self.tmp.name)

    def p(self, **kw):
        return plan(dict(self.job, **kw), self.e, self.now)

    def test_long_compute_plan(self):
        for profile, seconds in CAPS.items():
            r = self.p(profile=profile, seconds=seconds)
            self.assertFalse(r['dispatch_authorized'])
            for x in ('RuntimeMaxSec=%ds' % seconds, 'MemoryMax=8192M', 'CPUQuota=400%',
                      'KillMode=control-group', 'PrivateNetwork=yes', 'ProtectHome=yes', 'Restart=no'):
                self.assertIn(x, r['unit'])

    def test_invalid_bounds_and_pin(self):
        for kw in ({'seconds':7201}, {'seconds':True}, {'id':'../escape'}, {'entry_sha256':'wrong'},
                   {'profile':'research'}, {'memory_mib':45000}, {'scratch_mib':30000}, {'cpu_threads':9}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.p(**kw)

    def test_missing_proofs(self):
        for k in FLAGS:
            with self.subTest(k=k), self.assertRaises(ValueError):
                plan(self.job, dict(self.e, **{k:False}), self.now)

    def test_stale_and_future(self):
        for delta in (-301, 1):
            with self.assertRaises(ValueError):
                plan(self.job, dict(self.e, verified_at=self.now+dt.timedelta(seconds=delta)), self.now)

    def test_deadline(self):
        t = DEADLINE-dt.timedelta(seconds=720)
        with self.assertRaises(ValueError):
            plan(self.job, dict(self.e, verified_at=t), t)

    def test_trial_end(self):
        with self.assertRaises(ValueError):
            plan(self.job, dict(self.e, trial_end=self.now+dt.timedelta(seconds=719)), self.now)

    def test_single_lease_and_no_retry(self):
        self.j.claim(self.job, self.e, self.now)
        with self.assertRaises(ValueError):
            Journal(self.tmp.name).claim(dict(self.job, id='other'), self.e, self.now)
        self.j.transition('k0-reference', 'RUNNING', self.now)
        self.j.transition('k0-reference', 'SUCCEEDED', self.now, terminal_verified=True, result_sha256='e'*64)
        with self.assertRaises(ValueError):
            self.j.claim(self.job, self.e, self.now)
        self.assertEqual(self.j.claim(dict(self.job, id='other'), self.e, self.now), 'CLAIMED')

    def test_stop_request_keeps_lease(self):
        self.j.claim(self.job, self.e, self.now)
        self.j.transition('k0-reference', 'STOP_REQUESTED', self.now)
        with self.assertRaises(ValueError):
            self.j.claim(dict(self.job, id='other'), self.e, self.now)
        with self.assertRaises(ValueError):
            self.j.transition('k0-reference', 'STOPPED', self.now)
        self.j.transition('k0-reference', 'STOPPED', self.now, terminal_verified=True, result_sha256='e'*64)
        self.assertIsNone(json.loads(self.j.path.read_text())['active'])

    def test_unknown_persists_after_reopen(self):
        self.j.claim(self.job, self.e, self.now)
        self.j.transition('k0-reference', 'UNKNOWN', self.now)
        j = Journal(self.tmp.name)
        with self.assertRaises(ValueError):
            j.claim(dict(self.job, id='other'), self.e, self.now)
        with self.assertRaises(ValueError):
            j.transition('k0-reference', 'RUNNING', self.now)
        j.transition('k0-reference', 'FAILED', self.now, terminal_verified=True, result_sha256='e'*64)

    def test_start_ack_not_terminal(self):
        self.j.claim(self.job, self.e, self.now)
        with self.assertRaises(ValueError):
            self.j.transition('k0-reference', 'SUCCEEDED', self.now, terminal_verified=True, result_sha256='e'*64)

    def test_wrong_owner_and_missing_digest(self):
        self.j.claim(self.job, self.e, self.now)
        with self.assertRaises(ValueError):
            self.j.transition('other', 'RUNNING', self.now)
        self.j.transition('k0-reference', 'RUNNING', self.now)
        with self.assertRaises(ValueError):
            self.j.transition('k0-reference', 'TIMED_OUT', self.now, terminal_verified=True)

    def test_expired_claim(self):
        with self.assertRaises(ValueError):
            self.j.claim(self.job, self.e, self.now+dt.timedelta(seconds=301))

    def test_clock_reversal(self):
        self.j.claim(self.job, self.e, self.now)
        with self.assertRaises(ValueError):
            self.j.transition('k0-reference', 'RUNNING', self.now-dt.timedelta(seconds=1))

    def test_concurrent_claims(self):
        def attempt(n):
            try:
                return Journal(self.tmp.name).claim(dict(self.job, id=f'job-{n}'), self.e, self.now)
            except ValueError:
                return 'BLOCKED'
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(attempt, range(16)))
        self.assertEqual(outcomes.count('CLAIMED'), 1)
        self.assertEqual(outcomes.count('BLOCKED'), 15)


if __name__ == '__main__':
    unittest.main()
