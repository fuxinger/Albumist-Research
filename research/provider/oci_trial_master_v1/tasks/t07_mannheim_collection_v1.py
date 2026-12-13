"""Acquire the 101 public-domain Mannheim scans and pinned CC0 references.
One existing master, one bounded worker, no model, admission, or resource change."""
import datetime as dt
import fcntl, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
import unittest, urllib.request, urllib.error, xml.etree.ElementTree as ET
from pathlib import Path

TASK='t07-mannheim-collection-v1'
ROOT=Path.home()/'.albumist-oci'
JOB=ROOT/TASK
REF='4481981456350ae9ae93bc3eb3740ce9024a4178'
LIST_BLOB='520f838d01dff2fb5aa3ef1d26c24a9208961037'
BASE='https://raw.githubusercontent.com/UB-Mannheim/reichsanzeiger-gt/'+REF+'/data/'
SCAN='https://digi.bib.uni-mannheim.de/reichsanzeiger.fcgi?FIF=/reichsanzeiger/film/'
OLD_NAME='1820_84_0220.jpg'
OLD_HASH='b3ceb620a0d5a9a8dda842d8e2c289d9448f369a7ebaba798ef6fadc932132de'
IMAGE_LIMIT=64*1024**2
XML_LIMIT=5*1024**2
RESERVE=15*1024**3
HARD_SECONDS=1500
PY=ROOT/'generated-multisuite-stress-v1'/'venv'/'bin'/'python'
PINS={"1820_84_0220.jpg":"36ce93b8e387b76755cef320ddbaa4cbff6ed716","1829_73_0295.jpg":"5f8583e935af4a2bd4bcde59095d4c176fa91c76","1834_239_0518.jpg":"c598f87916ec430463c58f3a40d70bdad7ef0a55","1835_319_0682.jpg":"43aef0b636c7fad7d8a1c61f3d5313017b788ea2","1841_81_0181.jpg":"ec08328cd1b8c504b7171a963cc78f7f75f0179d","1843_142_0207.jpg":"5a7540a3522565b74ffd631f5c3fbeb8c97f070e","1844_214_0615.jpg":"e991abdd90e5a72fcf34edf1e7add6f791432d6f","1847_130_0342.jpg":"a59b44c16963835736d700279fddff15c38535fb","1857_132_0507.jpg":"20ac62ab2419f5de7aeb085fb9ba21783d0c059d","1870_138_0554.jpg":"d7a0d25d305b7fe265c2eb24a18b683c8aac8fd3","1870_14_0126.jpg":"4694e132f38926b2e5f70797b8c766a031242b53","1870_244_0431.jpg":"cee07c1ef3e302fed06deca2d1c50325ce0aff1f","1870_245_0433.jpg":"9c688fdea776ec993b0402f66df4cbc3c029353e","1871_104_0417.jpg":"df7abcb3ad0881a0cc23f723aaf437d187ac2657","1871_155_0279.jpg":"61813ef42b57c7c8c3dea2b612ad457262b9ed2d","1871_19_0143.jpg":"e10b9cbbe23e42112424400c6390316255832496","1871_22_0169.jpg":"1034da4a03ae4952fd15209911885fa84449d3a9","1871_59_0469.jpg":"49852eaa039ed3bc85b9371c93c6dc3f83ae148f","1871_65_0045.jpg":"7bd936ab20b9fc38c0558d35a484672273590b74","1871_65_0046.jpg":"3ec21f0a97422abb217a5d89f46ae215877c0ddf","1873_1_0017.jpg":"c85a0f5cfeedcbe21e9ef8814e74ca8407bd64a8","1873_69_0497.jpg":"062d13a8db54e610475022c5ca6f22b3df8a23c7","1875_1_0013.jpg":"8bb6b85b378bc15056b33eec6c7f471cf461fb3c","1875_2_0020.jpg":"496516e13945cfd810315d2c91843db6445a594a","1876_158_0491.jpg":"f23128e8a5a82eb559b4bd2148a486a645eda356","1876_174_0602.jpg":"b99bdce17d80713db4058ca0fd16eec20279bb84","1877_115_0136.jpg":"a101df4026f5f5da4e0540e4cb0e16c4d4b32ca5","1877_115_0137.jpg":"f71a5b394f2050e56cb51919805ddcfde1457dfe","1877_7_0059.jpg":"f6894eebe1dca82cc6f6f62afc4a9bfdd915beba","1878_248_0442.jpg":"ea0b1d54573e8b366f4ca8643c82aae92447ca6e","1878_248_0443.jpg":"dbae96956d3ff9108dc969e2b0a25e2d37036dab","1878_249_0449.jpg":"a0c20cebf423c5c7f03137b50359159c280700b1","1878_249_0450.jpg":"6a4b1eaf19b9ee65537f990dcd1eab1a59582cac","1879_1_0011.jpg":"c43746fff0d31bb6988abe0b2320b1cf51aaae07","1879_2_0016.jpg":"1e1844fae63347228473f1a617b31ec0e932012b","1879_247_0279.jpg":"d759f0df39b13ff70bc72eca4a8d9e42fb9907d7","1879_45_0344.jpg":"34e375239171f2b9842963abcdbbd908c39af78b","1881_1_0662.jpg":"fe68d115c42d45b901c0308d5ecc291f56e8ac41","1881_115_0163.jpg":"06dacbd0acc3ba5d68e6cfbe9a33ba9e9ab04b1b","1883_3_0028.jpg":"770d6ccc9fbfc6a51dbd0a8d81f8ecc48237ac07","1883_3_0036.jpg":"8cbbe05091576cf6bc108366ecc75dc877c3246a","1883_55_0044.jpg":"9baaa2e219aae56a5621187cdd31f4ec14d3f27e","1885_1_0007.jpg":"f7d545e9709e8b3dcb1d547abe3819d5b5642293","1885_1_0008.jpg":"d4984421dd3ad5da26861f89994a644754c5e810","1885_120_0249.jpg":"0a90c2264e6575083698c483a711a1ce571fbdd2","1885_5_0054.jpg":"8aa501063e67d10a264c4423fce76850f7583af6","1885_5_0055.jpg":"627719d285611b2050c1764fb7845a0963399697","1887_1_0330.jpg":"fec2273082b305c13508804204dfe57788340108","1887_134_0444.jpg":"f21cd7d4787c04955d24a55307f0b1298be12956","1887_168_0177.jpg":"52d5be80f7931ddb6ed3ef21826dbdfd6b28e807","1887_52_0313.jpg":"b52671131754eb508d68c8edbc84c9a5e175aea8","1887_54_0333.jpg":"381d8e9260631762b204b6d34e63d514da4c8251","1889_1_0018.jpg":"8788527794366523051e30a2176333c7538b1f4e","1889_1_0019.jpg":"a5abd175c5c2c09803c191c7fedef625b639e30f","1891_1_0001.jpg":"d28ced0c8acfa236c90751a49f74c0ae2f43e276","1891_33_0452.jpg":"1e7f41d5246702103a55006e547935205afb520e","1891_5_0058.jpg":"6faf6952866aaa0e57a216685cd1844694cc4dca","1893_2_0023.jpg":"db2b7d9833c3ad83397b32a92487ebada6fe7824","1893_78_0481.jpg":"ba0132207983802b219fee03da27f8a9a67ba890","1893_78_0497.jpg":"d367130e258fe37e14d1f727908bde8ce74e3d92","1900_160_0099.jpg":"7846b6a811b76899010fba111cd118d81b4ce005","1904_263_0459.jpg":"9c9404c0b1d202775c295849a452a0d05576eb20","1906_1_0010.jpg":"386ee0744685433828136d181cb21b4320e93063","1906_260_0025.jpg":"fbfd1371679e4197e148f215bc034eff462cb715","1910_2_0031.jpg":"ff22ebd0223f75057fdd96cb33a683795e60b5be","1910_299_0335.jpg":"f315336958c0b7882ab33a574a92da5d4e642de9","1912_1_0031.jpg":"8eea5993990a6995dab1371b3b36ea1f4731816b","1912_2_0033.jpg":"40d3ba7223aa7a77084b70807bbe383e71046c45","1912_74_0150.jpg":"956a20839eff6cfba03e02b5650440b75d772da2","1914_145_0673.jpg":"0d6c46f8192f9c529ba23bce124ae25edfe2575e","1914_150_0748.jpg":"963f28999b173625d1c60708854579831c4f9489","1914_178_0448.jpg":"f1836dbe104d56a84ec3f222a1847df0b24f2b41","1914_180_0470.jpg":"9471b024d278f6f4ad19294905e0445514d6a758","1914_180_0471.jpg":"c2d7ac87565403921138500648df67a498943e17","1914_192_0589.jpg":"bad81bc04c644550bec7c0591e069dc3abdbc5c9","1916_166_0035.jpg":"9fa14404d355a245278a0268f42b9c2d73340d46","1916_169_0087.jpg":"2c554005da27ff25309f45541e6d400ce6a18e61","1918_1_0015.jpg":"e9600f4e125a5879b0e9c6467f8d4f7576cc50b7","1918_266_0126.jpg":"65e0bfe788af7eb3b7b2728df30b433cd76d0a32","1918_267_0129.jpg":"19e870fba156b20b7dba0194bf92d8dbdb0869b4","1918_268_0134.jpg":"361dd4d987764502f5a64184485c6ee8eb777f33","1918_268_0135.jpg":"0da6126a2615196809b8e24bd44d4fecce89c0b0","1918_71_0779.jpg":"6f63f741e804aa01f38453df11f9985d98f14398","1918_72_0794.jpg":"1602e15e45ba133db289860a8cd56ae9d242da82","1920_147_0606.jpg":"a4953ddcffc19bcd1cf4e1159a1593d4b803d793","1922_4_0057.jpg":"394c7333f7294357005ec093d4721d5ffd4157ec","1924_1_0006.jpg":"6248a4ee8806f761e35888970103a1b0d6b44605","1924_307_0396.jpg":"918697a855a60a26373a9a7d2757ebb8facfcccc","1926_161_0210.jpg":"495cc97511c5911339a1e15254f5e28972a5b1d3","1926_71_0331.jpg":"491eb2a5f56bb7f3f3d5228769f87f29d98719a9","1928_4_0039.jpg":"3656b791c129de43c2c231b37a31ad3719f516df","1929_250_0019.jpg":"a23a62e5a7343cef1c4a2156e229ed0d35cf7c28","1930_113_0193.jpg":"3a51d2a8d8cc8f19ce3c76facf8c4bbcb7e23733","1932_300_0488.jpg":"74a329dfa6da86638cd7e74f6fa76453c48f2f7b","1932_5_0036.jpg":"f66b5be7b90370751cf1f0a826b2b287e81a3307","1936_123_0292.jpg":"6a530ae241cdb4f6b790dc4e3c8a64c4620b87e7","1936_124_0299.jpg":"2bc0023fa16c0352cf2f19c9d67f1d25c5d8c8b1","1938_1_0006.jpg":"7b879da726a9c1eb4ce9a79109dc629591d6a0d7","1938_41_0426.jpg":"bff7001cb3638312810f5f5986729506bb5ff78f","1938_66_0181.jpg":"940f6ba3377b3c0facd0fa8dd5f542578934792c","1939_202_0006.jpg":"71cc69e3885e4f0aca6a950afe9c707ee13abcd8"}


