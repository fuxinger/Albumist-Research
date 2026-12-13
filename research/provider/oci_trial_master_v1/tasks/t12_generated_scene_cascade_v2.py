"""Generated T12 encoded scene-cut comparison, development only.
Compare fixed algorithms on predeclared generated scenes, no manual media review."""
import datetime as dt, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='t12-generated-scene-cascade-v2'
JOB=ROOT/TASK
BUILD=ROOT/'oracle-offensive-toolchain-v3'
FF=BUILD/'video-env'/'bin'/'ffmpeg'
PY=BUILD/'vision-env'/'bin'/'python'
HARD=600
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def read(p,n):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=n,'FILE_SCOPE')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e.update(PYTHONNOUSERSITE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');return e
def headroom():
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    with open('/proc/meminfo') as f:m=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
    need(m>=12*1024**2,'RAM_RESERVE')
def score(pred,truth,tol=1):
    # Ordered one-to-one maximum-cardinality matching for sorted event times.
    i=j=tp=0
    p=sorted(set(pred));t=sorted(set(truth))
    while i<len(p) and j<len(t):
        if p[i]<t[j]-tol:i+=1
        elif p[i]>t[j]+tol:j+=1
        else:tp+=1;i+=1;j+=1
    return dict(tp=tp,fp=len(p)-tp,fn=len(t)-tp)
def cases():
    # Fixed seeds, no threshold optimization on this evaluation.
    return [(kind,seed,codec) for kind in ('hard_cut','double_cut','flash','histogram_cut','fade','motion','pan','brightness_step','short_scene','static') for seed in range(4) for codec in ('ffv1','libx264')]
def compute():
    import collections,statistics
    import numpy as np
    import cv2
    cv2.setNumThreads(1)
    N=48;H=W=96;fps=8
    yy,xx=np.indices((H,W))
    methods=('pixel','histogram','edge','persistent_pixel','persistent_hybrid')
    def fixture(kind,seed):
        rng=np.random.default_rng(6000+seed)
        # Structured texture with deterministic motion and dissimilar color/layout.
        a=np.zeros((H,W,3),np.uint8);a[:]=[35+seed*3,45,165]
        a[(xx//12+yy//12)%2==0]=[95,105,215]
        b=np.zeros_like(a);b[:]=[175,55,35]
        b[(xx//8)%2==0]=[240,130,50]
        checker=np.repeat((((xx//8+yy//8)%2)*255).astype(np.uint8)[:,:,None],3,2)
        cut=20+seed
        frames=[];truth=[]
        for i in range(N):
            z=a.copy()
            if kind=='hard_cut':z=(a if i<cut else b).copy();truth=[cut]
            elif kind=='double_cut':z=(a if i<12+seed else b if i<34-seed else checker).copy();truth=[12+seed,34-seed]
            elif kind=='flash':z=np.full_like(a,255) if i==cut else a.copy()
            elif kind=='histogram_cut':z=(checker if i<cut else 255-checker).copy();truth=[cut]
            elif kind=='fade':
                alpha=min(1,max(0,(i-8)/30));z=np.rint((1-alpha)*a+alpha*b).astype(np.uint8)
            elif kind=='motion':
                x=(i*3+seed)%72;z[20:44,x:x+20]=[245,235,20]
            elif kind=='pan':z=np.roll(a,i*2,axis=1)
            elif kind=='brightness_step':
                z=np.clip(a.astype(np.int16)+(65 if i>=cut else 0),0,255).astype(np.uint8)
            elif kind=='short_scene':z=(b if cut<=i<cut+3 else a).copy();truth=[cut,cut+3]
            elif kind!='static':raise ValueError('CASE')
            # Small independent sensor-like noise, generated deterministically.
            noise=rng.integers(-2,3,z.shape,dtype=np.int16)
            frames.append(np.clip(z.astype(np.int16)+noise,0,255).astype(np.uint8))
        return np.stack(frames),truth
    def ff(args,raw=None):
        p=subprocess.run([str(FF),'-nostdin','-v','error']+args,input=raw,capture_output=True,env=env(),timeout=20)
        need(p.returncode==0,'CODEC_EXECUTION');return p.stdout
    totals={k:collections.Counter() for k in methods};slices={};times={k:[] for k in methods};raw_rows=[]
    for case,(kind,seed,codec) in enumerate(cases()):
        t=time.monotonic();frames,truth=fixture(kind,seed)
        p=JOB/('generated-%03d.mkv'%case)
        opts=['-c:v',codec,'-threads','1']+(['-pix_fmt','yuv420p','-crf','20'] if codec=='libx264' else ['-pix_fmt','bgr0'])
        ff(['-f','rawvideo','-pix_fmt','rgb24','-s','96x96','-r',str(fps),'-i','pipe:0']+opts+[str(p)],frames.tobytes())
        data=ff(['-threads','1','-i',str(p),'-an','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
        need(len(data)==N*H*W*3,'FRAME_COUNT')
        v=np.frombuffer(data,np.uint8).reshape(N,H,W,3).astype(np.float32)/255
        enc_hash=sha(read(p,8*1024**2));p.unlink()
        def pix(a,b):return float(np.mean(np.abs(a-b)))
        t0=time.perf_counter();pd=np.mean(np.abs(np.diff(v,axis=0)),axis=(1,2,3))
        pp=[i+1 for i,x in enumerate(pd) if x>=.18];times['pixel'].append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter();hist=np.stack([np.concatenate([np.histogram(z[:,:,k],bins=16,range=(0,1))[0]/(H*W) for k in range(3)]) for z in v]);hd=np.sum(abs(np.diff(hist,axis=0)),axis=1)/6
        hp=[i+1 for i,x in enumerate(hd) if x>=.30];times['histogram'].append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter();gray=[cv2.cvtColor((z*255).astype(np.uint8),cv2.COLOR_RGB2GRAY) for z in v]
        edges=[cv2.Canny(z,60,120)>0 for z in gray];ed=np.array([np.mean(np.logical_xor(a,b)) for a,b in zip(edges,edges[1:])])
        ep=[i+1 for i,x in enumerate(ed) if x>=.12];times['edge'].append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter()
        # A two-sided isolated flash veto, not simply a look-ahead that
        # can falsely report the frame after a flash.
        def flash_boundary(k):
            return ((k+1<N and pix(v[k-1],v[k+1])<.08 and pd[k]>=.18) or (k>=2 and pix(v[k-2],v[k])<.08 and pd[k-2]>=.18))
        pers=[k for k in pp if k+1<N and not flash_boundary(k) and pix(v[k-1],v[k+1])>=.18]
        times['persistent_pixel'].append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter()
        # Suppress uniform exposure steps using spatially centered channel
        # residuals; keep large structural or color-composition changes.
        hybrid=[]
        for k in sorted(set(pp+hp+ep)):
            if k+1>=N or flash_boundary(k):continue
            d=v[k]-v[k-1];res=float(np.mean(abs(d-d.mean(axis=(0,1),keepdims=True))))
            color=float(np.std(d.mean(axis=(0,1))))
            if (res>=.10 or color>=.09) and (pix(v[k-1],v[k+1])>=.18 or ed[k-1]>=.12):hybrid.append(k)
        times['persistent_hybrid'].append((time.perf_counter()-t0)*1000)
        preds=dict(zip(methods,(pp,hp,ep,pers,hybrid)))
        for method,pr in preds.items():
            r=score(pr,truth);r['exact']=int(pr==truth);totals[method].update(r);totals[method]['cases']+=1
            key=kind+'_'+method;slices.setdefault(key,collections.Counter()).update(r)
            raw_rows.append(dict(case=case,kind=kind,codec=codec,seed=seed,method=method,truth=truth,predicted=pr,encoded_sha256=enc_hash,**r))
    def metrics(x):
        d=dict(x);d['f1']=2*d['tp']/max(1,2*d['tp']+d['fp']+d['fn']);return d
    raw=json.dumps(raw_rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    (JOB/'generated-metrics.json').write_bytes(raw)
    return dict(cases=len(cases()),decoded_frames=len(cases())*N,method_count=len(methods),comparisons=len(raw_rows),metrics={k:dict(metrics(v),median_incremental_stage_ms=statistics.median(times[k])) for k,v in totals.items()},slices={k:metrics(v) for k,v in slices.items()},local_metrics_sha256=sha(raw),timing_scope='Incremental feature or decision stage only; hybrid uses previous stages, not end-to-end arm latency.',holdout_used=False,scientific_admission=False)
class Controls(unittest.TestCase):
    def test_exact(self):self.assertEqual(score([10,20],[10,20]),dict(tp=2,fp=0,fn=0))
    def test_one_to_one(self):self.assertEqual(score([9,10,11],[10]),dict(tp=1,fp=2,fn=0))
    def test_empty(self):self.assertEqual(score([],[]),dict(tp=0,fp=0,fn=0))
    def test_tolerance(self):self.assertEqual(score([8,21],[10,20]),dict(tp=1,fp=1,fn=1))
    def test_cases(self):self.assertEqual(len(set(cases())),80)
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='scene-report-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/('oracle-'+TASK+'.json')
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private generated scene detection comparison',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);start=time.monotonic()
    report=dict(schema='albumist-t12-generated-scene-cascade-v2',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='80 generated encoded clips, fixed hard-cut truth; fades and illumination changes deliberately treated as non-hard-cuts. No natural-film, semantic event, independent holdout or native iPhone accuracy claim.',manual_media_review=False,private_media_accessed=False,scientific_admission=False,holdout_used=False)
    try:
        need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD)<t.DEADLINE,'SCOPE');headroom()
        prior=json.loads(read(BUILD/'status.json',512*1024));need(prior.get('source_blob')=='de9e0c227545a00b8292d5f89d9abe964afb2ccc' and prior['status']=='TOOLCHAIN_COMPLETE','BUILD_PIN')
        for g in ('video','vision'):
            need(sha(read(BUILD/(g+'-pinned-plan.json'),4*1024**2))==prior['groups'][g]['plan_sha256'],'PLAN_PIN')
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==5,'FIXTURES');report['fixture_controls']=p.testsRun
        with (ROOT/'offensive-package-build.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);headroom()
            p=subprocess.run([str(PY),'-I',str(JOB/'worker.py'),'--compute'],env=env(),cwd=str(JOB),capture_output=True,timeout=450)
            need(p.returncode==0 and len(p.stdout)<=256*1024,'COMPUTE_FAILED');result=json.loads(p.stdout)
            need(result['cases']==80 and result['comparisons']==400,'RESULT_COUNT');report.update(result,status='GENERATED_SCENE_COMPARISON_COMPLETE')
    except Exception as e:
        report.update(status='GENERATED_SCENE_COMPARISON_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='GENERATED_SCENE_COMPARISON_COMPLETE' else 75
def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<t.DEADLINE,'SCOPE')
    headroom();JOB.mkdir(mode=0o700);own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2);need(proc.poll() is None,'WORKER_EXITED');print('SCENE_WORKER_LAUNCHED_NOT_COMPLETED');return 0
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif a==['--compute']:print(json.dumps(compute(),sort_keys=True,allow_nan=False))
    elif a==['--worker']:sys.exit(worker())
    else:need(not a,'ARGUMENTS');sys.exit(launch())
