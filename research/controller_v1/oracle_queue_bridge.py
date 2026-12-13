"""One reviewed task -> existing Oracle queue, using an exact Git lease.

Run only by the authorized coordinator on a trusted checkout. Release pins,
review, current credit and worker-idle evidence must originate independently;
this module checks bindings, not the identity or authority of their issuer.
No installation, credentials, provider creation, retries or scientific approval.
The reviewed worker itself must enforce fresh launch-time gates; publication
is not launch authorization. Legacy workers without that guard are ineligible.
"""
import argparse
import contextlib
import fcntl
import os
import stat
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

QUEUE = 'oracle-task-queue.json'
RECEIPTS = 'oracle-task-receipts.json'
REF = 'refs/heads/main'
GATES = {'reviewed', 'rights_privacy_scope_ok', 'scientific_scope_ok',
         'independent_review_ok', 'existing_host', 'no_extra_personal_cost',
         'exclusive_worker_idle', 'private_repository_verified',
         'worker_launch_gate_verified'}
CUTOFF = 1799276340  # 2027-01-06 22:59 UTC


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def hexpin(v, n=64):
    return type(v) is str and re.fullmatch('[a-f0-9]{%d}' % n, v) is not None


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def gitblob(raw):
    return hashlib.sha1(('blob %d' % len(raw)).encode() + b'\0' + raw).hexdigest()


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def parse(raw, limit=131072):
    def unique(pairs):
        d = {}
        for k, v in pairs:
            need(k not in d, 'duplicate JSON key')
            d[k] = v
        return d
    need(type(raw) is bytes and 0 < len(raw) <= limit, 'document bounds')
    x = json.loads(raw, object_pairs_hook=unique)
    need(type(x) is dict, 'document object')
    return x


def task_ok(t):
    return (type(t) is dict and set(t) == {'id','path','commit','blob'} and
            type(t['id']) is str and re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', t['id']) and
            type(t['path']) is str and re.fullmatch(r'research/provider/oci_trial_master_v1/tasks/[a-zA-Z0-9_-]+\.py', t['path']) and
            hexpin(t['commit'],40) and hexpin(t['blob'],40))


def prepare(queue_raw, receipt_raw, journal_raw, release_raw, release_pin,
            source_raw, *, base, now):
    """Return exact append bytes; all facts are externally pinned inputs."""
    need(hexpin(release_pin) and sha(release_raw)==release_pin, 'release pin')
    r = parse(release_raw)
    fields = {'schema','base','queue_sha256','receipts_sha256','history_sha256',
              'task','source_sha256','remote_sha256','observed','expires','deadline','gates',
              'runtime_s','credit_microeur','reserve_microeur','bounded_cost_microeur'}
    need(set(r)==fields and r['schema']=='albumist-reviewed-oracle-append-v1' and
         hexpin(r['remote_sha256']), 'release schema')
    need(hexpin(base,40) and r['base']==base and r['queue_sha256']==sha(queue_raw)
         and r['receipts_sha256']==sha(receipt_raw), 'snapshot binding')
    need(type(r['gates']) is dict and set(r['gates'])==GATES and
         all(v is True for v in r['gates'].values()), 'review/entitlement gates')
    need(all(type(v) is int and v>=0 for v in (now,r['observed'],r['expires'],r['deadline'],r['runtime_s'],r['credit_microeur'],r['reserve_microeur'],r['bounded_cost_microeur'])), 'unknown time/cost')
    need(r['observed']<=now<r['expires']<=r['observed']+300 and
         1<=r['runtime_s']<=180 and now+900+240<=r['deadline']<=CUTOFF, 'freshness/deadline')
    need(r['credit_microeur']>=r['reserve_microeur']+r['bounded_cost_microeur'], 'credit reserve')
    task = r['task']
    need(task_ok(task) and type(source_raw) is bytes and 0<len(source_raw)<=262144 and
         sha(source_raw)==r['source_sha256'] and gitblob(source_raw)==task['blob'], 'reviewed source pin')
    queue, receipts, journal = map(parse,(queue_raw,receipt_raw,journal_raw))
    need(set(queue)=={'schema','tasks'} and queue['schema']=='albumist-private-task-v1' and
         type(queue['tasks']) is list and len(queue['tasks'])<32, 'queue schema/capacity')
    need(set(receipts)=={'schema','tasks'} and receipts['schema']=='albumist-private-receipts-v1' and
         type(receipts['tasks']) is dict and len(journal)<128, 'journal capacity')
    need(journal==receipts['tasks'] and sha(canonical(journal))==r['history_sha256'], 'local/published journal mismatch')
    for key, rec in journal.items():
        need(type(rec) is dict and rec.get('status') in ('SUCCEEDED','FAILED','TIMED_OUT') and
             hexpin(rec.get('commit'),40) and hexpin(rec.get('blob'),40) and
             type(rec.get('finished_utc')) is str, 'unresolved historical launcher')
    seen=set()
    for t in queue['tasks']:
        need(task_ok(t) and t['id'] not in seen, 'invalid current queue')
        seen.add(t['id'])
        rec=journal.get(t['id'],{})
        need(rec.get('status')=='SUCCEEDED' and type(rec.get('exit_code')) is int and rec['exit_code']==0 and
             rec.get('commit')==t['commit'] and rec.get('blob')==t['blob'], 'current queue not reconciled')
    need(task['id'] not in journal and task['id'] not in seen and
         all(rec['blob']!=task['blob'] for rec in journal.values()), 'historical replay')
    queue['tasks'].append(task)
    result=(json.dumps(queue,sort_keys=True,indent=2)+'\n').encode()
    need(len(result)<=131072, 'queue bytes')
    return result