def need(ok,reason):
    if not ok: raise ValueError(reason)


def blob(raw):
    return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):
        raise ValueError('REDIRECT_DENIED')


def get(url,limit,kind=None):
    opener=urllib.request.build_opener(NoRedirect())
    deadline=time.monotonic()+35
    with opener.open(urllib.request.Request(url,headers={'User-Agent':'AlbumistResearch/1.0','Accept':kind or '*/*'}),timeout=12) as res:
        need(res.geturl()==url,'URL_MISMATCH')
        if kind: need(res.headers.get_content_type()==kind,'CONTENT_TYPE')
        length=res.headers.get('Content-Length')
        if length is not None: need(length.isdecimal() and 0<int(length)<=limit,'LENGTH_BOUND')
        data=bytearray()
        while True:
            need(time.monotonic()<deadline,'DOWNLOAD_TIME_BOUND')
            b=res.read(262144)
            if not b: break
            data.extend(b);need(len(data)<=limit,'BYTE_BOUND')
        need(bool(data),'EMPTY')
        if length is not None: need(len(data)==int(length),'LENGTH_MISMATCH')
    return bytes(data)


def manifest(raw):
    need(blob(raw)==LIST_BLOB,'LIST_PIN')
    rows={}
    for line in raw.decode('utf-8').splitlines():
        if not line.strip(): continue
        m=re.fullmatch(r'([0-9]{3}-[0-9]+/[0-9]+\.jp2&CVT=jpeg) ([0-9]{4}_[0-9]+_[0-9]+\.jpg)',line.strip())
        need(m is not None,'LIST_SCHEMA')
        uri,name=m.groups()
        need(name not in rows and uri not in rows.values(),'DUPLICATE_SOURCE')
        rows[name]=uri
    need(len(rows)==101 and set(rows)==set(PINS),'LIST_JOIN')
    return rows


