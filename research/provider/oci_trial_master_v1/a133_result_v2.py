"""Read-only projection of pinned A133 K0 evidence. No network, writes or CI gate."""
import json
import re
import sys
import math
from pathlib import Path

TASK = 'a133-lean-install-v2'
COMMIT = 'eef727c3d2316aa0b39c72281d24392c7d548bf1'
BLOB = 'a0691bceaaa7b67c32daede9cac556c0aa78f54e'
TASK_PATH = 'research/provider/oci_trial_master_v1/tasks/a133_lean_install_v2.py'
APP = '98e4a1d746bef8b2b8e71fe4a56e12f55cfda111'
GEN = {
    'Sources/AlbumistTestSupport/Fixtures.swift': '920f7ee239e1a90404411409f08f933f2ddf47c4',
    'Tests/AlbumistEngineTests/LoadTests.swift': '2de6fb2b0e3760a9a0a277739cfb0b0fcd0324af',
    'Tests/AlbumistEngineTests/RandomLibraryTests.swift': '7b09db51a3e38a856431bc15dea4af33b54b3dfc',
}

def integer(x, value):
    return type(x) is int and x == value

def sha256(x):
    return isinstance(x, str) and re.fullmatch('[0-9a-f]{64}', x) is not None

def project(queue, receipts, terminal=None):
    """Inputs must be read from verified private refs by trusted caller.
    A launcher receipt is never evidence of completed computation.
    No untrusted strings or raw reports are included in output.
    """
    out = {'schema': 'albumist-a133-k0-projection-v1', 'app_commit': APP,
           'campaign': 'K0', 'status': 'UNKNOWN', 'expected_cases': 304,
           'passed': False, 'ci_gate': False, 'native_ios_verified': False}
    def state(status):
        return dict(out, status=status)
    if not isinstance(queue, dict) or queue.get('schema') != 'albumist-private-task-v1':
        return state('INVALID_QUEUE')
    if not isinstance(receipts, dict) or receipts.get('schema') != 'albumist-private-receipts-v1':
        return state('INVALID_RECEIPTS')
    tasks = queue.get('tasks')
    recs = receipts.get('tasks')
    if not isinstance(tasks, list) or not isinstance(recs, dict) or len(tasks)>32 or len(recs)>1024:
        return state('INVALID_CHANNEL')
    if any(not isinstance(x, dict) for x in tasks):
        return state('INVALID_QUEUE')
    matches = [x for x in tasks if x.get('id') == TASK]
    rec = recs.get(TASK)
    if not matches and rec is None:
        return state('NOT_QUEUED' if terminal is None else 'UNBOUND_TERMINAL')
    if len(matches) > 1 or (matches and matches[0] != {'id': TASK, 'commit': COMMIT, 'blob': BLOB, 'path': TASK_PATH}):
        return state('QUEUE_PIN_MISMATCH')
    if rec is None:
        return state('QUEUED' if terminal is None else 'UNBOUND_TERMINAL')
    if not isinstance(rec, dict) or rec.get('commit') != COMMIT or rec.get('blob') != BLOB:
        return state('RECEIPT_PIN_MISMATCH')
    if rec.get('status') != 'SUCCEEDED' or not integer(rec.get('exit_code'), 0):
        return state('LAUNCH_STARTED' if rec.get('status') == 'STARTED' and terminal is None else 'LAUNCH_UNCONFIRMED')
    if terminal is None:
        return state('LAUNCH_CONFIRMED_TERMINAL_PENDING')
    if not isinstance(terminal, dict) or terminal.get('source_blob') != BLOB or terminal.get('app_commit') != APP:
        return state('TERMINAL_PIN_MISMATCH')
    if terminal.get('group_empty') is not True:
        return state('GROUP_UNCONFIRMED')
    if terminal.get('status') in ('BLOCKED','STOPPED','UNKNOWN'):
        return state(terminal['status'])
    if terminal.get('schema') != 'albumist-a133-lean-work-v1' or terminal.get('status') != 'K0_PASSED':
        return state('INVALID_TERMINAL')
    if (terminal.get('stopped') is not False or not integer(terminal.get('worker_exit'),0)
        or terminal.get('full_isolation') is not False or terminal.get('swift_signature_verified') is not True
        or terminal.get('swift_smoke_passed') is not True or not sha256(terminal.get('swift_archive_sha256'))
        or terminal.get('rpm_prefix_ready') is not True or terminal.get('generator_blobs') != GEN):
        return state('EVIDENCE_INCOMPLETE')
    brakes=terminal.get('brakes'); steps=terminal.get('steps'); k0=terminal.get('k0')
    if not all(isinstance(x,dict) for x in (brakes,steps,k0)):
        return state('EVIDENCE_INCOMPLETE')
    if (not integer(brakes.get('oom_score_adj'),1000) or brakes.get('scheduler') != 'SCHED_IDLE'
        or not integer(brakes.get('wall_seconds'),2700) or type(brakes.get('nproc_uid_total')) is not int
        or brakes['nproc_uid_total'] <= 0):
        return state('BRAKES_UNPROVEN')
    for name in ('signature','version','smoke','git_pin','build','k0'):
        s=steps.get(name)
        if not isinstance(s,dict) or not integer(s.get('exit'),0) or not sha256(s.get('log_sha256')):
            return state('STEP_UNPROVEN')
    if (k0.get('summary_passed') is not True or k0.get('seed_count_proven') is not True
        or not integer(k0.get('expected_cases'),304) or not integer(k0.get('observed_case_starts'),304)
        or not integer(k0.get('failed_markers'),0)):
        return state('K0_INCOMPLETE')
    seconds=steps['k0'].get('seconds')
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 0 < seconds <= 600:
        return state('TIMING_UNPROVEN')
    return dict(out,status='K0_PASSED_REPORTED',passed=True,observed_cases=304,
                seconds=round(seconds,3),evidence_scope='Pinned trusted worker report; not native iOS or independent replay')

def read(path,limit=131072):
    p=Path(path)
    if not p.is_file() or p.is_symlink() or p.stat().st_size>limit:
        raise ValueError('INPUT_BOUND')
    return json.loads(p.read_bytes())

if __name__ == '__main__':
    if len(sys.argv) not in (3,4):
        sys.exit('Usage: a133_result_v2.py QUEUE RECEIPTS [TERMINAL]')
    try:
        result=project(read(sys.argv[1]),read(sys.argv[2],1048576),read(sys.argv[3]) if len(sys.argv)==4 else None)
    except (OSError,ValueError,TypeError):
        result={'schema':'albumist-a133-k0-projection-v1','status':'INVALID_INPUT','passed':False,'ci_gate':False}
    print(json.dumps(result,sort_keys=True,allow_nan=False))
