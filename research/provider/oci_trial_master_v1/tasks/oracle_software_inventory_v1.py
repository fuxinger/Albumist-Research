"""Read-only inventory of known Albumist ARM environments, bounded version probes.
No installations, new resources, private media reads or raw process output."""
import collections, datetime as dt, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-software-inventory-v1'
PREFIXES={'research':ROOT/'research-conda','ocr':ROOT/'t07-ocr-runtime-isolated-v1'/'env','generated':ROOT/'generated-multisuite-stress-v1'/'venv'}
TOOLS={'ffmpeg':['-version'],'ffprobe':['-version'],'vips':['--version'],'pdftoppm':['-v'],'pdfinfo':['-v'],'heif-info':['--version'],'raw-identify':['--help'],'duckdb':['--version'],'zstd':['--version'],'restic':['version'],'iostat':['-V'],'git':['--version'],'tesseract':['--version'],'python':['--version']}
PACKAGES={'ffmpeg','libvips','pyvips','opencv','libopencv','py-opencv','opencv-python','opencv-python-headless','onnxruntime','onnxruntime-cpu','libheif','libraw','rawpy','pillow-heif','poppler','poppler-utils','duckdb','python-duckdb','libduckdb','pyarrow','arrow-cpp','libarrow','sysstat','restic','zstd','zstandard','tesseract','pillow','numpy','scipy','scikit-learn','python','git'}
TOKEN=re.compile(r'[A-Za-z0-9_.+!:-]{1,120}')
VER=re.compile(r'(?<![A-Za-z0-9])v?([0-9]+(?:\.[0-9]+){1,4}(?:[A-Za-z0-9.+_-]{0,40})?)')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
def bounded(p,n):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=n,'FILE_BOUND')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def version(raw):
    # Only emit a bounded version token, never raw command output.
    m=VER.search(raw[:4096].decode('utf-8','replace'));return m.group(1) if m else None
def cpu():
    with open('/proc/stat') as f:r=f.readline().split()
    need(r[0]=='cpu' and len(r)>=9,'CPU_COUNTERS')
    return [int(x) for x in r[1:9]]
def delta(a,b):
    d=[y-x for x,y in zip(a,b)];need(len(d)==8 and min(d)>=0 and sum(d)>0,'CPU_DELTA')
    return dict(cpu_busy_percent=round(100*sum(d[i] for i in (0,1,2,5,6))/sum(d),3),iowait_percent=round(100*d[4]/sum(d),3),steal_percent=round(100*d[7]/sum(d),3))
def mem():
    with open('/proc/meminfo') as f:d={x.split(':')[0]:int(x.split()[1]) for x in f if x.startswith(('MemTotal:','MemAvailable:'))}
    need(0<=d['MemAvailable']<=d['MemTotal'],'MEMORY')
    return dict(ram_total_gib=round(d['MemTotal']/2**20,3),ram_available_gib=round(d['MemAvailable']/2**20,3))
def resources():
    a=cpu();time.sleep(3);r=delta(a,cpu());r.update(mem(),logical_cpus=os.cpu_count(),affinity_cpus=len(os.sched_getaffinity(0)),root_free_gib=round(shutil.disk_usage(ROOT).free/2**30,3))
    return r
def meta_row(x):
    name=x.get('name','').lower().replace('_','-')
    if name not in PACKAGES:return None
    v=x.get('version');b=x.get('build')
    need(isinstance(v,str) and TOKEN.fullmatch(v) and isinstance(b,str) and TOKEN.fullmatch(b),'PACKAGE_META')
    return dict(name=name,version=v,build=b,sha256_metadata=bool(re.fullmatch('[a-f0-9]{64}',x.get('sha256') or '')),conda_forge_url=str(x.get('url','')).startswith('https://conda.anaconda.org/conda-forge/'))
def conda(prefix):
    base=prefix/'conda-meta'
    if not base.is_dir():return []
    files=list(base.glob('*.json'));need(len(files)<=500,'META_COUNT')
    out=[]
    for p in files:
        x=meta_row(json.loads(bounded(p,8*1024**2)))
        if x:out.append(x)
    return sorted(out,key=lambda x:x['name'])
