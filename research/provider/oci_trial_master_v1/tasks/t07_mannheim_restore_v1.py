"""Local public-domain Mannheim backup and full restore-byte verification.
No off-host transfer, deletion of originals, model inference, or scientific admission."""
import datetime as dt
import hashlib, json, os, re, shutil, sys, tarfile, tempfile, time, unittest
from pathlib import Path
from io import BytesIO

TASK='t07-mannheim-restore-v1'
ROOT=Path.home()/'.albumist-oci'
SOURCE=ROOT/'t07-mannheim-collection-v1'
JOB=ROOT/TASK
PIN='1d1eac7020adbdc60e6e17962674004d6817f1ec4b75fabc922164d1adb69a7c'
OLD='1820_84_0220.jpg'
NAME=re.compile(r'[0-9]{4}_[0-9]+_[0-9]+\.jpg')
HEX=re.compile(r'[0-9a-f]{64}')
RESERVE=15*1024**3
TOTAL=889401685+82325939
LIMIT=TOTAL+2*1024**2

def need(ok,why):
    if not ok: raise ValueError(why)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
def digest(f):
    h=hashlib.sha256();n=0
    for b in iter(lambda:f.read(1024*1024),b''):
        h.update(b);n+=len(b)
    return n,h.hexdigest()
def checked(p,n,limit):
    need(p.is_file() and not p.is_symlink() and type(n) is int and 0<n<=limit and p.stat().st_size==n,'FILE_SCOPE')
    return p
def restore(archive,expected,dest):
    """No extractall, no links or directories from the archive."""
    seen=set()
    with tarfile.open(archive,'r:') as tar:
        for m in tar:
            need(m.name in expected and m.name not in seen and m.isfile(),'ARCHIVE_MEMBER_SCOPE')
            n,h=expected[m.name]
            need(m.size==n,'MEMBER_SIZE')
            out=dest/m.name
            out.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(m) as f,out.open('xb') as w:
                shutil.copyfileobj(f,w,1024*1024)
            with checked(out,n,LIMIT).open('rb') as f:
                need(digest(f)==(n,h),'RESTORE_HASH')
            seen.add(m.name)
    need(seen==set(expected),'MEMBER_SET')
    return len(seen)

class Controls(unittest.TestCase):
    def make(self,p,members):
        with tarfile.open(p,'w:') as t:
            for name,data,kind in members:
                m=tarfile.TarInfo(name);m.size=len(data);m.type=kind
                t.addfile(m,BytesIO(data))
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[('images/a.jpg',b'abc',tarfile.REGTYPE)])
            self.assertEqual(restore(p/'a.tar',{'images/a.jpg':(3,sha(b'abc'))},p/'out'),1)
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[('../bad',b'x',tarfile.REGTYPE)])
            with self.assertRaisesRegex(ValueError,'ARCHIVE_MEMBER_SCOPE'):restore(p/'a.tar',{},p/'out')
    def test_link(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[('images/a.jpg',b'',tarfile.SYMTYPE)])
            with self.assertRaisesRegex(ValueError,'ARCHIVE_MEMBER_SCOPE'):restore(p/'a.tar',{'images/a.jpg':(0,sha(b''))},p/'out')
    def test_wrong_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[('a',b'abc',tarfile.REGTYPE)])
            with self.assertRaisesRegex(ValueError,'RESTORE_HASH'):restore(p/'a.tar',{'a':(3,sha(b'xyz'))},p/'out')
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[('a',b'x',tarfile.REGTYPE),('a',b'x',tarfile.REGTYPE)])
            with self.assertRaisesRegex(ValueError,'ARCHIVE_MEMBER_SCOPE'):restore(p/'a.tar',{'a':(1,sha(b'x'))},p/'out')
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.make(p/'a.tar',[])
            with self.assertRaisesRegex(ValueError,'MEMBER_SET'):restore(p/'a.tar',{'a':(1,sha(b'x'))},p/'out')

def publish(report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-mannheim-restore-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='mannheim-restore-receipt-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t07-mannheim-restore-v1.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private local Mannheim backup and restore evidence',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')

def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    os.umask(0o077)
    report=dict(schema='albumist-t07-mannheim-restore-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),collection_checkpoint_sha256=PIN,offsite_backup=False,disaster_recovery_verified=False,scientific_admission=False,admitted_images=0,holdout_used=False)
    stage='fixtures'
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==6,'FIXTURES')
        report['fixture_controls']=p.testsRun
        stage='preflight'
        need(shutil.disk_usage(ROOT).free>=RESERVE+2*LIMIT,'DISK_RESERVE')
        need(not JOB.exists(),'JOB_EXISTS')
        c=SOURCE/'state.json'
        raw=checked(c,c.stat().st_size,1024**2).read_bytes()
        need(sha(raw)==PIN,'CHECKPOINT_PIN')
        rows=json.loads(raw)
        need(type(rows) is dict and len(rows)==101 and OLD in rows,'CHECKPOINT_SCOPE')
        items={'state.json':(c,len(raw),PIN)}
        for name,row in sorted(rows.items()):
            need(NAME.fullmatch(name) and HEX.fullmatch(row['sha256']) and HEX.fullmatch(row['reference_sha256']),'ROW_SCHEMA')
            im=ROOT/'t07-mannheim-scan-v2'/name if name==OLD else SOURCE/'images'/name
            xml=name.replace('.jpg','.xml')
            items['images/'+name]=(checked(im,row['bytes'],64*1024**2),row['bytes'],row['sha256'])
            items['references/'+xml]=(checked(SOURCE/'references'/xml,row['reference_bytes'],5*1024**2),row['reference_bytes'],row['reference_sha256'])
        need(len(items)==203 and sum(n for k,(_,n,_) in items.items() if k!='state.json')==TOTAL,'COLLECTION_SCOPE')
        JOB.mkdir(mode=0o700)
        stage='backup'
        archive=JOB/'mannheim-public-domain.tar'
        with archive.open('xb') as out:
            with tarfile.open(fileobj=out,mode='w:') as tar:
                for name,(p,n,h) in sorted(items.items()):
                    with p.open('rb') as f:
                        need(digest(f)==(n,h),'SOURCE_HASH')
                        f.seek(0)
                        m=tarfile.TarInfo(name);m.size=n;m.mode=0o400;m.mtime=0
                        tar.addfile(m,f)
            out.flush();os.fsync(out.fileno())
        archive.chmod(0o400)
        need(archive.stat().st_size<=LIMIT,'ARCHIVE_SIZE')
        with archive.open('rb') as f: n,h=digest(f)
        stage='restore'
        with tempfile.TemporaryDirectory(prefix='restore-test-',dir=str(JOB)) as tmp:
            count=restore(archive,{k:(n,h) for k,(_,n,h) in items.items()},Path(tmp))
            need(count==203,'RESTORE_COUNT')
        report.update(status='LOCAL_BACKUP_RESTORE_VERIFIED',archived_files=len(items),restored_files=count,archive_bytes=n,archive_sha256=h,restored_payload_bytes=sum(n for _,n,_ in items.values()),retained_backup=True,originals_unchanged=True,restore_temporary_copy_removed=True)
    except Exception as e:
        report.update(status='BACKUP_RESTORE_BLOCKED',stage=stage,error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch(r'[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),free_bytes=shutil.disk_usage(ROOT).free)
    publish(report)
    return 0 if report['status']=='LOCAL_BACKUP_RESTORE_VERIFIED' else 75

if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