def reference(raw,name):
    need(0<len(raw)<=XML_LIMIT and b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(),'XML_SCOPE')
    root=ET.fromstring(raw)
    pages=[x for x in root.iter() if x.tag.rsplit('}',1)[-1]=='Page']
    need(len(pages)==1,'PAGE_COUNT')
    p=pages[0];need(p.attrib.get('imageFilename')==name,'PAGE_NAME')
    w,h=int(p.attrib['imageWidth']),int(p.attrib['imageHeight'])
    need(0<w<=20000 and 0<h<=20000 and w*h<=130_000_000,'PIXEL_BOUND')
    return w,h


def decode(raw,size):
    from PIL import Image
    need(0<len(raw)<=IMAGE_LIMIT,'IMAGE_BOUND')
    with Image.open(io.BytesIO(raw)) as im:
        need(im.format=='JPEG' and im.size==size,'IMAGE_FORMAT_OR_SIZE')
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
    return {'sha256':sha(raw),'bytes':len(raw),'width':size[0],'height':size[1]}


def put(path,raw):
    need(not path.exists() and not path.is_symlink(),'OUTPUT_EXISTS')
    with path.open('xb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    path.chmod(0o400)
    need(sha(path.read_bytes())==sha(raw),'READBACK')


def atomic(path,d):
    with tempfile.NamedTemporaryFile(mode='w',dir=str(path.parent),delete=False) as f:
        tmp=Path(f.name);json.dump(d,f,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def headroom():
    need(shutil.disk_usage(ROOT).free>=RESERVE+IMAGE_LIMIT+XML_LIMIT,'DISK_RESERVE')
    with open('/proc/meminfo') as f:
        a=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
    need(a>=12*1024**2,'RAM_RESERVE')


def known_idle():
    dirs=list(ROOT.iterdir());need(len(dirs)<=512,'DIRECTORY_BOUND')
    n=0
    for d in dirs:
        if d==JOB or d.is_symlink() or not d.is_dir():continue
        p=d/'worker.lock'
        try:fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        except FileNotFoundError:continue
        try:
            fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB);n+=1
        finally:os.close(fd)
    need(n>0,'LOCK_INVENTORY_UNAVAILABLE')
    return n


def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-mannheim-collection-v1-terminal'
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='mannheim-collection-receipt-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/'oracle-t07-mannheim-collection-v1.json'
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private Mannheim collection acquisition aggregate',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e['PYTHONNOUSERSITE']='1'
    return e


def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0,'NO_ROOT')
    started=time.monotonic()
    report=dict(schema='albumist-t07-mannheim-collection-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),publisher_commit=REF,expected_pages=101,admitted_images=0,holdout_used=False,scientific_admission=False)
    state={};stage='preflight';fixtures=0
    with (JOB/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,'DEADLINE')
            need(shutil.disk_usage(ROOT).free>=RESERVE+101*(IMAGE_LIMIT+XML_LIMIT),'COLLECTION_SPACE')
            headroom();report['known_unlocked_worker_locks']=known_idle()
            stage='fixture_controls'
            p=subprocess.run([str(PY),str(Path(__file__).resolve()),'--selftest'],env=env(),capture_output=True,timeout=25)
            need(p.returncode==0,'FIXTURE_FAILURE');fixtures=6
            stage='manifest';rows=manifest(get(BASE+'imageurls.list',65536))
            (JOB/'images').mkdir(mode=0o700);(JOB/'references').mkdir(mode=0o700)
            atomic(JOB/'state.json',state)
            for name in [OLD_NAME]+sorted(n for n in rows if n!=OLD_NAME):
                need(time.monotonic()-started<1200,'JOB_TIME_BOUND')
                headroom();known_idle()
                stage='reference'
                xml=get(BASE+'reichsanzeiger-1820-1939/GT-PAGE/'+name.replace('.jpg','.xml'),XML_LIMIT)
                need(blob(xml)==PINS[name],'REFERENCE_PIN')
                size=reference(xml,name)
                stage='scan'
                if name==OLD_NAME:
                    target=ROOT/'t07-mannheim-scan-v2'/name
                    need(not target.is_symlink() and 0<target.stat().st_size<=IMAGE_LIMIT,'OLD_SCAN_SCOPE')
                    raw=target.read_bytes();need(sha(raw)==OLD_HASH,'OLD_SCAN_PIN')
                else:
                    raw=get(SCAN+rows[name],IMAGE_LIMIT,'image/jpeg')
                    target=JOB/'images'/name;put(target,raw)
                stage='decode'
                p=subprocess.run([str(PY),str(Path(__file__).resolve()),'--decode',name,str(size[0]),str(size[1])],env=env(),capture_output=True,timeout=30)
                need(p.returncode==0 and len(p.stdout)<4096,'DECODE_PROCESS')
                item=json.loads(p.stdout)
                need(item=={'sha256':sha(raw),'bytes':len(raw),'width':size[0],'height':size[1]},'DECODE_READBACK')
                stage='checkpoint'
                put(JOB/'references'/name.replace('.jpg','.xml'),xml)
                state[name]=dict(item,reference_blob=PINS[name],reference_sha256=sha(xml),reference_bytes=len(xml),reused=name==OLD_NAME)
                atomic(JOB/'state.json',state)
                del raw,xml
                time.sleep(0.5)
            report['status']='COLLECTION_QUARANTINE_VERIFIED'
        except Exception as e:
            report.update(status='COLLECTION_PARTIAL_OR_BLOCKED',stage=stage,error_type=type(e).__name__)
            if isinstance(e,urllib.error.HTTPError):report['http_status']=e.code
            if isinstance(e,ValueError) and re.fullmatch(r'[A-Z_]{1,60}',str(e)):report['reason']=str(e)
        report.update(utc=stamp(),fixture_controls=fixtures,verified_pages=len(state),reused_pages=sum(x['reused'] for x in state.values()),new_verified_pages=sum(not x['reused'] for x in state.values()),verified_image_bytes=sum(x['bytes'] for x in state.values()),verified_reference_bytes=sum(x['reference_bytes'] for x in state.values()),checkpoint_sha256=sha((JOB/'state.json').read_bytes()) if (JOB/'state.json').is_file() else None,free_bytes=shutil.disk_usage(ROOT).free)
        atomic(JOB/'status.json',report)
        publish(report)
        return 0 if report['status']=='COLLECTION_QUARANTINE_VERIFIED' else 75


def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0 and PY.is_file(),'EXISTING_RUNTIME')
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,'DEADLINE')
    headroom();known_idle()
    JOB.mkdir(mode=0o700)
    own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD_SECONDS),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2)
    need(proc.poll() is None,'WORKER_EXITED')
    print('COLLECTION_WORKER_LAUNCHED_NOT_COMPLETED')
    return 0


