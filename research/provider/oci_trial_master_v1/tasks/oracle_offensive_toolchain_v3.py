"""Owner-authorized bounded isolated ARM media/CPU research toolchain.
No cloud provisioning, sudo, system upgrade, model download, private data or corpus inference."""
import datetime as dt, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unittest, urllib.request, tarfile, zipfile
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-offensive-toolchain-v3'
JOB=ROOT/TASK
MAMBA=ROOT/'micromamba-2.3.3-0'
MAMBA_SHA='0289350c2c89f7410554041e25b444cce30df326b227e70ead3e4a1e0b316286'
ZSTD=ROOT/'research-conda'/'bin'/'zstd'
CHANNEL='https://conda.anaconda.org/conda-forge'
URL=re.compile(r'https://conda\.anaconda\.org/conda-forge/(linux-aarch64|noarch)/[A-Za-z0-9_.+-]+\.(conda|tar\.bz2)')
TOKEN=re.compile(r'[A-Za-z0-9_.+-]{1,120}')
VERSION=re.compile(r'[A-Za-z0-9_.+!-]{1,120}')
GROUPS={'video':['ffmpeg'],'vision':['python=3.11','numpy','py-opencv']}
PRIOR=ROOT/'oracle-offensive-toolchain-v2'
PRIOR_BLOB='ef67111d78fc45ebe05bba5eef157c2bbd000c16'
VALIDATION=ROOT/'oracle-offensive-runtime-validation-v1'
VALIDATION_BLOB='2959dc6eca8cf93e0d09168ce1adee126080aa7a'
HARD=3600
RESERVE=15*1024**3
MAX_DOWNLOAD=2*1024**3
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p,maxsize):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=maxsize,'FILE_SCOPE')
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()
def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
def headroom(extra=0):
    need(shutil.disk_usage(ROOT).free>=RESERVE+extra,'DISK_RESERVE')
    with open('/proc/meminfo') as f:a=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
    need(a>=12*1024**2,'RAM_RESERVE')
def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e.update(MAMBA_ROOT_PREFIX=str(JOB/'mamba-root'),CONDA_PKGS_DIRS=str(JOB/'mamba-root'/'pkgs'),MAMBA_NO_BANNER='1',PYTHONNOUSERSITE='1',OMP_NUM_THREADS='1',OMP_THREAD_LIMIT='1',OPENBLAS_NUM_THREADS='1')
    return e
def run(args,secs,limit=8*1024**2):
    p=subprocess.run(args,cwd=str(JOB),env=env(),capture_output=True,timeout=secs)
    need(len(p.stdout)<=limit,'OUTPUT_BOUND');need(p.returncode==0,'SUBPROCESS_FAILED');return p.stdout
def canonical_url(u):
    # Accept only the same allowlisted HTTPS origin and two subdirs. Decode safe
    # filename characters once (e.g. conda version epochs 1!2.0). No new channel.
    need(isinstance(u,str) and len(u)<=1024 and all(33<=ord(x)<127 for x in u),'URL_FORMAT')
    z=urlsplit(u)
    need(z.scheme=='https' and z.netloc=='conda.anaconda.org' and not z.query and not z.fragment,'CHANNEL_ORIGIN')
    parts=z.path.split('/')
    need(len(parts)==4 and parts[:2]==['','conda-forge'] and parts[2] in ('linux-aarch64','noarch'),'CHANNEL_PATH')
    filename=unquote(parts[3],errors='strict')
    need(re.fullmatch(r'[A-Za-z0-9_.+!-]+\.(conda|tar\.bz2)',filename) is not None and not filename.startswith('.'),'CHANNEL_FILENAME')
    return CHANNEL+'/'+parts[2]+'/'+filename
class StrictRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        need(canonical_url(newurl)==canonical_url(req.full_url),'REDIRECT_SCOPE')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def plan(d,specs):
    need(type(d) is dict and d.get('success') is True,'SOLVER_STATUS')
    items=d['actions']['LINK'];need(type(items) is list and 1<=len(items)<=320,'PACKAGE_COUNT')
    rows=[];names=set()
    for x in items:
        n=x['name'];u=x['url'];s=x['size'];md=x['md5'];h=x['sha256'];v=x['version'];b=x.get('build_string') or x.get('build')
        need(isinstance(n,str) and TOKEN.fullmatch(n),'PACKAGE_NAME')
        need(n not in names,'DUPLICATE_PACKAGE')
        need(isinstance(v,str) and VERSION.fullmatch(v),'PACKAGE_VERSION')
        need(isinstance(b,str) and TOKEN.fullmatch(b),'PACKAGE_BUILD')
        u=canonical_url(u)
        filename=u.rsplit('/',1)[1]
        need(filename in (n+'-'+v+'-'+b+'.conda',n+'-'+v+'-'+b+'.tar.bz2'),'ARCHIVE_FILENAME_IDENTITY')
        need(type(s) is int and 0<s<=512*1024**2,'PACKAGE_SIZE')
        need(re.fullmatch('[a-f0-9]{32}',md) and re.fullmatch('[a-f0-9]{64}',h),'PACKAGE_HASH')
        need(not re.search(r'(^|[-_])(cuda|cudnn|tensorrt|rocm|nccl|cublas|cufft|curand|cusparse|cusolver|nvcc)([-_]|$)',n,re.I) and not re.search(r'cuda|rocm',b,re.I),'CPU_ONLY')
        names.add(n);rows.append(dict(name=n,url=u,size=s,md5=md,sha256=h,version=v,build=b))
    need(all(s.split('=')[0] in names for s in specs),'REQUIRED_PACKAGE')
    need(sum(x['size'] for x in rows)<=MAX_DOWNLOAD,'DOWNLOAD_BOUND')
    return rows
def archive_info(p):
    # Read only package metadata, never extract arbitrary archive paths or execute scripts.
    if p.name.endswith('.conda'):
        with zipfile.ZipFile(p) as z:
            infos=[i for i in z.infolist() if re.fullmatch(r'info-[A-Za-z0-9_.+!-]+\.tar\.zst',i.filename)]
            need(len(infos)==1 and infos[0].file_size<=32*1024**2,'INFO_ZIP')
            with tempfile.TemporaryDirectory(dir=str(JOB)) as td:
                src=Path(td)/'info.zst';src.write_bytes(z.read(infos[0]))
                tar=Path(td)/'info.tar'
                # Bound decompression using a subprocess output file and file size limit.
                import resource
                def limit():
                    resource.setrlimit(resource.RLIMIT_FSIZE,(96*1024**2,96*1024**2))
                with tar.open('xb') as out:
                    r=subprocess.run([str(ZSTD),'-q','-d','-c',str(src)],stdout=out,stderr=subprocess.DEVNULL,timeout=20,preexec_fn=limit)
                need(r.returncode==0,'INFO_DECOMPRESS')
                with tarfile.open(tar,'r:') as t:return read_index(t)
    with tarfile.open(p,'r:bz2') as t:return read_index(t)
def read_index(t):
    m=t.getmember('info/index.json');need(m.isfile() and 0<m.size<=128*1024,'INDEX_SCOPE')
    return json.loads(t.extractfile(m).read(128*1024+1))
def license_meta(info,row):
    need(info.get('name')==row['name'] and info.get('version')==row['version'] and info.get('build')==row['build'],'INDEX_IDENTITY')
    lic=info.get('license')
    need(isinstance(lic,str) and 0<len(lic)<=240 and all(32<=ord(c)<127 for c in lic),'LICENSE_METADATA')
    need(not re.search(r'proprietary|non[- ]commercial|all rights reserved|commercial use only|unknown',lic,re.I),'LICENSE_REVIEW_REQUIRED')
    return lic
def acquire(rows,used):
    cache=JOB/'mamba-root'/'pkgs';cache.mkdir(parents=True,exist_ok=True)
    records=[]
    for row in rows:
        p=cache/row['url'].rsplit('/',1)[1]
        if not p.exists():
            prior=PRIOR/'mamba-root'/'pkgs'/p.name
            if prior.is_file() and not prior.is_symlink() and prior.stat().st_size==row['size'] and sha(prior,row['size'])==row['sha256']:
                headroom(3*1024**3+row['size']);shutil.copyfile(prior,p)
        if not p.exists():
            need(used[0]+row['size']<=MAX_DOWNLOAD,'TOTAL_DOWNLOAD')
            headroom(3*1024**3+row['size'])
            tmp=p.with_name(p.name+'.partial')
            with urllib.request.build_opener(StrictRedirect()).open(row['url'],timeout=25) as f,tmp.open('xb') as out:
                need(canonical_url(f.geturl())==row['url'],'REDIRECT_SCOPE')
                n=0
                for chunk in iter(lambda:f.read(1024**2),b''):
                    n+=len(chunk);need(n<=row['size'],'DOWNLOAD_SIZE');out.write(chunk)
            need(n==row['size'] and sha(tmp,row['size'])==row['sha256'],'ARCHIVE_SHA')
            os.replace(tmp,p);used[0]+=n
        need(p.stat().st_size==row['size'] and sha(p,row['size'])==row['sha256'],'CACHED_ARCHIVE_SHA')
        info=archive_info(p)
        records.append(dict(row,license=license_meta(info,row)))
    return records
