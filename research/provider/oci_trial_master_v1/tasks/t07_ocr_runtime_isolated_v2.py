"""Isolated OCR runtime from conda-forge, using the existing approved package manager.
No system installation, root, corpus inference, new resource, or admission."""
import datetime as dt
import fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
import unittest
from pathlib import Path

TASK='t07-ocr-runtime-isolated-v2'
ROOT=Path.home()/'.albumist-oci'
JOB=ROOT/TASK
PRIOR=ROOT/'t07-ocr-runtime-isolated-v1'
PLAN_PIN='42cea39a2148bcc9b54f95e916971ddceddd7197d930de749f2b09b87962e2da'
MAMBA=ROOT/'micromamba-2.3.3-0'
MAMBA_SHA='0289350c2c89f7410554041e25b444cce30df326b227e70ead3e4a1e0b316286'
PREFIX=PRIOR/'env'
CHANNEL='https://conda.anaconda.org/conda-forge'
SPEC='tesseract=5.5.5=hd98b3ef_0'
HARD=150
RESERVE=15*1024**3
HEX64=re.compile('[0-9a-f]{64}')
HEX32=re.compile('[0-9a-f]{32}')
URL=re.compile(r'https://conda\.anaconda\.org/conda-forge/(linux-aarch64|noarch)/[A-Za-z0-9_.+-]+\.(conda|tar\.bz2)')


def need(ok,why):
    if not ok: raise ValueError(why)


def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(path,limit):
    need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,'FILE_SCOPE')
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()


def headroom():
    need(shutil.disk_usage(ROOT).free>=RESERVE+1024**3,'DISK_RESERVE')
    with open('/proc/meminfo') as f:
        a=next(int(x.split()[1]) for x in f if x.startswith('MemAvailable:'))
    need(a>=12*1024**2,'RAM_RESERVE')


def plan(d):
    need(type(d) is dict and d.get('success') is True,'SOLVER_STATUS')
    items=d['actions']['LINK']
    need(type(items) is list and 1<=len(items)<=180,'PACKAGE_COUNT')
    rows=[];names=set()
    for x in items:
        name=x['name'];url=x['url'];size=x['size'];md5=x['md5'];digest=x['sha256']
        need(type(name) is str and re.fullmatch('[a-zA-Z0-9_.-]+',name) and name not in names,'PACKAGE_NAME')
        need(type(url) is str and URL.fullmatch(url),'CHANNEL_SCOPE')
        need(type(size) is int and 0<size<=512*1024**2,'PACKAGE_SIZE')
        need(type(md5) is str and HEX32.fullmatch(md5) and type(digest) is str and HEX64.fullmatch(digest),'PACKAGE_HASH')
        names.add(name);rows.append(dict(name=name,url=url,size=size,md5=md5,sha256=digest,version=x['version'],build=x['build_string'] if 'build_string' in x else x['build']))
    need(sum(x['size'] for x in rows)<=1024**3,'TOTAL_DOWNLOAD_BOUND')
    need(sum(x['name']=='tesseract' and x['version']=='5.5.5' and x['build']=='hd98b3ef_0' for x in rows)==1,'ENGINE_PIN')
    return rows


def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e.update(MAMBA_ROOT_PREFIX=str(PRIOR/'mamba-root'),CONDA_PKGS_DIRS=str(PRIOR/'mamba-root'/'pkgs'),MAMBA_NO_BANNER='1',PYTHONNOUSERSITE='1',OMP_THREAD_LIMIT='1')
    return e


def run(args,seconds,limit=2*1024**2):
    p=subprocess.run(args,cwd=str(JOB),env=env(),capture_output=True,timeout=seconds)
    need(len(p.stdout)<=limit,'OUTPUT_BOUND')
    need(p.returncode==0,'SUBPROCESS_FAILED')
    return p.stdout


