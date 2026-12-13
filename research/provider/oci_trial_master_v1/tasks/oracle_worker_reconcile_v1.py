"""Read-only reconciliation of known bounded Oracle workers and local terminal artifacts.
No process termination, retries, new resources, private media or raw process output."""
import datetime as dt, fcntl, hashlib, json, os, re, shutil, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-worker-reconcile-v1'
JOBS={
 'oracle-offensive-toolchain-v1':('bd0aff8eebbc8b6729b6cbb2d6176e1c12e6b42f',('TOOLCHAIN_COMPLETE','TOOLCHAIN_PARTIAL_OR_BLOCKED','TOOLCHAIN_BLOCKED')),
 'oracle-offensive-toolchain-v2':('ef67111d78fc45ebe05bba5eef157c2bbd000c16',('TOOLCHAIN_COMPLETE','TOOLCHAIN_PARTIAL_OR_BLOCKED','TOOLCHAIN_BLOCKED')),
 't07-ocr-live-cascade-v1':('f8f3ecd188586fa5c021b51187676142db993133',('DEVELOPMENT_OCR_COMPLETE','DEVELOPMENT_OCR_BLOCKED')),
 't07-mannheim-ocr-expansion-v1':('b3015f5e691c1d023cb02748879f8216bbed88bc',('DEVELOPMENT_OCR_COMPLETE','DEVELOPMENT_OCR_BLOCKED')),
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def read(p,n):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=n,'FILE_SCOPE')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def match(args,paths):
    # Recognize the exact worker script argument plus its exact mode.
    # No substring or process-name-only matches.
    if len(args)!=3 or args[2]!=b'--worker':return None
    return paths.get(args[1])
def workers():
    uid=os.getuid();paths={os.fsencode(str(ROOT/k/'worker.py')):k for k in JOBS}
    counts={k:0 for k in JOBS};denied=0;examined=0
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            if p.stat().st_uid!=uid:continue
            examined+=1;need(examined<=4096,'PROCESS_SCAN_BOUND')
            with (p/'cmdline').open('rb') as f:raw=f.read(16385)
            if len(raw)>16384:denied+=1;continue
            k=match(raw.rstrip(b'\0').split(b'\0'),paths)
            if k:counts[k]+=1
        except (FileNotFoundError,ProcessLookupError):continue
        except (PermissionError,OSError):denied+=1
    return counts,examined,denied
def lock_state(p):
    if not p.exists():return 'ABSENT'
    if p.is_symlink() or not p.is_file():return 'INVALID'
    try:
        with p.open('rb') as f:
            try:fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
            except BlockingIOError:return 'HELD'
            return 'FREE'
    except OSError:return 'UNKNOWN'
def classify(exists,source_ok,terminal,active):
    if not exists:return 'NOT_CREATED' if not active else 'INCONSISTENT'
    if not source_ok:return 'SOURCE_UNVERIFIED'
    if active>1:return 'MULTIPLE_MATCHES'
    if active and terminal:return 'TERMINAL_LOCAL_WORKER_STILL_PRESENT'
    if active:return 'WORKER_MATCHED'
    if terminal:return 'LOCAL_TERMINAL_PRESENT'
    return 'UNRESOLVED_NO_MATCH_NO_TERMINAL'
def job_state(k,n):
    path=ROOT/k;expected,allowed=JOBS[k]
    if not path.exists():return dict(state=classify(False,False,False,n),matching_workers=n)
    need(path.is_dir() and not path.is_symlink(),'JOB_SCOPE')
    valid=False;status=None;digest=None
    try:valid=blob(read(path/'worker.py',256*1024))==expected
    except (OSError,ValueError):pass
    if valid:
        try:
            raw=read(path/'status.json',1024*1024);j=json.loads(raw)
            if j.get('source_blob')==expected and j.get('status') in allowed:
                status=j['status'];digest=sha(raw)
        except (OSError,ValueError):pass
    return dict(state=classify(True,valid,status is not None,n),matching_workers=n,source_pin_matches=valid,local_terminal=status,local_terminal_sha256=digest,worker_lock=lock_state(path/'worker.lock'))
def resources():
    with open('/proc/meminfo') as f:d={x.split(':')[0]:int(x.split()[1]) for x in f if x.startswith(('MemTotal:','MemAvailable:'))}
    need(0<=d['MemAvailable']<=d['MemTotal'],'RAM')
    return dict(logical_cpus=os.cpu_count(),affinity_cpus=len(os.sched_getaffinity(0)),ram_available_gib=round(d['MemAvailable']/2**20,3),root_free_gib=round(shutil.disk_usage(ROOT).free/2**30,3))
class Controls(unittest.TestCase):
    def test_exact(self):self.assertEqual(match([b'/usr/bin/python3',b'/job/worker.py',b'--worker'],{b'/job/worker.py':'a'}),'a')
    def test_other(self):self.assertIsNone(match([b'/usr/bin/python3',b'/job/worker.py',b'--infer'],{b'/job/worker.py':'a'}))
    def test_suffix(self):self.assertIsNone(match([b'/usr/bin/python3',b'/other/job/worker.py',b'--worker'],{b'/job/worker.py':'a'}))
    def test_missing(self):self.assertEqual(classify(False,False,False,0),'NOT_CREATED')
    def test_active(self):self.assertEqual(classify(True,True,False,1),'WORKER_MATCHED')
    def test_unresolved(self):self.assertEqual(classify(True,True,False,0),'UNRESOLVED_NO_MATCH_NO_TERMINAL')
    def test_terminal(self):self.assertEqual(classify(True,True,True,0),'LOCAL_TERMINAL_PRESENT')
    def test_multiple(self):self.assertEqual(classify(True,True,False,2),'MULTIPLE_MATCHES')
    def test_bad_source(self):self.assertEqual(classify(True,False,True,0),'SOURCE_UNVERIFIED')
    def test_lock(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'l';self.assertEqual(lock_state(p),'ABSENT')
            with p.open('w') as f:
                fcntl.flock(f,fcntl.LOCK_EX);self.assertEqual(lock_state(p),'HELD')
            self.assertEqual(lock_state(p),'FREE')
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    # Synchronous runner already owns telemetry.lock.
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='worker-reconcile-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/('oracle-'+TASK+'.json')
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private known worker reconciliation aggregate',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    job=ROOT/TASK;job.mkdir(mode=0o700)
    report=dict(schema='albumist-oracle-worker-reconcile-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Point-in-time matching of four fixed known detached worker entrypoints and local terminal receipts, not complete host inventory or verified remote publication. No PID, command line, log contents or private data published.',worker_inventory_verified=False,cost_balance_verified=False,dispatch_authorized=False,retry_authorized=False,shutdown_authorized=False,manual_media_review=False,pixels_read=0)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==10,'CONTROLS');report['fixture_controls']=p.testsRun
        counts,examined,denied=workers()
        report.update(jobs={k:job_state(k,n) for k,n in counts.items()},own_uid_processes_examined=examined,unreadable_or_oversize_processes=denied,package_lock=lock_state(ROOT/'offensive-package-build.lock'),resources=resources(),status='KNOWN_WORKERS_RECONCILED')
    except Exception as e:
        report.update(status='WORKER_RECONCILE_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report['utc']=stamp()
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='KNOWN_WORKERS_RECONCILED' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