def verify_install(prefix,rows):
    fs=list((prefix/'conda-meta').glob('*.json'));need(len(fs)==len(rows),'INSTALLED_COUNT')
    need(all(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024**2 for p in fs),'METADATA_SCOPE')
    d={x['name']:x for x in [json.loads(p.read_bytes()) for p in fs]}
    for r in rows:
        x=d[r['name']]
        need(x.get('version')==r['version'] and x.get('build')==r['build'],'INSTALLED_PIN')
        for k in ('md5','sha256'):
            need(x.get(k) in (None,r[k]),'INSTALLED_HASH')
    return len(d)
def smoke(group,prefix):
    if group=='video':
        ff=prefix/'bin'/'ffmpeg';fp=prefix/'bin'/'ffprobe'
        need(ff.is_file() and fp.is_file(),'VIDEO_CLI')
        run([str(ff),'-v','error','-f','lavfi','-i','color=c=black:s=64x64:r=5','-t','1','-c:v','ffv1',str(JOB/'fixture.mkv')],20)
        j=json.loads(run([str(fp),'-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',str(JOB/'fixture.mkv')],10))
        need(j['streams']==[{'width':64,'height':64}],'VIDEO_FIXTURE')
        return dict(video_generated_fixture=True)
    if group=='image':
        # Load the actual linked libraries by exact in-prefix path.
        import ctypes
        checks={}
        for name in ('vips','heif','raw'):
            files=sorted((prefix/'lib').glob('lib'+name+'.so*'))
            files=[p for p in files if p.is_file() and prefix.resolve() in p.resolve().parents]
            need(bool(files),'LIBRARY_ABSENT')
            # Isolated helper: do not load a potentially conflicting native runtime in the controller.
            run([sys.executable,'-I','-c','import ctypes,sys; ctypes.CDLL(sys.argv[1])',str(files[0])],15)
            checks[name]=True
        return dict(library_load_checks=checks,codec_functional_checks_pending=True)
    if group=='pdf':
        p=prefix/'bin'/'pdfinfo';need(p.is_file(),'PDF_CLI')
        run([str(p),'-v'],10)
        return dict(pdf_cli_version_probe=True,pdf_render_check_pending=True)
    py=prefix/'bin'/'python'
    scripts={
      'vision':"import json,numpy as n,cv2; x=n.zeros((8,8),n.uint8); assert cv2.resize(x,(4,4)).shape==(4,4); print(json.dumps({'numpy':n.__version__,'opencv':cv2.__version__}))",
      'inference':"import json,onnxruntime as o; assert 'CPUExecutionProvider' in o.get_available_providers(); print(json.dumps({'onnxruntime':o.__version__,'cpu_provider':True}))",
      'analytics':"import json,duckdb,pyarrow as a; assert duckdb.connect(':memory:').execute('select sum(i) from range(5) t(i)').fetchone()==(10,); assert a.array([1,2,3]).to_pylist()==[1,2,3]; print(json.dumps({'duckdb':duckdb.__version__,'pyarrow':a.__version__}))"}
    return dict(import_and_generated_controls=json.loads(run([str(py),'-I','-c',scripts[group]],40)),onnx_model_inference_verified=False) if group=='inference' else dict(import_and_generated_controls=json.loads(run([str(py),'-I','-c',scripts[group]],40)))
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='toolchain-report-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/('oracle-'+TASK+'.json')
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private bounded ARM toolchain report',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
class Controls(unittest.TestCase):
    def item(self):
        return dict(name='ffmpeg',url=CHANNEL+'/linux-aarch64/ffmpeg-7.1-h1_0.conda',size=100,md5='a'*32,sha256='b'*64,version='7.1',build='h1_0')
    def data(self,x):return dict(success=True,actions={'LINK':[x]})
    def test_valid(self):self.assertEqual(len(plan(self.data(self.item()),['ffmpeg'])),1)
    def test_channel(self):
        x=self.item();x['url']='https://example.com/a.conda'
        with self.assertRaises(ValueError):plan(self.data(x),['ffmpeg'])
    def test_cpu(self):
        x=self.item();x['build']='cuda_0'
        with self.assertRaises(ValueError):plan(self.data(x),['ffmpeg'])
    def test_license(self):
        x=self.item();self.assertEqual(license_meta(dict(name='ffmpeg',version='7.1',build='h1_0',license='GPL-2.0-or-later'),x),'GPL-2.0-or-later')
        with self.assertRaises(ValueError):license_meta(dict(name='ffmpeg',version='7.1',build='h1_0',license='proprietary'),x)
    def test_epoch(self):
        x=self.item();x['version']='1!7.1';x['url']=CHANNEL+'/linux-aarch64/ffmpeg-1%217.1-h1_0.conda';self.assertEqual(plan(self.data(x),['ffmpeg'])[0]['url'],CHANNEL+'/linux-aarch64/ffmpeg-1!7.1-h1_0.conda')
    def test_build_fallback(self):
        x=self.item();x['build_string']=None;self.assertEqual(plan(self.data(x),['ffmpeg'])[0]['build'],'h1_0')
    def test_encoded_traversal(self):
        for suffix in ('%2e%2e%2fx.conda','x%2fy.conda','x%252fy.conda','x.conda?token=a','x.conda#x'):
            with self.assertRaises(ValueError):canonical_url(CHANNEL+'/linux-aarch64/'+suffix)
    def test_other_origin(self):
        with self.assertRaises(ValueError):canonical_url('https://conda.anaconda.org.example/conda-forge/noarch/a.conda')
    def test_identity(self):
        x=self.item();x['url']=CHANNEL+'/linux-aarch64/unrelated-7.1-h1_0.conda'
        with self.assertRaisesRegex(ValueError,'ARCHIVE_FILENAME_IDENTITY'):plan(self.data(x),['ffmpeg'])
    def test_required(self):
        with self.assertRaises(ValueError):plan(self.data(self.item()),['libvips'])