class Controls(unittest.TestCase):
    def fixture(self):
        from PIL import Image
        f=io.BytesIO();Image.new('RGB',(16,12)).save(f,format='JPEG');return f.getvalue()
    def test_jpeg(self):
        b=self.fixture();self.assertEqual(decode(b,(16,12))['sha256'],sha(b))
    def test_dimensions(self):
        with self.assertRaises(ValueError):decode(self.fixture(),(12,16))
    def test_reference(self):
        self.assertEqual(reference(b'<PcGts><Page imageFilename="a.jpg" imageWidth="16" imageHeight="12"/></PcGts>','a.jpg'),(16,12))
    def test_wrong_name(self):
        with self.assertRaises(ValueError):reference(b'<PcGts><Page imageFilename="b.jpg" imageWidth="16" imageHeight="12"/></PcGts>','a.jpg')
    def test_bad_manifest(self):
        with self.assertRaisesRegex(ValueError,'LIST_PIN'):manifest(b'bad')
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'state.json';atomic(p,{'x':1});atomic(p,{'x':2});self.assertEqual(json.loads(p.read_bytes()),{'x':2})


if __name__=='__main__':
    args=sys.argv[1:]
    if args==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif args==['--worker']:sys.exit(worker())
    elif len(args)==4 and args[0]=='--decode':
        name=args[1];need(name in PINS,'DECODE_SCOPE')
        target=ROOT/'t07-mannheim-scan-v2'/name if name==OLD_NAME else JOB/'images'/name
        need(not target.is_symlink() and 0<target.stat().st_size<=IMAGE_LIMIT,'LOCAL_SCOPE')
        print(json.dumps(decode(target.read_bytes(),(int(args[2]),int(args[3]))),sort_keys=True))
    else:need(not args,'ARGUMENTS');sys.exit(launch())
