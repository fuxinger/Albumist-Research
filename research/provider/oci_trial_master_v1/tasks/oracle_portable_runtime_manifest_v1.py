"""Export exact verified package manifests for portable ARM research reconstruction.
No media, credentials, raw logs, environment variables, package payloads or cloud provisioning."""
import datetime as dt, hashlib, json, os, re, shutil, sys, tempfile, unittest
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-portable-runtime-manifest-v1'
SOURCES={
 'oracle-offensive-toolchain-v2':('ef67111d78fc45ebe05bba5eef157c2bbd000c16',('image','pdf','inference','analytics')),
 'oracle-offensive-toolchain-v3':('de9e0c227545a00b8292d5f89d9abe964afb2ccc',('video','vision')),
 'oracle-offensive-extension-v1':('f759ec5e6efe93257292d76b4221d3843dd3f14f',('classical_ml','data','profiling','torch_cpu'))
}
TOKEN=re.compile(r'[A-Za-z0-9_.+!-]{1,120}')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def read(p,n):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=n,'FILE_SCOPE')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def package(x):
    keys=('name','version','build','url','size','md5','sha256','license')
    need(type(x) is dict and all(k in x for k in keys),'PACKAGE_SCHEMA')
    r={k:x[k] for k in keys}
    need(all(isinstance(r[k],str) and TOKEN.fullmatch(r[k]) for k in ('name','version','build')),'PACKAGE_IDENTITY')
    need(isinstance(r['url'],str) and len(r['url'])<=1024,'URL')
    u=urlsplit(r['url']);p=u.path.split('/')
    need(u.scheme=='https' and u.netloc=='conda.anaconda.org' and not u.query and not u.fragment and len(p)==4 and p[:2]==['','conda-forge'] and p[2] in ('linux-aarch64','noarch'),'CHANNEL_SCOPE')
    name=unquote(p[3],errors='strict')
    stem=r['name']+'-'+r['version']+'-'+r['build']
    need(name in (stem+'.conda',stem+'.tar.bz2'),'FILENAME_IDENTITY')
    r['url']='https://conda.anaconda.org/conda-forge/'+p[2]+'/'+name
    need(type(r['size']) is int and 0<r['size']<=512*1024**2,'PACKAGE_SIZE')
    need(re.fullmatch('[a-f0-9]{32}',r['md5']) and re.fullmatch('[a-f0-9]{64}',r['sha256']),'PACKAGE_HASH')
    need(isinstance(r['license'],str) and 0<len(r['license'])<=240 and all(32<=ord(c)<127 for c in r['license']),'LICENSE_METADATA')
    return r