def atomic(path,x):
    tmp=path.with_suffix('.tmp')
    with tmp.open('x') as f:json.dump(x,f,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);start=time.monotonic();used=[0]
    report=dict(schema='albumist-oracle-offensive-toolchain-v3',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),groups={},scientific_admission=False,manual_media_review=False,private_media_accessed=False,new_cloud_resources=False,scope='Separate isolated prefixes, package archive hashes and recorded license metadata; no legal clearance for distribution or models. Generated fixtures only. No changes to existing environments.')
    try:
        need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD)<t.DEADLINE,'SCOPE')
        headroom(8*1024**3);need(sha(MAMBA,32*1024**2)==MAMBA_SHA,'MAMBA_PIN');need(ZSTD.is_file(),'ZSTD_REQUIRED')
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==10,'FIXTURES');report['fixture_controls']=p.testsRun
        # Exclusive project package build lock; independent of telemetry lock.
        with (ROOT/'offensive-package-build.lock').open('a') as lock:
            p=PRIOR/'status.json';need(p.is_file() and not p.is_symlink() and p.stat().st_size<=512*1024,'PRIOR_SCOPE')
            prior=json.loads(p.read_bytes())
            need(prior.get('source_blob')==PRIOR_BLOB and prior.get('status')=='TOOLCHAIN_PARTIAL_OR_BLOCKED','PRIOR_SCOPE')
            need(all(prior['groups'][g]['status']=='INSTALLED_AND_SMOKE_TESTED' for g in ('image','pdf','inference','analytics')),'PRESERVE_SUCCESS')
            need(all(prior['groups'][g].get('reason')=='CHANNEL_SCOPE' for g in GROUPS),'PRIOR_FAILURE')
            waited=time.monotonic()
            while True:
                need(time.monotonic()-waited<1200,'PACKAGE_LOCK_WAIT')
                v=VALIDATION/'status.json'
                if v.is_file() and not v.is_symlink() and 0<v.stat().st_size<=512*1024:
                    j=json.loads(v.read_bytes());need(j.get('source_blob')==VALIDATION_BLOB,'VALIDATION_SOURCE')
                    if j.get('status') in ('RUNTIME_VALIDATION_COMPLETE','RUNTIME_VALIDATION_PARTIAL_OR_BLOCKED','RUNTIME_VALIDATION_BLOCKED'):
                        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
                        except BlockingIOError:pass
                time.sleep(5)
            for name,specs in GROUPS.items():
                if time.monotonic()-start>HARD-600:break
                r=dict(stage='solve',requested=specs)
                report['groups'][name]=r
                try:
                    prefix=JOB/(name+'-env')
                    cmd=[str(MAMBA),'--no-rc','create','-y','--override-channels','-c',CHANNEL,'-p',str(prefix)]
                    p=PRIOR/(name+'-solver.json');need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=8*1024**2,'PRIOR_PLAN_SCOPE')
                    raw=p.read_bytes();solved=json.loads(raw);r['prior_solver_sha256']=hashlib.sha256(raw).hexdigest()
                    # Retain exact solver metadata locally, never publish arbitrary fields.
                    atomic(JOB/(name+'-solver.json'),solved)
                    links=solved.get('actions',{}).get('LINK',[])
                    if isinstance(links,list):
                        r['solver_link_count']=len(links)
                        need(len(links)==prior['groups'][name]['solver_link_count'],'PRIOR_PLAN_COUNT')
                        rejected=[];normalized=0
                        for x in links:
                            try:
                                u=canonical_url(x.get('url'));normalized+=int(u!=x.get('url'))
                            except ValueError as ex:
                                n=x.get('name');rejected.append(dict(package=n if isinstance(n,str) and TOKEN.fullmatch(n) else 'invalid',reason=str(ex) if re.fullmatch('[A-Z_]{1,60}',str(ex)) else 'INVALID_URL'))
                        r.update(urls_normalized=normalized,rejected_sources=rejected)
                        need(not rejected,'UNAPPROVED_SOURCE')
                    rows=plan(solved,specs)
                    r.update(package_count=len(rows),package_bytes=sum(x['size'] for x in rows))
                    r['stage']='download_verify'
                    rows=acquire(rows,used)
                    planfile=JOB/(name+'-pinned-plan.json');atomic(planfile,rows)
                    r.update(plan_sha256=sha(planfile,4*1024**2),archive_sha256_verified=len(rows),license_metadata={x['name']:x['license'] for x in rows},versions={x['name']:x['version']+'='+x['build'] for x in rows if x['name'] in {s.split('=')[0] for s in specs}})
                    # Cache contains exact SHA-verified archives before package execution.
                    spec=JOB/(name+'-explicit.txt');spec.write_text('@EXPLICIT\n'+'\n'.join(x['url']+'#'+x['md5'] for x in rows)+'\n')
                    r['stage']='offline_install';headroom(4*1024**3)
                    run(cmd+['--offline','--file',str(spec)],420)
                    r['installed_metadata_matches']=verify_install(prefix,rows)
                    r['stage']='generated_smoke';r.update(smoke(name,prefix))
                    r['status']='INSTALLED_AND_SMOKE_TESTED'
                except Exception as e:
                    r.update(status='BLOCKED',error_type=type(e).__name__)
                    if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):r['reason']=str(e)
                atomic(JOB/'progress.json',report)
        report['status']='TOOLCHAIN_COMPLETE' if len(report['groups'])==len(GROUPS) and all(x['status']=='INSTALLED_AND_SMOKE_TESTED' for x in report['groups'].values()) else 'TOOLCHAIN_PARTIAL_OR_BLOCKED'
    except Exception as e:
        report.update(status='TOOLCHAIN_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3),downloaded_bytes=used[0],root_free_gib=round(shutil.disk_usage(ROOT).free/2**30,3))
    atomic(JOB/'status.json',report);publish(report)
    return 0 if report['status']=='TOOLCHAIN_COMPLETE' else 75
def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<t.DEADLINE,'SCOPE')
    headroom(8*1024**3);need(sha(MAMBA,32*1024**2)==MAMBA_SHA,'MAMBA_PIN')
    JOB.mkdir(mode=0o700);own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2);need(proc.poll() is None,'WORKER_EXITED')
    print('TOOLCHAIN_WORKER_LAUNCHED_NOT_COMPLETED');return 0
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif a==['--worker']:sys.exit(worker())
    else:need(not a,'ARGUMENTS');sys.exit(launch())
