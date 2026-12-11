"""Pure, fail-closed worker admission calculation; no OCI calls or resource writes.
Caller must independently authenticate all evidence; this is not a spending cap.
All money values are EUR decimal strings, including taxes/overhead where applicable.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import re

CLEANUP = datetime(2027, 1, 6, 22, 59, tzinfo=timezone.utc)
MAX_AGE = timedelta(minutes=60)
FLAGS = ('trial_no_upgrade_verified', 'scope_verified', 'rates_verified',
         'inventory_verified', 'independent_stop_verified', 'backup_restore_verified',
         'exclusive_lease_verified')


def money(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{1,7}(?:\.[0-9]{1,6})?', value):
        raise ValueError('money must be a bounded decimal string')
    d = Decimal(value)
    if not d.is_finite() or d < 0:
        raise ValueError('invalid money')
    return d


def stamp(value):
    d = datetime.fromisoformat(value)
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError('timezone required')
    return d.astimezone(timezone.utc)


def evaluate(evidence, now):
    """Return a conditional calculation only. Never dispatch or authorize OCI itself."""
    def blocked(reason):
        return {'decision': 'BLOCK', 'reason': reason, 'resource_created': False}
    try:
        if now.tzinfo is None or now.utcoffset() is None:
            return blocked('invalid_clock')
        if now >= CLEANUP:
            return blocked('cleanup_deadline')
        if any(evidence.get(k) is not True for k in FLAGS):
            return blocked('unverified_prerequisite')
        age = now - stamp(evidence['verified_at'])
        if age < timedelta(0) or age > MAX_AGE:
            return blocked('stale_or_future_evidence')
        minutes = evidence['worker_max_minutes']
        if type(minutes) is not int or not 1 <= minutes <= 1440:
            return blocked('invalid_duration')
        if now + timedelta(minutes=minutes) >= CLEANUP:
            return blocked('cleanup_deadline')
        balance = money(evidence['actual_credit_eur'])
        reserve = money(evidence['reserve_eur'])
        remaining_commitments = money(evidence['existing_and_unbilled_eur'])
        hourly = money(evidence['worker_all_in_hourly_eur'])
        overhead = money(evidence['worker_fixed_and_cleanup_eur'])
        # Round upwards to whole billable hours for a conservative estimate.
        worker = hourly * ((minutes + 59) // 60) + overhead
        remaining = balance - remaining_commitments - worker
        if hourly <= 0 or reserve < Decimal('50'):
            return blocked('invalid_rate_or_reserve')
        if remaining < reserve:
            return blocked('reserve_would_be_breached')
        return {'decision': 'WITHIN_ESTIMATE', 'worker_estimate_eur': str(worker),
                'remaining_after_commitments_eur': str(remaining),
                'resource_created': False}
    except (AttributeError, KeyError, TypeError, ValueError, InvalidOperation, OverflowError):
        return blocked('missing_or_invalid_evidence')


def selftest():
    now = datetime(2026, 12, 11, 3, 0, tzinfo=timezone.utc)
    base = dict.fromkeys(FLAGS, True)
    base.update(verified_at=now.isoformat(), worker_max_minutes=61,
                actual_credit_eur='100', reserve_eur='50', existing_and_unbilled_eur='40',
                worker_all_in_hourly_eur='4', worker_fixed_and_cleanup_eur='2')
    def test(expected, **changes):
        assert evaluate(dict(base, **changes), now)['decision'] == expected
    test('WITHIN_ESTIMATE')
    test('BLOCK', actual_credit_eur='99.99')
    test('BLOCK', actual_credit_eur=None)
    test('BLOCK', actual_credit_eur='NaN')
    test('BLOCK', actual_credit_eur='1e999999999')
    test('BLOCK', actual_credit_eur='100.0000001')
    test('BLOCK', worker_all_in_hourly_eur='0')
    test('BLOCK', existing_and_unbilled_eur='-1')
    test('BLOCK', reserve_eur='49.99')
    test('BLOCK', worker_max_minutes=True)
    test('BLOCK', worker_max_minutes=1441)
    test('BLOCK', verified_at=(now-timedelta(minutes=61)).isoformat())
    test('BLOCK', verified_at=(now+timedelta(seconds=1)).isoformat())
    test('BLOCK', verified_at='2026-12-11T03:00:00')
    for flag in FLAGS:
        test('BLOCK', **{flag: False})
    assert evaluate(base, CLEANUP)['reason']=='cleanup_deadline'
    assert evaluate(dict(base, verified_at=(CLEANUP-timedelta(minutes=30)).isoformat()), CLEANUP-timedelta(minutes=30))['reason']=='cleanup_deadline'
    assert evaluate({}, now)['decision']=='BLOCK'
    print('PASS 24 deterministic calculation controls; no cloud writes or actual entitlement proof')


if __name__ == '__main__':
    selftest()