def git(repo,*args,data=None):
    return subprocess.run(['git','-C',str(repo),*args],input=data,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,timeout=30,check=True).stdout


def stage(repo, base, queue_bytes):
    """Create a commit with exactly one changed root blob, no checkout mutation."""
    need(hexpin(base,40) and git(repo,'rev-parse',base).decode().strip()==base, 'base revision')
    old=git(repo,'ls-tree','-z',base).split(b'\0')[:-1]
    blob=git(repo,'hash-object','-w','--stdin',data=queue_bytes).strip()
    records=[]; changed=0
    for row in old:
        meta,name=row.split(b'\t',1)
        if name==QUEUE.encode():
            mode,typ,_=meta.split(b' ')
            need(mode==b'100644' and typ==b'blob','queue file type')
            row=mode+b' '+typ+b' '+blob+b'\t'+name
            changed+=1
        records.append(row)
    need(changed==1,'existing queue required')
    tree=git(repo,'mktree','-z',data=b'\0'.join(records)+b'\0').strip().decode()
    commit=git(repo,'commit-tree',tree,'-p',base,'-m','Append one independently reviewed Oracle task').strip().decode()
    need(git(repo,'rev-parse',commit+'^').decode().strip()==base and
         git(repo,'show',commit+':'+QUEUE)==queue_bytes and
         git(repo,'diff-tree','--no-commit-id','--name-only','-r',commit).splitlines()==[QUEUE.encode()], 'candidate commit integrity')
    return commit


def publish(repo, base, candidate, expected_url, *, before_push=None):
    """Explicit CAS against an already authorized remote; never force-rebase."""
    need(git(repo,'remote','get-url','--push','origin').decode().strip()==expected_url and
         git(repo,'remote','get-url','origin').decode().strip()==expected_url, 'remote identity')
    need(git(repo,'rev-parse',candidate+'^').decode().strip()==base, 'not direct fast-forward')
    def remote_head():
        line=git(repo,'ls-remote','--refs','origin',REF).decode().strip().split('\t')
        need(len(line)==2 and line[1]==REF and hexpin(line[0],40),'remote head')
        return line[0]
    need(remote_head()==base,'remote changed')
    if before_push is not None:
        before_push()
    # The lease enforces exact base even if the remote was reset to an ancestor.
    # Candidate's single parent is base: this cannot replace unrelated history.
    git(repo,'push','--force-with-lease='+REF+':'+base,'origin',candidate+':'+REF)
    need(remote_head()==candidate,'publication readback uncertain: do not retry')


@contextlib.contextmanager
def exclusive_host_locks(journal):
    """Use the already installed runner/telemetry locks, never create new ones."""
    need(journal.name=='private-task-state.json', 'installed journal path')
    need(os.getuid()!=0, 'unprivileged installed user required')
    with contextlib.ExitStack() as stack:
        for name in ('private-task.lock','telemetry.lock'):
            fd=os.open(str(journal.parent/name),os.O_RDWR|os.O_NOFOLLOW)
            stack.callback(os.close,fd)
            info=os.fstat(fd)
            need(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and
                 not info.st_mode & 0o077, 'unsafe host lock')
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('repo','journal','release','source'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--release-pin',required=True);p.add_argument('--base',required=True)
    p.add_argument('--apply',action='store_true');p.add_argument('--expected-remote')
    a=p.parse_args()
    need(hexpin(a.base,40),'base format')
    release=a.release.read_bytes(); journal=a.journal.read_bytes(); source=a.source.read_bytes()
    q=git(a.repo,'show',a.base+':'+QUEUE);r=git(a.repo,'show',a.base+':'+RECEIPTS)
    out=prepare(q,r,journal,release,a.release_pin,source,base=a.base,now=int(time.time()))
    if not a.apply:
        print(json.dumps({'status':'PREPARED_NOT_PUBLISHED','queue_sha256':sha(out)}));return
    need(bool(a.expected_remote) and sha(a.expected_remote.encode())==parse(release)['remote_sha256'],
         'independently pinned remote required')
    with exclusive_host_locks(a.journal):
        need(a.journal==Path.home()/'.albumist-oci'/'private-task-state.json', 'installed journal required')
        need(not a.journal.is_symlink() and a.journal.stat().st_uid==os.getuid() and
             not a.journal.stat().st_mode & 0o077, 'unsafe journal')
        candidate=stage(a.repo,a.base,out)
        # Recheck freshness and exact journal after remote-head acquisition.
        def recheck():
            need(prepare(q,r,a.journal.read_bytes(),release,a.release_pin,source,base=a.base,now=int(time.time())+30)==out,'prepublication drift')
        publish(a.repo,a.base,candidate,a.expected_remote,before_push=recheck)
    print(json.dumps({'status':'PUBLISHED_READBACK','commit':candidate,'worker_completed':False}))


if __name__=='__main__':
    main()
