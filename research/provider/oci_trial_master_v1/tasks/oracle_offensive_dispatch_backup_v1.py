"""Generated provider routing controls and actual local aggregate-receipt backup.
Advisory only. Never launch providers or copy media, credentials, or raw logs."""
import datetime as dt, gzip, hashlib, io, json, math, os, re, shutil, sys, tarfile, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-offensive-dispatch-backup-v1'
JOB=ROOT/TASK
RECEIPTS={
 'oracle-software-inventory-v1':('0561f9a36d10ad187e7b78818a812966a4d2d12a','SOFTWARE_INVENTORY_COMPLETE'),
 'oracle-offensive-controls-v1':('9a3047714d73e4f3418d2743ac40f022776408e9','CANDIDATE_CONTROLS_COMPLETE'),
 'oracle-worker-reconcile-v1':('c50e360787cdb5caf0607c4e90452bb363ca1067','KNOWN_WORKERS_RECONCILED'),
 't07-ocr-live-cascade-v1':('f8f3ecd188586fa5c021b51187676142db993133','DEVELOPMENT_OCR_COMPLETE'),
 'oracle-offensive-toolchain-v2':('ef67111d78fc45ebe05bba5eef157c2bbd000c16','TOOLCHAIN_PARTIAL_OR_BLOCKED'),
 'oracle-offensive-toolchain-v3':('de9e0c227545a00b8292d5f89d9abe964afb2ccc','TOOLCHAIN_COMPLETE'),
 'oracle-offensive-runtime-validation-v1':('2959dc6eca8cf93e0d09168ce1adee126080aa7a','RUNTIME_VALIDATION_PARTIAL_OR_BLOCKED')
}
PROVIDERS=('oracle','kaggle','deepnote')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def read(p,n):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=n,'FILE_SCOPE')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def utc(s):
    v=dt.datetime.fromisoformat(s.replace('Z','+00:00'));need(v.utcoffset() is not None,'UTC');return v
def num(x,lo,hi):
    need(type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi,'NUMBER');return x
def route(job,offers,now):
    """Choose one eligible candidate with measured total wall-clock cost.
    Caller must authenticate all proofs and acquire durable lifetime lease.
    No dispatch, provider connection, or automatic fallback on missing evidence."""
    def done(state,**x):return dict(state=state,dispatch_authorized=False,additional_personal_cost_authorized=False,**x)
    try:
        if not all(job.get(k) is True for k in ('reviewed','profile_verified','input_scope_verified','scientific_gate_satisfied')):
            return done('BLOCKED_JOB_GATE')
        if job.get('scope') not in ('generated','lawful_public_development','lawful_public_validation'):
            return done('BLOCKED_DATA_SCOPE')
        if job.get('private_media') is not False or job.get('holdout') is not False:
            return done('BLOCKED_DATA_SCOPE')
        ram=num(job['ram_gib'],0.01,65536);cpu=num(job['cpu_threads'],1,1024);disk=num(job['scratch_gib'],0,10**6)
        gpus=num(job['gpus'],0,16);seconds=num(job['max_seconds'],1,86400)
        eligible=[];reasons={}
        need(len(offers)<=3 and len({x['provider'] for x in offers})==len(offers),'OFFER_COUNT')
        for p in offers:
            name=p['provider'];need(name in PROVIDERS,'PROVIDER')
            reason=None
            if not all(p.get(k) is True for k in ('authenticated','quota_verified','cost_policy_verified','lease_inventory_verified','runtime_verified','profile_verified')):
                reason='MISSING_PROOF'
            elif not 0<=(utc(now)-utc(p['utc'])).total_seconds()<=300:reason='STALE'
            elif p.get('existing_authorized_resource') is not True:reason='RESOURCE_UNAUTHORIZED'
            elif num(p['max_personal_cost_eur'],0,10**6)!=0:reason='COST'
            elif num(p['quota_seconds_remaining'],0,10**9)<seconds:reason='QUOTA'
            elif num(p['available_cpu_threads'],0,1024)<cpu or num(p['available_ram_gib'],0,65536)<ram or num(p['available_scratch_gib'],0,10**6)<disk or num(p['available_gpus'],0,16)<gpus:reason='CAPACITY'
            else:
                cost=sum(num(p[k],0,86400*30) for k in ('measured_compute_seconds','measured_setup_seconds','measured_transfer_seconds','measured_queue_seconds'))
                if cost>seconds:reason='DEADLINE'
                else:eligible.append((cost,name))
            if reason:reasons[name]=reason
        if not eligible:return done('BLOCKED_NO_ELIGIBLE_PROVIDER',reasons=reasons)
        best=min(eligible)
        return done('CANDIDATE_ONLY',provider=best[1],predicted_total_seconds=best[0],reasons=reasons)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):return done('BLOCKED_INVALID_EVIDENCE')
def snapshot():
    rows=[]
    for name,(expected,status) in RECEIPTS.items():
        b=read(ROOT/name/'status.json',1024*1024);j=json.loads(b)
        need(j.get('source_blob')==expected and j.get('status')==status,'RECEIPT_PIN')
        # Backup only exact approved task identifiers, source and receipt digests,
        # status and time. No raw report contents, media metadata, or secrets.
        utc(j['utc'])
        rows.append(dict(task=name,source_blob=expected,status=status,receipt_sha256=sha(b),utc=j['utc']))
    return dict(schema='albumist-offensive-receipt-index-v1',entries=rows,scope='Digest index of seven local aggregate receipts; not a backup of corpus or raw artifacts.')
