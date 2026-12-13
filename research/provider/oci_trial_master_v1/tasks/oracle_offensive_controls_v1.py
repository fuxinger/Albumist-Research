"""Candidate exact-input aggregate cache and recovery controls on existing Oracle.
Generated fixtures only. Read-only known worker reconciliation; no production scheduler change."""
import collections, datetime as dt, fcntl, hashlib, json, os, re, shutil, sqlite3, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-offensive-controls-v1'
JOB=ROOT/TASK
HEX=re.compile('[a-f0-9]{64}')
KEYS={'schema','task','input_sha256','source_sha256','runtime_sha256','parameters_sha256','policy_sha256','split'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def cache_key(x):
    need(type(x) is dict and set(x)==KEYS and x['schema']=='albumist-aggregate-cache-v1','KEY_SCHEMA')
    need(re.fullmatch('[a-z0-9-]{1,64}',x['task']) is not None,'TASK')
    need(x['split'] in ('generated','development','validation'),'NO_HOLDOUT_CACHE')
    need(all(isinstance(x[k],str) and HEX.fullmatch(x[k]) for k in KEYS if k.endswith('_sha256')),'PIN')
    return sha(canonical(x))
def aggregate_only(x):
    # This candidate deliberately accepts only a small flat numeric aggregate.
    need(type(x) is dict and 1<=len(x)<=64,'VALUE_SCHEMA')
    for k,v in x.items():
        need(re.fullmatch('[a-z][a-z0-9_]{0,40}',k) is not None and type(v) in (int,float,bool),'AGGREGATE_ONLY')
    b=canonical(x);need(len(b)<=8192,'VALUE_BOUND');return b
class Cache:
    def __init__(self,path):
        self.db=sqlite3.connect(str(path),timeout=2,isolation_level=None)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS cache(k TEXT PRIMARY KEY, contract BLOB NOT NULL, payload BLOB NOT NULL, digest TEXT NOT NULL)')
    def close(self):self.db.close()
    def get(self,x):
        k=cache_key(x)
        row=self.db.execute('SELECT contract,payload,digest FROM cache WHERE k=?',(k,)).fetchone()
        if row is None:return None
        c,b,h=row
        need(c==canonical(x) and sha(b)==h,'CACHE_INTEGRITY')
        value=json.loads(b);need(aggregate_only(value)==b,'CACHE_VALUE')
        return value
    def put(self,x,value):
        k=cache_key(x);b=aggregate_only(value);c=canonical(x);h=sha(b)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            old=self.db.execute('SELECT contract,payload,digest FROM cache WHERE k=?',(k,)).fetchone()
            need(old is None or old==(c,b,h),'IMMUTABLE_CONFLICT')
            if old is None:self.db.execute('INSERT INTO cache VALUES(?,?,?,?)',(k,c,b,h))
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK');raise
        return old is None
def sample():
    def ticks():
        with open('/proc/stat') as f:r=f.readline().split()
        need(r[0]=='cpu' and len(r)>=9,'CPU')
        return [int(x) for x in r[1:9]]
    before=ticks();rows=[]
    for _ in range(5):
        time.sleep(2);after=ticks();d=[b-a for a,b in zip(before,after)];before=after
        need(min(d)>=0 and sum(d)>0,'CPU_DELTA')
        with open('/proc/meminfo') as f:m=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
        rows.append(dict(cpu_busy_percent=round(100*sum(d[i] for i in (0,1,2,5,6))/sum(d),3),cpu_iowait_percent=round(100*d[4]/sum(d),3),cpu_steal_percent=round(100*d[7]/sum(d),3),memory_available_gib=round(m/2**20,3)))
    return dict(samples=rows,sample_count=len(rows),logical_cpus=os.cpu_count(),affinity_cpus=len(os.sched_getaffinity(0)),root_free_gib=round(shutil.disk_usage(ROOT).free/2**30,3))
def classify(r):
    # A numerical observation cannot authorize a workload without authenticated leases and profile.
    if r['root_free_gib']<15 or min(x['memory_available_gib'] for x in r['samples'])<8:return 'RESERVE_LOW'
    if max(x['cpu_iowait_percent'] for x in r['samples'])>=15 or max(x['cpu_steal_percent'] for x in r['samples'])>=10:return 'CONTENTION'
    if max(x['cpu_busy_percent'] for x in r['samples'])>=85:return 'CPU_BUSY'
    return 'PROFILE_AND_LEASE_EVIDENCE_REQUIRED'
def known_worker():
    # Fixed local files only. No raw process inventory, PID command lines, log contents or credentials.
    p=ROOT/'offensive-package-build.lock'
    if not p.is_file():return 'NO_LOCK_FILE'
    try:
        with p.open('rb') as f:
            try:fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
            except BlockingIOError:return 'PACKAGE_BUILD_LOCK_HELD'
            return 'PACKAGE_BUILD_LOCK_FREE'
    except OSError:return 'LOCK_UNAVAILABLE'
class Controls(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'cache.sqlite'
        self.c=Cache(self.path)
        self.x=dict(schema='albumist-aggregate-cache-v1',task='generated-check',split='generated',**{k:'a'*64 for k in KEYS if k.endswith('_sha256')})
    def tearDown(self):self.c.close();self.tmp.cleanup()
    def test_roundtrip(self):
        self.assertIsNone(self.c.get(self.x));self.assertTrue(self.c.put(self.x,{'count':12}));self.assertEqual(self.c.get(self.x),{'count':12})
    def test_idempotent(self):
        self.c.put(self.x,{'count':1});self.assertFalse(self.c.put(self.x,{'count':1}))
    def test_change_input(self):
        self.c.put(self.x,{'count':1});self.assertIsNone(self.c.get(dict(self.x,input_sha256='b'*64)))
    def test_change_policy(self):
        self.c.put(self.x,{'count':1});self.assertIsNone(self.c.get(dict(self.x,policy_sha256='b'*64)))
    def test_scope(self):
        self.c.put(self.x,{'count':1});self.assertIsNone(self.c.get(dict(self.x,split='development')))
        with self.assertRaisesRegex(ValueError,'NO_HOLDOUT_CACHE'):self.c.get(dict(self.x,split='holdout'))
    def test_conflict(self):
        self.c.put(self.x,{'count':1})
        with self.assertRaisesRegex(ValueError,'IMMUTABLE_CONFLICT'):self.c.put(self.x,{'count':2})
        self.assertEqual(self.c.get(self.x),{'count':1})
    def test_corruption(self):
        self.c.put(self.x,{'count':1});self.c.db.execute("UPDATE cache SET digest='bad'")
        with self.assertRaisesRegex(ValueError,'CACHE_INTEGRITY'):self.c.get(self.x)
    def test_reopen(self):
        self.c.put(self.x,{'count':1});self.c.close();self.c=Cache(self.path);self.assertEqual(self.c.get(self.x),{'count':1})
    def test_uncommitted_recovery(self):
        self.c.db.execute('BEGIN IMMEDIATE')
        self.c.db.execute('INSERT INTO cache VALUES(?,?,?,?)',(cache_key(self.x),canonical(self.x),b'{}',sha(b'{}')))
        self.c.close();self.c=Cache(self.path);self.assertIsNone(self.c.get(self.x))
    def test_two_connections(self):
        self.c.put(self.x,{'count':1});other=Cache(self.path)
        try:self.assertFalse(other.put(self.x,{'count':1}));self.assertEqual(other.get(self.x),{'count':1})
        finally:other.close()
    def test_aggregate_only(self):
        with self.assertRaisesRegex(ValueError,'AGGREGATE_ONLY'):self.c.put(self.x,{'text':'secret'})
    def test_reserve(self):
        r=dict(root_free_gib=20,samples=[dict(memory_available_gib=10,cpu_busy_percent=10,cpu_iowait_percent=0,cpu_steal_percent=0)])
        self.assertEqual(classify(r),'PROFILE_AND_LEASE_EVIDENCE_REQUIRED')
        self.assertEqual(classify(dict(r,root_free_gib=14)),'RESERVE_LOW')
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    # Synchronous runner already owns telemetry.lock.
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='offensive-control-report-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/('oracle-'+TASK+'.json')
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private Oracle candidate cache and recovery controls',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    JOB.mkdir(mode=0o700);start=time.monotonic()
    report=dict(schema='albumist-oracle-offensive-controls-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Candidate generated aggregate cache and transaction recovery controls, short actual host measurement. No scheduler integration, automatic dispatch, complete worker inventory or cost verification.',scientific_admission=False,manual_media_review=False,pixels_read=0,dispatch_authorized=False,cost_balance_verified=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==12,'CONTROLS')
        report['fixture_controls']=p.testsRun
        report['known_package_build_lock']=known_worker()
        r=sample();report.update(resources=r,resource_advisory=classify(r),status='CANDIDATE_CONTROLS_COMPLETE')
    except Exception as e:
        report.update(status='CANDIDATE_CONTROLS_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='CANDIDATE_CONTROLS_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
