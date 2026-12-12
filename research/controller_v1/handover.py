"""Pure offline migration checks; never touches a live journal or runs a job."""
from controller_core import digest, require, ID
import re

GIT = re.compile(r'[0-9a-f]{40}\Z')
TERMINAL = {'SUCCEEDED', 'FAILED', 'TIMED_OUT'}


def prepare(local, published, queue, reconciled, *, quiescent=False):
    """Return a frozen manifest only for matching, reconciled legacy evidence.

    Reconciliation assertions are trusted offline inputs, not authentication.
    A successful launcher is not a worker result. Each historical ID must be
    explicitly reconciled by an authorized external evidence verifier.
    """
    require(quiescent is True, 'worker quiescence not established')
    require(type(local) is dict and type(published) is dict and local == published, 'journal divergence')
    require(type(queue) is list and type(reconciled) is dict and set(reconciled) == set(local), 'reconciliation coverage')
    for key, row in local.items():
        require(type(key) is str and ID.fullmatch(key) and type(row) is dict, 'legacy record')
        require(row.get('status') in TERMINAL and type(row.get('finished_utc')) is str, 'legacy unknown outcome')
        require(all(type(row.get(k)) is str and GIT.fullmatch(row[k]) for k in ('commit','blob')), 'legacy pins')
        ev = reconciled[key]
        require(type(ev) is dict and set(ev)=={'record','worker_terminal','evidence'}, 'reconciliation fields')
        require(ev['record']==digest(row) and ev['worker_terminal'] is True, 'worker outcome unverified')
        require(type(ev['evidence']) is str and re.fullmatch(r'[0-9a-f]{64}',ev['evidence']), 'evidence pin')
    seen=set()
    for row in queue:
        require(type(row) is dict and set(row)=={'id','commit','blob','path'}, 'queue record')
        k=row['id']; require(type(k) is str and k in local and k not in seen, 'pending or duplicate legacy task')
        seen.add(k)
        require(all(row[p]==local[k][p] for p in ('commit','blob')), 'queued pin conflict')
    return {'schema':'offline-handover-v1','legacy_history':digest(local),'queue':digest(queue),
            'reconciliation':digest(reconciled),'legacy_ids':sorted(local),'count':len(local)}


def old_runner_rollback_allowed(frozen, current_history, *, quiescent=False):
    """Only a no-progress rollback is representable by the old frozen journal.

    Even this is not authorization: live identity, receipt publication and
    actual installation safety must be independently checked.
    """
    return (quiescent is True and type(frozen) is dict and type(current_history) is dict
            and frozen.get('schema')=='offline-handover-v1'
            and type(frozen.get('count')) is int and frozen['count']<=128
            and frozen.get('count')==len(current_history)
            and frozen.get('legacy_ids')==sorted(current_history)
            and frozen.get('legacy_history')==digest(current_history))


def review_legacy(published, queue, reconciled, *, local=None, quiescent=False):
    """Classify a legacy snapshot without weakening prepare's migration gate.

    This is planning only: a remote snapshot is not the local journal, and a
    caller's reconciliation assertion is not independent authentication. Keep
    every historical ID, including failed and unresolved records, reserved.
    No archive, activation, retry or dependency release is authorized here.
    """
    require(type(published) is dict and len(published) <= 128, 'legacy snapshot')
    require(type(queue) is list and len(queue) <= 32, 'queue bounds')
    require(type(reconciled) is dict and set(reconciled) <= set(published), 'foreign reconciliation')
    classifications = {}
    for key, row in published.items():
        require(type(key) is str and ID.fullmatch(key) and type(row) is dict, 'legacy record')
        require(all(type(row.get(k)) is str and GIT.fullmatch(row[k]) for k in ('commit','blob')), 'legacy pins')
        state = row.get('status')
        require(state in TERMINAL | {'STARTED'}, 'legacy status')
        if state in TERMINAL:
            require(type(row.get('finished_utc')) is str, 'legacy finish')
        ev = reconciled.get(key)
        if ev is not None:
            require(type(ev) is dict and set(ev)=={'record','worker_terminal','evidence'}, 'reconciliation fields')
            require(ev['record']==digest(row) and type(ev['worker_terminal']) is bool, 'reconciliation binding')
            require(type(ev['evidence']) is str and re.fullmatch(r'[0-9a-f]{64}',ev['evidence']), 'evidence pin')
        if state == 'STARTED':
            classifications[key] = 'LAUNCH_UNRESOLVED'
        elif ev is not None and ev['worker_terminal'] is True:
            classifications[key] = 'WORKER_TERMINAL_ASSERTED'
        else:
            classifications[key] = 'WORKER_TERMINAL_UNRESOLVED'
    pending, conflicts, seen = [], [], set()
    for row in queue:
        require(type(row) is dict and set(row)=={'id','commit','blob','path'}, 'queue record')
        key = row['id']
        require(type(key) is str and ID.fullmatch(key) and key not in seen, 'queue identity')
        require(all(type(row[k]) is str and GIT.fullmatch(row[k]) for k in ('commit','blob')), 'queue pins')
        require(type(row['path']) is str and re.fullmatch(r'research/provider/oci_trial_master_v1/tasks/[a-zA-Z0-9_-]+\.py',row['path']), 'queue path')
        seen.add(key)
        if key not in published:
            pending.append(key)
        elif any(row[k]!=published[key][k] for k in ('commit','blob')):
            conflicts.append(key)
    local_matches = type(local) is dict and local == published
    unresolved = sorted(k for k,v in classifications.items() if v!='WORKER_TERMINAL_ASSERTED')
    manifest = None
    if local_matches and quiescent is True and not unresolved and not pending and not conflicts:
        manifest = prepare(local,published,queue,reconciled,quiescent=True)
    return {'schema':'offline-legacy-review-v1','history_pin':digest(published),
            'reserved_ids':sorted(published),'classifications':classifications,
            'unresolved':unresolved,'pending_queue':sorted(pending),'conflicting_queue':sorted(conflicts),
            'local_matches':local_matches,'quiescence_asserted':quiescent is True,
            'strict_handover_manifest':manifest,'activation_authorized':False,
            'retry_authorized':False,'dependency_release':False}