def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-ocr-runtime-isolated-v2-terminal'
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='ocr-runtime-receipt-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/'oracle-t07-ocr-runtime-isolated-v2.json'
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private isolated OCR runtime evidence',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0,'NO_ROOT')
    report=dict(schema='albumist-t07-ocr-runtime-isolated-v2',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),corpus_inference_executed=False,scientific_admission=False,admitted_images=0,holdout_used=False)
    stage='preflight'
    with (JOB/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD)<t.DEADLINE,'DEADLINE')
            headroom();need(sha(MAMBA,32*1024**2)==MAMBA_SHA,'MAMBA_PIN')
            result=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
            need(result.wasSuccessful() and result.testsRun==5,'FIXTURES')
            report['fixture_controls']=result.testsRun
            stage='prior_plan'
            planfile=PRIOR/'resolved-plan.json'
            need(sha(planfile,2*1024**2)==PLAN_PIN,'PLAN_PIN')
            raw=planfile.read_bytes();rows=json.loads(raw)
            need(type(rows) is list and len(rows)==37,'PLAN_COUNT')
            normalized=plan({'success':True,'actions':{'LINK':rows}})
            need(rows==normalized and sum(x['size'] for x in rows)==221287584,'PLAN_SCOPE')
            report.update(packages=len(rows),package_bytes=sum(x['size'] for x in rows),plan_sha256=PLAN_PIN)
            stage='installed_metadata'
            meta=list((PREFIX/'conda-meta').glob('*.json'))
            need(len(meta)==len(rows),'INSTALLED_COUNT')
            need(all(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024**2 for p in meta),'METADATA_SCOPE')
            installed={x['name']:x for x in [json.loads(p.read_bytes()) for p in meta]}
            need(len(installed)==len(rows),'INSTALLED_UNIQUE')
            missing_sha=0;missing_md5=0;archives=0
            for row in rows:
                x=installed[row['name']]
                need(x.get('version')==row['version'] and x.get('build')==row['build'],'INSTALLED_VERSION_BUILD')
                if x.get('md5') is None: missing_md5+=1
                else:need(x['md5']==row['md5'],'INSTALLED_MD5_MISMATCH')
                if x.get('sha256') is None:missing_sha+=1
                else:need(x['sha256']==row['sha256'],'INSTALLED_SHA_MISMATCH')
                # Require independent actual archive-byte readback for every package.
                f=PRIOR/'mamba-root'/'pkgs'/row['url'].rsplit('/',1)[1]
                need(f.is_file() and not f.is_symlink() and f.stat().st_size==row['size'],'CACHED_ARCHIVE_SCOPE')
                need(sha(f,512*1024**2)==row['sha256'],'CACHED_ARCHIVE_HASH')
                archives+=1
            report.update(installed_version_build_matches_plan=True,package_archives_sha256_verified=archives,missing_sha_metadata=missing_sha,missing_md5_metadata=missing_md5)
            stage='runtime'
            engine=PREFIX/'bin'/'tesseract'
            need(engine.is_file() and engine.resolve().is_relative_to(PREFIX.resolve()),'ENGINE_SCOPE')
            v=run([str(engine),'--version'],10,8192)
            need(v.splitlines()[0].startswith(b'tesseract 5.5.5'),'ENGINE_VERSION')
            tess=PREFIX/'share'/'tessdata'
            langs=run([str(engine),'--tessdata-dir',str(tess),'--list-langs'],15,8192).decode('utf-8').splitlines()
            hashes={}
            for name in ('eng','deu','deu_latf','frk','script/Fraktur','script/Latin'):
                f=tess/(name+'.traineddata')
                if name in langs and f.is_file() and f.resolve().is_relative_to(PREFIX.resolve()):hashes[name]=sha(f.resolve(),128*1024**2)
            need('eng' in hashes and 'deu' in hashes and any(x in hashes for x in ('deu_latf','frk','script/Fraktur')),'LANGUAGE_MODELS')
            report.update(version='5.5.5',binary_sha256=sha(engine.resolve(),64*1024**2),model_sha256=hashes)
            stage='generated_smoke'
            py=ROOT/'generated-multisuite-stress-v1'/'venv'/'bin'/'python'
            need(py.is_file(),'EXISTING_IMAGE_RUNTIME')
            run([str(py),str(JOB/'worker.py'),'--fixture-image'],20,4096)
            out=run([str(engine),str(JOB/'fixture.png'),'stdout','--tessdata-dir',str(tess),'-l','eng','--psm','7'],30,8192)
            prediction=' '.join(out.decode('utf-8').split())
            need(prediction=='Albumist 12345','GENERATED_SMOKE_MISMATCH')
            report.update(status='ISOLATED_OCR_RUNTIME_VERIFIED',generated_smoke_exact=True)
        except Exception as e:
            report.update(status='OCR_RUNTIME_BLOCKED',stage=stage,error_type=type(e).__name__)
            if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
        report.update(utc=stamp(),free_bytes=shutil.disk_usage(ROOT).free)
        (JOB/'status.json').write_text(json.dumps(report,sort_keys=True)+'\n')
        publish(report)
        return 0 if report['status']=='ISOLATED_OCR_RUNTIME_VERIFIED' else 75


def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<t.DEADLINE,'SCOPE')
    headroom();need(sha(MAMBA,32*1024**2)==MAMBA_SHA,'MAMBA_PIN')
    JOB.mkdir(mode=0o700);own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2);need(proc.poll() is None,'WORKER_EXITED')
    print('OCR_RUNTIME_WORKER_LAUNCHED_NOT_COMPLETED')
    return 0


class Controls(unittest.TestCase):
    def item(self):
        return dict(name='tesseract',url=CHANNEL+'/linux-aarch64/tesseract-5.5.5-hd98b3ef_0.conda',size=173000000,md5='a'*32,sha256='b'*64,version='5.5.5',build_string='hd98b3ef_0')
    def data(self,x):return dict(success=True,actions={'LINK':[x]})
    def test_valid(self):self.assertEqual(len(plan(self.data(self.item()))),1)
    def test_channel(self):
        x=self.item();x['url']='https://example.com/a.conda'
        with self.assertRaisesRegex(ValueError,'CHANNEL_SCOPE'):plan(self.data(x))
    def test_digest(self):
        x=self.item();x['sha256']='bad'
        with self.assertRaisesRegex(ValueError,'PACKAGE_HASH'):plan(self.data(x))
    def test_size(self):
        x=self.item();x['size']=2**40
        with self.assertRaisesRegex(ValueError,'PACKAGE_SIZE'):plan(self.data(x))
    def test_version(self):
        x=self.item();x['version']='5.5.4'
        with self.assertRaisesRegex(ValueError,'ENGINE_PIN'):plan(self.data(x))


if __name__=='__main__':
    args=sys.argv[1:]
    if args==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif args==['--worker']:sys.exit(worker())
    elif args==['--fixture-image']:
        from PIL import Image,ImageDraw,ImageFont
        im=Image.new('L',(800,160),255)
        ImageDraw.Draw(im).text((40,40),'Albumist 12345',fill=0,font=ImageFont.load_default(size=52))
        im.save(JOB/'fixture.png')
    else:need(not args,'ARGUMENTS');sys.exit(launch())