def backup(index):
    raw=canon(index)
    archive=JOB/'receipt-index.tar.gz'
    with archive.open('xb') as f:
        with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g:
            with tarfile.open(fileobj=g,mode='w|') as t:
                info=tarfile.TarInfo('receipt-index.json');info.size=len(raw);info.mode=0o400;info.mtime=0
                t.addfile(info,io.BytesIO(raw))
        f.flush();os.fsync(f.fileno())
    # No extractall; single bounded expected regular member, restore by explicit write.
    with tarfile.open(archive,'r:gz') as t:
        members=t.getmembers();need(len(members)==1 and members[0].name=='receipt-index.json' and members[0].isfile() and members[0].size==len(raw),'ARCHIVE_MEMBER')
        restored=t.extractfile(members[0]).read(len(raw)+1)
    need(restored==raw,'RESTORE_HASH')
    out=JOB/'restored-index.json'
    with out.open('xb') as f:f.write(restored);f.flush();os.fsync(f.fileno())
    archive.chmod(0o400);out.chmod(0o400)
    return dict(index_sha256=sha(raw),archive_sha256=sha(read(archive,1024*1024)),archive_bytes=archive.stat().st_size,restored_index_exact=True,entries=len(index['entries']),offsite_backup=False,corpus_backup=False)
class Controls(unittest.TestCase):
    def setUp(self):
        self.now='2026-12-13T18:00:00Z'
        self.j=dict(reviewed=True,profile_verified=True,input_scope_verified=True,scientific_gate_satisfied=True,scope='generated',private_media=False,holdout=False,ram_gib=2,cpu_threads=2,scratch_gib=1,gpus=0,max_seconds=1000)
        self.p=dict(provider='oracle',utc=self.now,authenticated=True,quota_verified=True,cost_policy_verified=True,lease_inventory_verified=True,runtime_verified=True,profile_verified=True,existing_authorized_resource=True,max_personal_cost_eur=0,quota_seconds_remaining=5000,available_cpu_threads=4,available_ram_gib=10,available_scratch_gib=10,available_gpus=0,measured_compute_seconds=30,measured_setup_seconds=10,measured_transfer_seconds=0,measured_queue_seconds=2)
    def r(self,offers=None):
        out=route(self.j,offers if offers is not None else [self.p],self.now)
        self.assertFalse(out['dispatch_authorized']);return out
    def test_candidate(self):self.assertEqual(self.r()['provider'],'oracle')
    def test_fastest(self):
        k=dict(self.p,provider='kaggle',measured_compute_seconds=1)
        self.assertEqual(self.r([self.p,k])['provider'],'kaggle')
    def test_transfer(self):
        k=dict(self.p,provider='kaggle',measured_compute_seconds=1,measured_transfer_seconds=100)
        self.assertEqual(self.r([self.p,k])['provider'],'oracle')
    def test_cost(self):
        self.p['max_personal_cost_eur']=.01;self.assertEqual(self.r()['state'],'BLOCKED_NO_ELIGIBLE_PROVIDER')
    def test_quota(self):
        self.p['quota_verified']=False;self.assertEqual(self.r()['reasons']['oracle'],'MISSING_PROOF')
    def test_stale(self):
        self.p['utc']='2026-12-13T17:00:00Z';self.assertEqual(self.r()['reasons']['oracle'],'STALE')
    def test_lease(self):
        self.p['lease_inventory_verified']=False;self.assertEqual(self.r()['state'],'BLOCKED_NO_ELIGIBLE_PROVIDER')
    def test_gpu(self):
        self.j['gpus']=1;self.assertEqual(self.r()['reasons']['oracle'],'CAPACITY')
    def test_private(self):
        self.j['private_media']=True;self.assertEqual(self.r()['state'],'BLOCKED_DATA_SCOPE')
    def test_holdout(self):
        self.j['holdout']=True;self.assertEqual(self.r()['state'],'BLOCKED_DATA_SCOPE')
    def test_no_profile(self):
        self.j['profile_verified']=False;self.assertEqual(self.r()['state'],'BLOCKED_JOB_GATE')
    def test_duplicate(self):self.assertEqual(self.r([self.p,self.p])['state'],'BLOCKED_INVALID_EVIDENCE')
    def test_nan(self):
        self.p['available_ram_gib']=float('nan');self.assertEqual(self.r()['state'],'BLOCKED_INVALID_EVIDENCE')
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    # Synchronous runner already holds telemetry lock.
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='offensive-receipt-backup-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/('oracle-'+TASK+'.json')
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private receipt index recovery and provider routing controls',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    JOB.mkdir(mode=0o700);start=time.monotonic()
    report=dict(schema='albumist-oracle-offensive-dispatch-backup-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Generated advisory routing policy controls and actual compressed digest-index restore. No provider launch, production integration, corpus backup or offsite restore test.',manual_media_review=False,private_media_accessed=False,scientific_admission=False,dispatch_authorized=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==13,'CONTROLS');report['fixture_controls']=p.testsRun
        index=snapshot();report['backup']=backup(index);report['index']=index
        report['status']='ROUTING_AND_INDEX_RESTORE_COMPLETE'
    except Exception as e:
        report.update(status='ROUTING_OR_RESTORE_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='ROUTING_AND_INDEX_RESTORE_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