def collect():
    out=[];unique={}
    for task,(expected,groups) in SOURCES.items():
        base=ROOT/task
        raw=read(base/'status.json',1024*1024);s=json.loads(raw)
        need(s.get('source_blob')==expected and s.get('status') in ('TOOLCHAIN_COMPLETE','TOOLCHAIN_PARTIAL_OR_BLOCKED'),'SOURCE_PIN')
        for group in groups:
            e=s['groups'][group];need(e['status']=='INSTALLED_AND_SMOKE_TESTED','SMOKE_REQUIRED')
            b=read(base/(group+'-pinned-plan.json'),4*1024**2)
            need(sha(b)==e['plan_sha256'],'PLAN_PIN')
            rows=json.loads(b);need(type(rows) is list and 0<len(rows)<=320 and len(rows)==e['archive_sha256_verified']==e['installed_metadata_matches'],'PACKAGE_COUNT')
            packages=[package(x) for x in rows]
            need(len({x['name'] for x in packages})==len(packages),'DUPLICATE_PACKAGE')
            prefix=base/(group+'-env')
            fs=list((prefix/'conda-meta').glob('*.json'));need(len(fs)==len(packages),'INSTALLED_COUNT')
            meta={x['name']:x for x in [json.loads(read(p,8*1024**2)) for p in fs]}
            need(len(meta)==len(packages),'INSTALLED_UNIQUE')
            for x in packages:
                m=meta[x['name']]
                need(m['version']==x['version'] and m['build']==x['build'],'INSTALLED_PIN')
                for k in ('md5','sha256'):need(m.get(k) in (None,x[k]),'INSTALLED_HASH')
                h=x['sha256']
                if h in unique:need(unique[h]==x,'ARCHIVE_IDENTITY_CONFLICT')
                else:unique[h]=x
            out.append(dict(task=task,source_blob=expected,group=group,local_status_sha256=sha(raw),resolved_plan_sha256=sha(b),packages=packages))
    return dict(schema='albumist-portable-arm-runtime-manifest-v1',utc=stamp(),architecture='linux-aarch64',channel='conda-forge',scope='Ten previously verified isolated toolchains; package URLs, checksums and license metadata only. Reconstruct only after revalidating provenance, current licensing, compatibility and archive bytes. No external restore or full corpus backup.',environment_count=len(out),package_assignments=sum(len(x['packages']) for x in out),unique_archive_hashes=len(unique),unique_archive_bytes=sum(x['size'] for x in unique.values()),environments=out,offsite_package_payload_backup=False,external_runtime_restore_verified=False,scientific_admission=False)
class Controls(unittest.TestCase):
    def item(self):return dict(name='example',version='1!2.0',build='h1_0',url='https://conda.anaconda.org/conda-forge/linux-aarch64/example-1%212.0-h1_0.conda',size=10,md5='a'*32,sha256='b'*64,license='MIT')
    def test_epoch(self):self.assertIn('1!2.0',package(self.item())['url'])
    def test_host(self):
        x=self.item();x['url']=x['url'].replace('conda.anaconda.org','example.com')
        with self.assertRaises(ValueError):package(x)
    def test_traversal(self):
        x=self.item();x['url']=x['url'].replace('example-','%2e%2e%2fexample-')
        with self.assertRaises(ValueError):package(x)
    def test_query(self):
        x=self.item();x['url']+='?token=x'
        with self.assertRaises(ValueError):package(x)
    def test_hash(self):
        x=self.item();x['sha256']='bad'
        with self.assertRaises(ValueError):package(x)
def publish(report,manifest):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    # Synchronous runner already owns telemetry.lock.
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='portable-runtime-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        files=[]
        for name,value in [('oracle-'+TASK+'.json',report),('portable-arm-runtime-manifest.json',manifest)]:
            if value is None:continue
            p=repo/name
            with p.open('x') as out:json.dump(value,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            files.append(str(p))
        porcelain.add(str(repo),paths=files)
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private portable research runtime package index',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    job=ROOT/TASK;job.mkdir(mode=0o700)
    report=dict(schema='albumist-oracle-portable-runtime-manifest-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Package metadata portability export only, no archive payload, corpus, new machine or restore execution.',manual_media_review=False,private_media_accessed=False,scientific_admission=False)
    manifest=None
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==5,'CONTROLS');report['fixture_controls']=p.testsRun
        m=collect();need(m['environment_count']==10,'ENVIRONMENT_COUNT')
        raw=(json.dumps(m,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
        need(len(raw)<=4*1024**2,'MANIFEST_SIZE')
        with (job/'portable-arm-runtime-manifest.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        manifest=m
        report.update(status='PORTABLE_MANIFEST_COMPLETE',manifest_sha256=sha(raw),environment_count=m['environment_count'],package_assignments=m['package_assignments'],unique_archive_hashes=m['unique_archive_hashes'],unique_archive_bytes=m['unique_archive_bytes'],external_runtime_restore_verified=False)
    except Exception as e:
        report.update(status='PORTABLE_MANIFEST_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report['utc']=stamp()
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
    publish(report,manifest);return 0 if report['status']=='PORTABLE_MANIFEST_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
