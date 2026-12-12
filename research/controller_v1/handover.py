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