def clean_env():
    e={k:os.environ[k] for k in ('HOME','LANG','LC_ALL') if k in os.environ}
    e.update(PATH='/usr/bin:/bin',PYTHONNOUSERSITE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    return e
def safe_probe(p,args):
    try:
        # Fixed commands and paths only; output remains local except version token.
        r=subprocess.run([str(p)]+args,env=clean_env(),capture_output=True,timeout=3)
        return dict(present=True,exit_code=r.returncode,version=version(r.stdout+r.stderr))
    except subprocess.TimeoutExpired:return dict(present=True,probe='timeout')
    except OSError:return dict(present=True,probe='execution_error')
def binary_inventory():
    dirs={'system':Path('/usr/bin'),**{n:p/'bin' for n,p in PREFIXES.items()}}
    result={}
    for n,args in TOOLS.items():
        found={}
        for label,d in dirs.items():
            p=d/n
            if p.is_file() and os.access(p,os.X_OK):
                found[label]=safe_probe(p,args)
        result[n]=found
    return result
def distributions(prefix):
    p=prefix/'bin'/'python'
    if not p.is_file():return dict(status='no_python')
    # Read installed metadata only, do not import scientific packages.
    script="import importlib.metadata as m,json; print(json.dumps({(d.metadata.get('Name') or '').lower().replace('_','-'):d.version for d in m.distributions()}))"
    try:
        r=subprocess.run([str(p),'-I','-c',script],env=clean_env(),capture_output=True,timeout=5)
        need(r.returncode==0 and len(r.stdout)<=131072,'DISTRIBUTION_PROBE')
        data=json.loads(r.stdout);need(type(data) is dict,'DISTRIBUTION_SCHEMA')
        return dict(status='metadata_only',packages={k:v for k,v in sorted(data.items()) if k in PACKAGES and isinstance(v,str) and TOKEN.fullmatch(v)})
    except (OSError,ValueError,subprocess.TimeoutExpired):return dict(status='probe_failed')
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    # Synchronous runner already holds telemetry.lock. Never acquire again.
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='software-inventory-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/('oracle-'+TASK+'.json')
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private bounded software and resource inventory',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
class Controls(unittest.TestCase):
    def test_version(self):self.assertEqual(version(b'ffmpeg version 7.1.1 Copyright'),'7.1.1')
    def test_no_version(self):self.assertIsNone(version(b'not available'))
    def test_meta(self):self.assertEqual(meta_row(dict(name='libvips',version='8.17.1',build='h1_0'))['name'],'libvips')
    def test_ignore(self):self.assertIsNone(meta_row(dict(name='unknown-package')))
    def test_invalid_meta(self):
        with self.assertRaises(ValueError):meta_row(dict(name='ffmpeg',version='bad value',build='h1_0'))
    def test_delta(self):self.assertEqual(delta([0]*8,[10,0,0,10,0,0,0,0])['cpu_busy_percent'],50)
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    job=ROOT/TASK;job.mkdir(mode=0o700);start=time.monotonic()
    report=dict(schema='albumist-oracle-software-inventory-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Known fixed prefixes only, not whole host inventory. Version and package metadata are not integrity or license clearance. No private media, installation, new resources or raw command outputs.',manual_media_review=False,pixels_read=0,installed_packages=0,scientific_admission=False,worker_inventory_verified=False,cost_balance_verified=False)
    try:
        r=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(r.wasSuccessful() and r.testsRun==6,'CONTROLS');report['fixture_controls']=r.testsRun
        report['resources']=resources()
        report['conda_metadata']={n:conda(p) for n,p in PREFIXES.items()}
        report['python_distributions']={n:distributions(p) for n,p in PREFIXES.items()}
        report['binaries']=binary_inventory()
        report.update(status='SOFTWARE_INVENTORY_COMPLETE',missing_in_checked_prefixes=[n for n,v in report['binaries'].items() if not v])
    except Exception as e:
        report.update(status='SOFTWARE_INVENTORY_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='SOFTWARE_INVENTORY_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
