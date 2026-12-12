"""Read-only guest preflight. Run as the existing unprivileged runner user.
No network, credentials, subprocesses, writes, or worker-quiescence claims.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import stat
import sys

RUNNER_BLOB = '2618410640f2c8426540d4f11a2d59b9654a8d0c'
ID = re.compile(r'[a-z0-9][a-z0-9-]{0,63}\Z')
HEX = re.compile(r'[0-9a-f]{40}\Z')
LIMIT = 262144


def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('duplicate key')
        out[key] = value
    return out


def read_local(root_fd, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
    with os.fdopen(fd, 'rb') as f:
        a = os.fstat(f.fileno())
        if not stat.S_ISREG(a.st_mode) or a.st_uid != os.getuid() or a.st_mode & 0o022 or a.st_size > LIMIT:
            raise ValueError('unsafe file')
        raw = f.read(LIMIT+1)
        b = os.fstat(f.fileno())
        if len(raw) != a.st_size or len(raw) != b.st_size or a.st_mtime_ns != b.st_mtime_ns or a.st_ctime_ns != b.st_ctime_ns:
            raise ValueError('file changed')
        return raw


def journal_summary(raw):
    records = json.loads(raw, object_pairs_hook=unique)
    if type(records) is not dict or len(records) > 128:
        raise ValueError('journal schema')
    counts = {}
    for key, row in records.items():
        if not ID.fullmatch(key) or type(row) is not dict or not all(type(row.get(k)) is str and HEX.fullmatch(row[k]) for k in ('commit','blob')):
            raise ValueError('journal identity')
        state = row.get('status')
        if state not in ('STARTED','SUCCEEDED','FAILED','TIMED_OUT'):
            raise ValueError('journal status')
        counts[state] = counts.get(state, 0) + 1
    canonical = json.dumps(records, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return {'records':len(records), 'states':counts, 'canonical_sha256':hashlib.sha256(canonical).hexdigest()}


def inspect(root):
    result = {'schema':'albumist-host-readiness-v1','utc':dt.datetime.now(dt.timezone.utc).isoformat(),
              'python':'.'.join(map(str,sys.version_info[:3])), 'runner_blob_matches':False,
              'journal':None, 'worker_quiescence_verified':False, 'credit_verified':False,
              'dispatch_authorized':False, 'errors':[]}
    try:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError:
        result['errors'].append('runner_directory_unavailable'); return result
    try:
        st = os.fstat(root_fd)
        if st.st_uid != os.getuid() or st.st_mode & 0o022:
            result['errors'].append('runner_directory_unsafe'); return result
        try:
            raw = read_local(root_fd, 'private_task_runner.py')
            pin = hashlib.sha1(('blob %d' % len(raw)).encode() + b'\0' + raw).hexdigest()
            result['runner_blob_matches'] = pin == RUNNER_BLOB
        except (OSError,ValueError):
            result['errors'].append('runner_unavailable_or_unsafe')
        try:
            result['journal'] = journal_summary(read_local(root_fd, 'private-task-state.json'))
        except (OSError,ValueError,TypeError,RecursionError):
            result['errors'].append('journal_unavailable_or_unsafe')
    finally:
        os.close(root_fd)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=os.path.expanduser('~/.albumist-oci'))
    args = parser.parse_args()
    if os.getuid() == 0:
        raise SystemExit('Refusing root; use the existing runner account.')
    print(json.dumps(inspect(args.root),sort_keys=True))


if __name__ == '__main__':
    main()
