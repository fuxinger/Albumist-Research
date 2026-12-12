"""Read-only provider readiness projection; no dispatch capability or billing proof.

Input is sanitized observations from trusted acquisition, not an authorization.
Every provider remains blocked from dispatch; no missing facts are inferred.
"""
from datetime import datetime, timezone


def utc(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return parsed if parsed.tzinfo is not None else None
    except (ValueError, OverflowError):
        return None


def fresh(value, now, seconds=300):
    stamp = utc(value)
    return stamp is not None and 0 <= (now-stamp).total_seconds() <= seconds


def evaluate(observations, *, now):
    """Return all observed blockers, not just the first failing condition."""
    current = utc(now)
    if current is None or type(observations) is not dict:
        raise ValueError('observation contract')
    out = {}
    for provider in ('oracle', 'deepnote', 'kaggle'):
        record = observations.get(provider)
        blockers = []
        if type(record) is not dict:
            record = {}
        if not fresh(record.get('observed'), current):
            blockers.append('fresh_observation_missing')
        if provider == 'oracle':
            if record.get('health') != 'READY': blockers.append('host_not_verified_ready')
            if not fresh(record.get('heartbeat'), current, 900): blockers.append('heartbeat_missing_or_stale')
            if record.get('queue_consistent') is not True: blockers.append('queue_not_reconciled')
            if record.get('credit_verified') is not True: blockers.append('current_credit_unverified')
            if record.get('local_journal_verified') is not True: blockers.append('local_journal_unverified')
            if record.get('worker_quiescence_verified') is not True: blockers.append('worker_quiescence_unverified')
            if record.get('install_route_verified') is not True: blockers.append('installation_route_unverified')
        elif provider == 'deepnote':
            if record.get('basic_available') is not True: blockers.append('basic_entitlement_unverified')
            if record.get('editor_stopped') is not True: blockers.append('editor_not_verified_stopped')
            if record.get('run_inventory_complete') is not True or type(record.get('active_runs')) is not int or record['active_runs'] != 0:
                blockers.append('detached_run_inventory_not_clear')
            if record.get('lease_verified') is not True: blockers.append('exclusive_lease_unverified')
        else:
            if record.get('quota_verified') is not True: blockers.append('current_quota_unverified')
            if record.get('lease_verified') is not True: blockers.append('exclusive_lease_unverified')
        if record.get('adapter_verified') is not True: blockers.append('live_adapter_unverified')
        if record.get('reviewed_task_verified') is not True: blockers.append('reviewed_task_unverified')
        if record.get('independent_acceptance') is not True: blockers.append('independent_acceptance_missing')
        out[provider] = {'state':'BLOCKED' if blockers else 'SHADOW_ELIGIBLE',
                         'blockers':blockers, 'dispatch_authorized':False}
    return out
