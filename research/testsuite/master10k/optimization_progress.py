"""Read-only progress classification; never dispatch, retry or stop workers."""
from datetime import datetime, timezone
import re
import unittest


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('timestamp required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timezone required')
    return result.astimezone(timezone.utc)


def valid_pin(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value) is not None


def classify(current, previous, *, now, freshness_seconds=1200, stall_seconds=3600):
    """Classify one trusted observation; missing evidence is unknown, not idle.

    Ready count, worker identity and progress sequence must come from the
    existing coordinator's verified inventory. Terminal evidence must already
    have been independently reconciled; this helper does not establish trust.
    """
    def result(state, reason):
        return {'state': state, 'reason': reason, 'dispatch_authorized': False,
                'retry_authorized': False, 'shutdown_authorized': False}
    if (type(freshness_seconds) is not int or freshness_seconds <= 0 or
            type(stall_seconds) is not int or stall_seconds <= 0):
        raise ValueError('positive policy bounds required')
    if not isinstance(current, dict) or current.get('inventory_verified') is not True:
        return result('UNKNOWN', 'worker inventory not verified')
    try:
        observed, wall = timestamp(current.get('observed_utc')), timestamp(now)
        age = (wall - observed).total_seconds()
    except (ValueError, TypeError, OverflowError):
        return result('UNKNOWN', 'invalid observation time')
    if not 0 <= age <= freshness_seconds:
        return result('STALE', 'observation outside freshness window')
    if current.get('unreconciled_attempt') is not False:
        return result('NEEDS_RECONCILIATION', 'attempt outcome not verified')
    ready = current.get('ready_count')
    workers = current.get('workers')
    if type(ready) is not int or ready < 0 or not isinstance(workers, list):
        return result('UNKNOWN', 'incomplete backlog or worker inventory')
    if not workers:
        return result('READY_NOT_RUNNING' if ready else 'NO_ELIGIBLE_WORK',
                      'verified empty worker inventory')
    if len(workers) != 1:
        return result('ACTIVE_MULTIPLE', 'per-worker progress comparison required')
    w = workers[0]
    if not isinstance(w, dict) or not valid_pin(w.get('identity')) or type(w.get('sequence')) is not int or w['sequence'] < 0:
        return result('UNKNOWN', 'worker identity or sequence missing')
    try:
        progressed = timestamp(w.get('progress_utc'))
        if progressed > observed:
            raise ValueError('future progress')
    except (ValueError, TypeError, OverflowError):
        return result('UNKNOWN', 'invalid worker progress time')
    if not isinstance(previous, dict) or previous.get('inventory_verified') is not True:
        return result('ACTIVE_UNCONFIRMED', 'no verified comparison observation')
    prior = previous.get('workers')
    if not isinstance(prior, list) or len(prior) != 1 or not isinstance(prior[0], dict) or prior[0].get('identity') != w['identity'] or type(prior[0].get('sequence')) is not int:
        return result('ACTIVE_UNCONFIRMED', 'no matching worker attempt')
    try:
        old_observed = timestamp(previous.get('observed_utc'))
        old_progress = timestamp(prior[0].get('progress_utc'))
        if not old_progress <= old_observed < observed or progressed < old_progress or w['sequence'] < prior[0]['sequence']:
            raise ValueError('nonmonotonic progress')
    except (ValueError, TypeError, OverflowError):
        return result('UNKNOWN', 'inconsistent observation history')
    if w['sequence'] > prior[0]['sequence'] and progressed > old_progress:
        return result('PROGRESS', 'verified worker sequence advanced')
    if w['sequence'] != prior[0]['sequence'] or progressed != old_progress:
        return result('UNKNOWN', 'inconsistent progress markers')
    if (observed - old_observed).total_seconds() >= stall_seconds and (observed - progressed).total_seconds() >= stall_seconds:
        return result('POSSIBLE_STALL', 'unchanged verified worker across policy window; investigate only')
    return result('ACTIVE_NO_NEW_PROGRESS', 'comparison window too short to identify a stall')


class Controls(unittest.TestCase):
    def setUp(self):
        self.now = '2026-12-13T12:00:00Z'
        self.cur = dict(inventory_verified=True, observed_utc=self.now, unreconciled_attempt=False,
                        ready_count=1, workers=[dict(identity='a'*64, sequence=2, progress_utc='2026-12-13T10:00:00Z')])
        self.prev = dict(self.cur, observed_utc='2026-12-13T11:00:00Z')

    def state(self):
        r = classify(self.cur, self.prev, now=self.now)
        self.assertFalse(any(r[k] for k in ('dispatch_authorized','retry_authorized','shutdown_authorized')))
        return r['state']

    def test_stall_requires_comparison(self):
        self.assertEqual(self.state(), 'POSSIBLE_STALL')
        self.prev = None
        self.assertEqual(self.state(), 'ACTIVE_UNCONFIRMED')

    def test_progress(self):
        self.cur['workers'] = [dict(self.cur['workers'][0], sequence=3, progress_utc='2026-12-13T11:55:00Z')]
        self.assertEqual(self.state(), 'PROGRESS')

    def test_unknown_inventory(self):
        self.cur['inventory_verified'] = False
        self.assertEqual(self.state(), 'UNKNOWN')

    def test_stale(self):
        self.cur['observed_utc'] = '2026-12-13T10:00:00Z'
        self.assertEqual(self.state(), 'STALE')

    def test_unreconciled(self):
        self.cur['unreconciled_attempt'] = True
        self.assertEqual(self.state(), 'NEEDS_RECONCILIATION')

    def test_empty(self):
        self.cur['workers'] = []
        self.assertEqual(self.state(), 'READY_NOT_RUNNING')
        self.cur['ready_count'] = 0
        self.assertEqual(self.state(), 'NO_ELIGIBLE_WORK')

    def test_short_window(self):
        self.prev['observed_utc'] = '2026-12-13T11:59:00Z'
        self.assertEqual(self.state(), 'ACTIVE_NO_NEW_PROGRESS')

    def test_changed_attempt(self):
        self.cur['workers'] = [dict(self.cur['workers'][0], identity='b'*64)]
        self.assertEqual(self.state(), 'ACTIVE_UNCONFIRMED')

    def test_inconsistent_progress(self):
        self.cur['workers'] = [dict(self.cur['workers'][0], sequence=1)]
        self.assertEqual(self.state(), 'UNKNOWN')


if __name__ == '__main__':
    unittest.main()
