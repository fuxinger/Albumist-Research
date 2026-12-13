"""Live, paired development-only execution of cached OCR cascade hypothesis.
Same public-document lines, no manual media review, no independent holdout or native iPhone claim."""
import collections, concurrent.futures, datetime as dt, fcntl, hashlib, json
import os, re, shutil, subprocess, sys, tempfile, time, unicodedata, unittest
import xml.etree.ElementTree as ET
from pathlib import Path

TASK='t07-ocr-live-cascade-v1'
ROOT=Path.home()/'.albumist-oci'
JOB=ROOT/TASK
COL=ROOT/'t07-mannheim-collection-v1'
CHECKPOINT='1d1eac7020adbdc60e6e17962674004d6817f1ec4b75fabc922164d1adb69a7c'
PREFIX=ROOT/'t07-ocr-runtime-isolated-v1'/'env'
ENGINE=PREFIX/'bin'/'tesseract'
TESS=PREFIX/'share'/'tessdata'
PY=ROOT/'generated-multisuite-stress-v1'/'venv'/'bin'/'python'
ENGINE_SHA='cb46b11c26e56927c6c4774db69aa9cff0e1b317616523282f036b55d8752b27'
MODELS={'deu':'19d219bbb6672c869d20a9636c6816a81eb9a71796cb93ebe0cb1530e2cdb22d','frk':'7cd1b541e9d3884b9546a7d292c4f349cdb45ff646b4b43166dfc5099a8ad1a1'}
PILOT_PAGES={'1820_84_0220.jpg':'36ce93b8e387b76755cef320ddbaa4cbff6ed716','1829_73_0295.jpg':'5f8583e935af4a2bd4bcde59095d4c176fa91c76','1871_65_0045.jpg':'7bd936ab20b9fc38c0558d35a484672273590b74','1938_41_0426.jpg':'bff7001cb3638312810f5f5986729506bb5ff78f'}
ARMS={'fixed_frk13':('frk','13'),'cascade_frk7_then13':('frk','7')}
SELECTION_PIN='134a8b2f94d69d83b30d28c05745951c9ce3683370b32564122bbe4a0c7bbb15'
TOOLCHAIN=ROOT/'oracle-offensive-toolchain-v1'
TOOLCHAIN_BLOB='bd0aff8eebbc8b6729b6cbb2d6176e1c12e6b42f'
N=16
HARD=3300
WORK=900
WAIT=2250
RESERVE=15*1024**3

def need(ok,why):
    if not ok: raise ValueError(why)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
def read(p,limit):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,'FILE_SCOPE')
    return p.read_bytes()
def pin_runtime():
    for path,expected,limit in [(ENGINE,ENGINE_SHA,64*1024**2)]+[(TESS/(n+'.traineddata'),h,128*1024**2) for n,h in MODELS.items()]:
        p=path.resolve();need(PREFIX.resolve() in p.parents and sha(read(p,limit))==expected,'RUNTIME_PIN')
def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e.update(OMP_THREAD_LIMIT='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONNOUSERSITE='1')
    return e
def headroom():
    need(shutil.disk_usage(ROOT).free>=RESERVE+1024**3,'DISK_RESERVE')
    with open('/proc/meminfo') as f:
        n=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
    need(n>=12*1024**2,'RAM_RESERVE')
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).split())
def edit(a,b):
    if len(b)>len(a):a,b=b,a
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1):curr.append(min(prev[j]+1,curr[-1]+1,prev[j-1]+(x!=y)))
        prev=curr
    return prev[-1]
