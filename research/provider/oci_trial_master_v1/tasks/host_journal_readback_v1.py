"""One bounded diagnostic via existing private runner; no installation or research."""
import datetime as dt
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

TASK = 'host-journal-readback-v1'
RUNNER = '2618410640f2c8426540d4f11a2d59b9654a8d0c'
LIMIT = 131072
HEX = re.compile(r'[0-9a-f]{40}\Z')
ID = re.compile(r'[a-z0-9][a-z0-9-]{0,63}\Z')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def blob(raw):
    return hashlib.sha1(('blob %d' % len(raw)).encode() + b'\0' + raw).hexdigest()


def pairs(items):
    out = {}
    for k, v in items:
        need(k not in out, 'duplicate key')
        out[k] = v
    return out


def read_file(root, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root)
    with os.fdopen(fd, 'rb') as f:
        a = os.fstat(f.fileno())
        need(stat.S_ISREG(a.st_mode) and a.st_uid == os.getuid() and not a.st_mode & 0o022 and a.st_size <= LIMIT, 'unsafe file')
        raw = f.read(LIMIT+1)
        b = os.fstat(f.fileno())
        need(len(raw) == a.st_size == b.st_size and a.st_mtime_ns == b.st_mtime_ns and a.st_ctime_ns == b.st_ctime_ns, 'changed file')
        return raw


def decode(raw):
    need(type(raw) is bytes and len(raw) <= LIMIT, 'document bounds')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: need(False, 'nonfinite'))


def compare(local_raw, remote_raw, queue_raw, self_blob):
    local, remote, queue = map(decode, (local_raw, remote_raw, queue_raw))
    need(type(local) is dict and len(local) <= 128, 'local journal')
    need(type(remote) is dict and set(remote) == {'schema','tasks'} and remote['schema'] == 'albumist-private-receipts-v1' and type(remote['tasks']) is dict, 'remote journal')
    need(type(queue) is dict and set(queue) == {'schema','tasks'} and queue['schema'] == 'albumist-private-task-v1' and type(queue['tasks']) is list and len(queue['tasks']) <= 32, 'queue')
    matches = [x for x in queue['tasks'] if x.get('id') == TASK]
    need(len(matches) == 1 and TASK not in remote['tasks'], 'probe identity')
    own = local.pop(TASK, None)
    need(type(own) is dict and own.get('status') == 'STARTED' and own.get('commit') == matches[0]['commit'] and own.get('blob') == matches[0]['blob'] == self_blob, 'probe pin')
    counts = {}
    for k,row in local.items():
        need(ID.fullmatch(k) and type(row) is dict and all(type(row.get(p)) is str and HEX.fullmatch(row[p]) for p in ('commit','blob')), 'journal identity')
        s = row.get('status')
        need(s in ('STARTED','SUCCEEDED','FAILED','TIMED_OUT'), 'journal status')
        counts[s] = counts.get(s,0)+1
    return {'historical_records':len(local),'historical_states':counts,'journal_matches_published':local==remote['tasks'],'own_started_pin_matches':True}


def main():
    need(os.getuid()!=0,'unprivileged only')
    root = Path.home()/'.albumist-oci'
    fd = os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        st=os.fstat(fd)
        need(st.st_uid==os.getuid() and not st.st_mode & 0o022,'unsafe directory')
        runner=read_file(fd,'private_task_runner.py')
        local=read_file(fd,'private-task-state.json')
    finally:
        os.close(fd)
    sys.path.insert(0,str(root))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-host-journal-readback-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'report already exists')
    with tempfile.TemporaryDirectory(prefix='host-readback-',dir=str(root)) as tmp:
        repo=Path(tmp)/'repo'
        r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        fd=os.open(repo,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            evidence=compare(local,read_file(fd,'oracle-task-receipts.json'),read_file(fd,'oracle-task-queue.json'),blob(Path(__file__).read_bytes()))
        finally:
            os.close(fd)
        report=dict(schema='albumist-host-journal-readback-v1',utc=dt.datetime.now(dt.timezone.utc).isoformat(),runner_blob_matches=blob(runner)==RUNNER,python='.'.join(map(str,sys.version_info[:3])),worker_quiescence_verified=False,credit_verified=False,dispatch_authorized=False,**evidence)
        dest=repo/'oracle-host-journal-readback-v1.json'
        need(not dest.exists() and not dest.is_symlink(),'report path')
        with dest.open('x') as out:
            json.dump(report,out,sort_keys=True,indent=2);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private host journal diagnostic',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'report readback')


if __name__=='__main__':
    main()
