"""Generated T03/T04 technical comparisons. Not natural-photo, aesthetic or product truth."""
import datetime as dt, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='t03-t04-robustness-bundle-v1'
BUILD=ROOT/'oracle-offensive-toolchain-v3'
PY=BUILD/'vision-env'/'bin'/'python'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def score(tp,fp,fn):
    return dict(tp=tp,fp=fp,fn=fn,f1=2*tp/max(1,2*tp+fp+fn))
def ordering(v):
    # Larger values mean a better score. Ties count as half, not success.
    return sum(1 if a>b else .5 if a==b else 0 for i,a in enumerate(v) for b in v[i+1:]),len(v)*(len(v)-1)//2
def compute():
    import collections,statistics
    import cv2
    import numpy as np
    cv2.setNumThreads(1)
    cv2.setRNGSeed(20261213)
    N=64;S=256
    def fixture(i):
        # Distinct fixed generator family: repeated motifs and layout, with
        # shared low-frequency texture. Challenging near-neighbor negatives.
        rng=np.random.default_rng(832607+i);shared=np.random.default_rng(8120+i%8)
        coarse=shared.integers(25,190,(8,8,3),dtype=np.uint8)
        img=cv2.resize(coarse,(S,S),interpolation=cv2.INTER_CUBIC)
        for j in range(24):
            x,y=shared.integers(18,S-18,size=2).tolist()
            color=tuple(int(x) for x in shared.integers(30,230,size=3))
            cv2.circle(img,(x,y),int(shared.integers(4,13)),color,2)
        for j in range(18):
            x,y=rng.integers(25,S-25,size=2).tolist()
            color=tuple(int(x) for x in rng.integers(30,230,size=3))
            cv2.line(img,(x,y),(x+int(rng.integers(-15,16)),y+int(rng.integers(-15,16))),color,3)
        return img
    def jpg(x,q):
        ok,b=cv2.imencode('.jpg',x,[cv2.IMWRITE_JPEG_QUALITY,q]);need(ok,'ENCODE')
        y=cv2.imdecode(b,cv2.IMREAD_COLOR);need(y is not None,'DECODE');return y
    def features(x):
        g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
        a=cv2.resize(g,(9,8),interpolation=cv2.INTER_AREA)
        dh=(a[:,1:]>a[:,:-1]).ravel()
        p=cv2.dct(cv2.resize(g,(32,32),interpolation=cv2.INTER_AREA).astype(np.float32))[:8,:8].ravel()[1:]
        ph=p>np.median(p)
        h=np.concatenate([cv2.calcHist([x],[k],None,[16],[0,256]).ravel() for k in range(3)])
        h=h/max(1,h.sum())
        kp,des=cv2.ORB_create(nfeatures=300).detectAndCompute(g,None)
        return dh,ph,h,kp,des,g.shape,g.shape[0],g.shape[1]
    def similarity(a,b):
        d,p,h,k,des,*_=a;d2,p2,h2,k2,des2,*_=b
        dd=int(np.count_nonzero(d!=d2));pd=int(np.count_nonzero(p!=p2));hi=float(np.minimum(h,h2).sum())
        matches=0;inliers=0;mutual_inliers=0;coverage=0.;coverage_dst=0.
        if des is not None and des2 is not None and len(des2)>=2:
            pairs=cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(des,des2,k=2)
            good=[m for pair in pairs if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance]
            matches=len(good)
            if matches>=8:
                src=np.float32([k[m.queryIdx].pt for m in good]);dst=np.float32([k2[m.trainIdx].pt for m in good])
                mat,mask=cv2.findHomography(src,dst,cv2.RANSAC,3.0)
                if mat is not None and mask is not None and np.isfinite(mat).all():inliers=int(mask.sum())
            # Mutual descriptor checks and normalized inlier spatial spread.
            reverse=cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(des2,des,k=2) if len(des)>=2 else []
            rev={(m.trainIdx,m.queryIdx) for pair in reverse if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance}
            mutual=[m for m in good if (m.queryIdx,m.trainIdx) in rev]
            if len(mutual)>=8:
                src=np.float32([k[m.queryIdx].pt for m in mutual]);dst=np.float32([k2[m.trainIdx].pt for m in mutual])
                mat,mask=cv2.findHomography(src,dst,cv2.RANSAC,3.0)
                if mat is not None and mask is not None and np.isfinite(mat).all():
                    chosen=mask.ravel()!=0;mutual_inliers=int(chosen.sum())
                    if mutual_inliers>=3:
                        # ORB points from fixed 256x256 reference and known
                        # variant shapes; derive denominator from feature extent
                        # via supplied image dimensions, not truth labels.
                        coverage=float(cv2.contourArea(cv2.convexHull(src[chosen])))/(a[6]*a[7])
                        coverage_dst=float(cv2.contourArea(cv2.convexHull(dst[chosen])))/(b[6]*b[7])
        orb=matches>=8 and inliers>=8 and inliers/max(1,matches)>=.60
        strict=mutual_inliers>=8 and coverage>=.035 and coverage_dst>=.035
        return dict(dhash=dd<=8,phash=pd<=8,histogram=hi>=.92,geometry=orb,hybrid=(dd<=5 and pd<=5) or orb,mutual_geometry=strict,strict_hybrid=(dd<=5 and pd<=5) or strict)
    bases=[fixture(i) for i in range(N)]
    f=[features(x) for x in bases]
    arms=('dhash','phash','histogram','geometry','hybrid','mutual_geometry','strict_hybrid')
    counts={a:collections.Counter() for a in arms};slices={}
    def pair(a,b,truth,kind):
        r=similarity(a,b)
        for k,yes in r.items():
            label='tp' if truth and yes else 'fn' if truth else 'fp' if yes else 'tn'
            counts[k][label]+=1;slices.setdefault(kind+'_'+k,collections.Counter())[label]+=1
    for i,x in enumerate(bases):
        variants={'jpeg':jpg(x,45),'resize':cv2.resize(x,(104,104),interpolation=cv2.INTER_AREA),'crop':x[18:174,18:174].copy(),'rotate':cv2.rotate(x,cv2.ROTATE_90_CLOCKWISE),'brightness':np.clip(x.astype(np.int16)+35,0,255).astype(np.uint8),'exact':x.copy(),'compound':jpg(cv2.resize(x[20:236,20:236],(160,160)),35),'blur':cv2.GaussianBlur(x,(0,0),2)}
        for k,y in variants.items():pair(f[i],features(y),True,k)
        # Distinct generator identities, not arbitrary perceptual labels.
        for j in range(i+1,N):pair(f[i],f[j],False,'same_palette' if i%8==j%8 else 'different_palette')
    results={k:dict(score(v['tp'],v['fp'],v['fn']),tn=v['tn']) for k,v in counts.items()}
    # T04: known operator intensity, not natural perceptual quality or user taste.
    quality={};methods=('laplacian_variance','tenengrad','negative_noise_residual')
    def quality_scores(x):
        g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)
        sx=cv2.Sobel(g,cv2.CV_32F,1,0);sy=cv2.Sobel(g,cv2.CV_32F,0,1)
        return dict(laplacian_variance=float(cv2.Laplacian(g,cv2.CV_32F).var()),tenengrad=float((sx*sx+sy*sy).mean()),negative_noise_residual=-float(np.abs(g-cv2.medianBlur(g,3)).mean()))
    for i,x in enumerate(bases):
        rng=np.random.default_rng(9000+i);noise=rng.normal(size=x.shape)
        seq={'blur':[x]+[cv2.GaussianBlur(x,(0,0),s) for s in (1,2,4)],
             'noise':[x]+[np.clip(x.astype(np.float32)+s*noise,0,255).astype(np.uint8) for s in (5,15,30)],
             'jpeg':[x]+[jpg(x,q) for q in (70,30,10)]}
        for kind,ys in seq.items():
            m=[quality_scores(y) for y in ys]
            for k in methods:
                win,total=ordering([v[k] for v in m]);r=quality.setdefault(kind+'_'+k,[0.,0])
                r[0]+=win;r[1]+=total
    return dict(generated_base_groups=N,positive_pairs=N*8,negative_pairs=N*(N-1)//2,similarity_methods=results,similarity_slices={k:dict(v) for k,v in slices.items()},quality_ordering={k:dict(ordered_pairs=v[0],total_pairs=v[1],agreement=v[0]/v[1]) for k,v in quality.items()},quality_methods=len(methods),quality_scope='Agreement with generated operator severity only; not perceptual quality or aesthetic truth.',synthetic_only=True,holdout_used=False,scientific_admission=False)
class Controls(unittest.TestCase):
    def test_exact(self):self.assertEqual(score(2,0,0)['f1'],1)
    def test_missed(self):self.assertEqual(score(0,0,2)['f1'],0)
    def test_order(self):self.assertEqual(ordering([3,2,1]),(3,3))
    def test_tie(self):self.assertEqual(ordering([2,2]),(.5,1))
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='ocr-source-metadata-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        p=repo/('oracle-'+TASK+'.json')
        with p.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(p)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private independent OCR source metadata preflight',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    job=ROOT/TASK;job.mkdir(mode=0o700);start=time.monotonic()
    report=dict(schema='albumist-t03-t04-robustness-bundle-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Fixed distinct generated family, seven similarity arms, mutual matching and spatial coverage ablation, eight edit types and three degradation measures. No natural photos, independent real reference, scientific or product acceptance.',manual_media_review=False,private_media_accessed=False,scientific_admission=False,holdout_used=False)
    try:
        s=json.loads((BUILD/'status.json').read_bytes());need(s.get('source_blob')=='de9e0c227545a00b8292d5f89d9abe964afb2ccc' and s['status']=='TOOLCHAIN_COMPLETE','RUNTIME_SOURCE')
        need(sha((BUILD/'vision-pinned-plan.json').read_bytes())==s['groups']['vision']['plan_sha256'],'PLAN_PIN')
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==4,'CONTROLS');report['fixture_controls']=p.testsRun
        with (ROOT/'offensive-package-build.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            with open('/proc/meminfo') as f:m=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
            need(m>=12*1024**2,'RAM_RESERVE')
            env={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
            env.update(PYTHONNOUSERSITE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
            p=subprocess.run([str(PY),'-I',str(Path(__file__).resolve()),'--compute'],cwd=str(job),env=env,capture_output=True,timeout=100)
            need(p.returncode==0 and len(p.stdout)<=256*1024,'COMPUTE_FAILED')
            result=json.loads(p.stdout);need(result['positive_pairs']==512 and result['negative_pairs']==2016,'PAIR_COUNT')
            report.update(result,status='GENERATED_COMPARISON_COMPLETE')
    except Exception as e:
        report.update(status='GENERATED_COMPARISON_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='GENERATED_COMPARISON_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--compute']:print(json.dumps(compute(),sort_keys=True,allow_nan=False))
    elif not sys.argv[1:]:sys.exit(main())
    else:raise ValueError('ARGUMENTS')