def select(n,k):
    need(n>=k>0,'SAMPLE_SIZE')
    ids=[((2*i+1)*n)//(2*k) for i in range(k)]
    need(len(set(ids))==k,'SAMPLE_UNIQUE')
    return ids
def tag(e):return e.tag.rsplit('}',1)[-1]
def bbox(points,w,h):
    p=[tuple(map(int,t.split(','))) for t in points.split()]
    need(len(p)>=3 and all(len(q)==2 for q in p),'POLYGON')
    need(all(0<=x<w and 0<=y<h for x,y in p),'BOUNDS')
    x0=min(x for x,y in p);x1=max(x for x,y in p)+1
    y0=min(y for x,y in p);y1=max(y for x,y in p)+1
    need(x1>x0 and y1>y0,'AREA')
    return x0,y0,x1,y1
def lines(raw,name,w,h):
    need(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(),'XML_SCOPE')
    page=[x for x in ET.fromstring(raw).iter() if tag(x)=='Page']
    need(len(page)==1 and page[0].get('imageFilename')==name and int(page[0].get('imageWidth'))==w and int(page[0].get('imageHeight'))==h,'PAGE_IDENTITY')
    out=[];seen=set()
    for x in page[0].iter():
        if tag(x)!='TextLine':continue
        i=x.get('id');need(i and i not in seen,'LINE_ID');seen.add(i)
        coords=[y for y in x if tag(y)=='Coords']
        vals=[z.text or '' for y in x if tag(y)=='TextEquiv' for z in y if tag(z)=='Unicode']
        need(len(coords)==1 and len(vals)==1 and norm(vals[0]),'LINE_REFERENCE')
        out.append((i,bbox(coords[0].get('points'),w,h),norm(vals[0])))
    return out
def infer(crop,lang,psm):
    failed=False;pred=''
    try:
        p=subprocess.run([str(ENGINE),str(crop),'stdout','--tessdata-dir',str(TESS),'-l',lang,'--psm',psm,'--oem','1'],env=env(),capture_output=True,timeout=12)
        failed=p.returncode!=0 or len(p.stdout)>16384
        if not failed:pred=norm(p.stdout.decode('utf-8',errors='strict'))
    except (OSError,subprocess.TimeoutExpired,UnicodeError):failed=True
    return pred,failed
def one(job):
    token,page,crop,ref,arm=job
    lang,psm=ARMS[arm]
    t=time.monotonic();pred,failed=infer(crop,lang,psm);calls=1;fallback=0
    if arm=='cascade_frk7_then13' and (not pred or failed):
        pred,failed=infer(crop,'frk','13');calls+=1;fallback=1
    return dict(token=token,page=page,arm=arm,char_errors=edit(ref,pred),chars=len(ref),word_errors=edit(ref.split(),pred.split()),words=len(ref.split()),exact=int(ref==pred),empty=int(not pred),failures=int(failed),calls=calls,fallback=fallback,elapsed_ms=round((time.monotonic()-t)*1000,3))
def aggregate(rows):
    c=collections.Counter()
    for x in rows:
        c.update({k:x[k] for k in ('char_errors','chars','word_errors','words','exact','empty','failures','calls','fallback')})
        c['lines']+=1
    need(c['lines']>0 and c['chars']>0 and c['words']>0,'METRIC_SCOPE')
    return dict(c,cer=c['char_errors']/c['chars'],wer=c['word_errors']/c['words'],mean_elapsed_ms=sum(x['elapsed_ms'] for x in rows)/len(rows))
def atomic(p,raw):
    with tempfile.NamedTemporaryFile(dir=str(p.parent),delete=False) as f:
        tmp=Path(f.name);f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def choose_workers():
    def counters():
        with open('/proc/stat') as f:r=f.readline().split()
        need(r[0]=='cpu' and len(r)>=9,'CPU_COUNTERS');return [int(v) for v in r[1:9]]
    first=counters();time.sleep(2);d=[y-x for x,y in zip(first,counters())]
    need(min(d)>=0 and sum(d)>0,'CPU_DELTA')
    busy=100*sum(d[i] for i in (0,1,2,5,6))/sum(d)
    need(100*d[4]/sum(d)<15 and 100*d[7]/sum(d)<10 and busy<75,'HOST_CONTENTION')
    n=min(len(os.sched_getaffinity(0))-1,4 if busy<20 else 2 if busy<50 else 1)
    need(n>=1,'CPU_RESERVE');return n,round(busy,3)
def run_development():
    from PIL import Image,ImageOps
    started=time.monotonic();pin_runtime();headroom();workers,busy=choose_workers()
    checkpoint=read(COL/'state.json',1024**2);need(sha(checkpoint)==CHECKPOINT,'CHECKPOINT_PIN')
    state=json.loads(checkpoint);need(len(state)==101,'COLLECTION_SCOPE')
    pages={page:row['reference_blob'] for page,row in sorted(state.items()) if page not in PILOT_PAGES}
    need(len(pages)==97 and set(PILOT_PAGES)<=set(state),'EXPANSION_SCOPE')
    jobs=[];sampling=[];counts={};scratch=0
    with tempfile.TemporaryDirectory(prefix='crops-',dir=str(JOB)) as tmp:
        folder=Path(tmp)
        for page,pin in pages.items():
            need(re.fullmatch(r'[0-9]{4}_[0-9]+_[0-9]+\.jpg',page) and re.fullmatch('[a-f0-9]{40}',pin),'PAGE_SCOPE')
            need(time.monotonic()-started<WORK,'WORK_TIME_BOUND')
            row=state[page];need(row['reference_blob']==pin,'REFERENCE_PIN')
            raw=read(COL/'references'/page.replace('.jpg','.xml'),5*1024**2)
            need(blob(raw)==pin and sha(raw)==row['reference_sha256'],'REFERENCE_HASH')
            w,h=row['width'],row['height'];records=lines(raw,page,w,h);counts[page]=len(records)
            target=ROOT/'t07-mannheim-scan-v2'/page if page=='1820_84_0220.jpg' else COL/'images'/page
            need(sha(read(target,64*1024**2))==row['sha256'],'SCAN_HASH')
            with Image.open(target) as im:
                need(im.format=='JPEG' and im.size==(w,h),'SCAN_DIMENSIONS');im.load()
                for ix in select(len(records),min(N,len(records))):
                    line_id,box,ref=records[ix]
                    token=sha((page+'\0'+line_id).encode())
                    crop=im.crop(box).convert('L')
                    # Identical fixed 8px white border for all arms; no ground-truth-guided tuning.
                    crop=ImageOps.expand(crop,border=8,fill=255)
                    p=folder/(token+'.png');crop.save(p)
                    scratch+=p.stat().st_size
                    need(scratch<=512*1024**2,'SCRATCH_BOUND')
                    sampling.append(dict(page=page,line_id=line_id,token=token,ordinal=ix,box=list(box),crop_sha256=sha(p.read_bytes())))
                    for arm in ARMS:jobs.append((token,page,p,ref,arm))
        need(len(sampling)==sum(min(N,n) for n in counts.values()) and len(jobs)==len(sampling)*len(ARMS),'JOB_COUNT')
        selection=(json.dumps(sampling,sort_keys=True,ensure_ascii=False)+'\n').encode()
        need(sha(selection)==SELECTION_PIN,'SELECTION_PARITY')
        atomic(JOB/'selection.json',selection)
        rows=[]
        # Chunked execution bounds the queued work and preserves completed aggregates.
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool, (JOB/'metrics.jsonl').open('xb') as log:
            for i in range(0,len(jobs),32):
                need(time.monotonic()-started<WORK,'WORK_TIME_BOUND')
                batch=list(pool.map(one,jobs[i:i+32]));rows.extend(batch)
                for x in batch:log.write((json.dumps(x,sort_keys=True)+'\n').encode())
                log.flush();os.fsync(log.fileno())
        need(len(rows)==len(jobs),'RESULT_COUNT')
        metrics={arm:aggregate([x for x in rows if x['arm']==arm]) for arm in ARMS}
        by_page={page:{arm:aggregate([x for x in rows if x['page']==page and x['arm']==arm]) for arm in ARMS} for page in pages}
        wins=collections.Counter();ties=0
        for m in by_page.values():
            best=min(x['char_errors'] for x in m.values());w=[a for a,x in m.items() if x['char_errors']==best]
            if len(w)==1:wins[w[0]]+=1
            else:ties+=1
        atomic(JOB/'page_metrics.json',(json.dumps(by_page,sort_keys=True)+'\n').encode())
        decades=sorted({int(p[:4])//10*10 for p in pages})
        by_decade={str(d):{arm:aggregate([x for x in rows if int(x['page'][:4])//10*10==d and x['arm']==arm]) for arm in ARMS} for d in decades}
        return dict(status='DEVELOPMENT_OCR_COMPLETE',pages=len(pages),pilot_pages_excluded=len(PILOT_PAGES),reference_lines_on_pages=sum(counts.values()),selected_lines=len(sampling),inferences=len(rows),workers=workers,preflight_cpu_busy_percent=busy,actual_engine_calls=sum(x['calls'] for x in rows),fallback_calls=sum(x['fallback'] for x in rows),arms={a:{'languages':v[0],'psm':v[1],'oem':1} for a,v in ARMS.items()},metrics=metrics,by_decade=by_decade,page_unique_cer_wins=dict(wins),page_cer_ties=ties,selection_sha256=sha(selection),local_metrics_sha256=sha((JOB/'metrics.jsonl').read_bytes()),page_metrics_sha256=sha((JOB/'page_metrics.json').read_bytes()),elapsed_seconds=round(time.monotonic()-started,3),corpus_inference_executed=True)

class Controls(unittest.TestCase):
    def test_edit(self):self.assertEqual(edit('abc','axc'),1);self.assertEqual(edit('abc',''),3)
    def test_unicode(self):self.assertEqual(norm('  a\u0308 \n ſ '),'ä ſ')
    def test_select(self):
        for n in (1,15,16,260,329,291,1489):self.assertEqual(len(set(select(n,min(N,n)))),min(N,n))
    def test_box(self):self.assertEqual(bbox('0,0 5,0 5,7',10,10),(0,0,6,8))
    def test_outside(self):
        with self.assertRaises(ValueError):bbox('0,0 10,0 5,7',10,10)
    def test_aggregate(self):
        m=aggregate([dict(char_errors=2,chars=4,word_errors=1,words=2,exact=0,empty=0,failures=0,calls=1,fallback=0,elapsed_ms=3)])
        self.assertEqual((m['cer'],m['wer'],m['lines']),(.5,.5,1))

def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-ocr-live-cascade-v1-terminal'
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='ocr-development-receipt-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/'oracle-t07-ocr-live-cascade-v1.json'
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private public-document OCR development metrics',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')

def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    report=dict(schema='albumist-t07-ocr-live-cascade-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),collection_checkpoint_sha256=CHECKPOINT,engine_sha256=ENGINE_SHA,model_sha256=MODELS,scope='Actual rerun of fixed baseline and sequential fallback on identical pinned previously scored public-domain document lines. Selection does not inspect evaluation reference errors. Timing on Oracle only, same-source development; no independent approval, native latency, or natural-photo inference.',holdout_used=False,scientific_admission=False,admitted_images=0,corpus_inference_executed=False)
    stage='preflight'
    with (JOB/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD)<t.DEADLINE,'SCOPE')
            headroom();pin_runtime()
            p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
            need(p.wasSuccessful() and p.testsRun==6,'FIXTURES')
            report['fixture_controls']=p.testsRun
            stage='wait_for_toolchain'
            wait_start=time.monotonic()
            # Cooperate with the known package worker; do not assume all host workers are known.
            # Wait for actual local terminal status, then acquire its lock nonblocking.
            with (ROOT/'offensive-package-build.lock').open('a') as build:
                while True:
                    need(time.monotonic()-wait_start<WAIT,'TOOLCHAIN_WAIT_BOUND')
                    status=TOOLCHAIN/'status.json'
                    if status.is_file() and not status.is_symlink() and 0<status.stat().st_size<=512*1024:
                        prior=json.loads(status.read_bytes())
                        need(prior.get('source_blob')==TOOLCHAIN_BLOB,'TOOLCHAIN_SOURCE')
                        if prior.get('status') in ('TOOLCHAIN_COMPLETE','TOOLCHAIN_PARTIAL_OR_BLOCKED','TOOLCHAIN_BLOCKED'):
                            try:
                                fcntl.flock(build,fcntl.LOCK_EX|fcntl.LOCK_NB);break
                            except BlockingIOError:pass
                    time.sleep(5)
                report['known_toolchain_terminal']=prior['status'];headroom();stage='ocr'
                p=subprocess.run([str(PY),str(JOB/'worker.py'),'--infer'],env=env(),capture_output=True,timeout=WORK+60)
            need(p.returncode==0 and len(p.stdout)<65536,'INFERENCE_PROCESS')
            result=json.loads(p.stdout)
            need(result.get('pages')==97 and 0<result.get('selected_lines',0)<=97*N and result.get('inferences')==result['selected_lines']*len(ARMS) and result.get('status')=='DEVELOPMENT_OCR_COMPLETE','RESULT_SCOPE')
            report.update(result)
            report['cached_cascade_expected_char_errors']=5600
            report['cached_fixed_expected_char_errors']=7451
            report['cached_cascade_expected_calls']=1667
            report['cached_parity']=(result['metrics']['cascade_frk7_then13']['char_errors']==5600 and result['metrics']['fixed_frk13']['char_errors']==7451 and result['metrics']['cascade_frk7_then13']['calls']==1667)
        except Exception as e:
            report.update(status='DEVELOPMENT_OCR_BLOCKED',stage=stage,error_type=type(e).__name__)
            if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
            # If metrics exist, inference may have executed even if the full result failed.
            report['partial_inference_possible']=(JOB/'metrics.jsonl').is_file()
        report.update(utc=stamp(),free_bytes=shutil.disk_usage(ROOT).free)
        atomic(JOB/'status.json',(json.dumps(report,sort_keys=True)+'\n').encode())
        publish(report)
        return 0 if report['status']=='DEVELOPMENT_OCR_COMPLETE' else 75

def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<t.DEADLINE,'SCOPE')
    headroom();pin_runtime();need(PY.is_file(),'EXISTING_RUNTIME')
    JOB.mkdir(mode=0o700);own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2);need(proc.poll() is None,'WORKER_EXITED')
    print('DEVELOPMENT_OCR_WORKER_LAUNCHED_NOT_COMPLETED')
    return 0

if __name__=='__main__':
    args=sys.argv[1:]
    if args==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif args==['--worker']:sys.exit(worker())
    elif args==['--infer']:print(json.dumps(run_development(),sort_keys=True,allow_nan=False))
    else:need(not args,'ARGUMENTS');sys.exit(launch())
