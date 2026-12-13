"""Bounded official train/validation annotation acquisition; no images or models."""
import collections, datetime as dt, hashlib, io, json, os, re, shutil, tempfile
import unittest, urllib.request, urllib.error, urllib.parse, zipfile
from pathlib import Path
import sys

TASK='t07-cocotext-metadata-v1'
URL='https://github.com/bgshih/cocotext/releases/download/dl/cocotext.v2.zip'
SIZE=12173449
MAX_JSON=128*1024**2


def need(ok,reason):
    if not ok: raise ValueError(reason)


def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'DUPLICATE_JSON_KEY');d[k]=v
    return d


def inspect(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files=z.infolist()
        need(0<len(files)<=16 and sum(x.file_size for x in files)<=MAX_JSON,'ZIP_BOUND')
        members=[x for x in files if not x.is_dir() and x.filename.lower().endswith('.json')]
        need(len(members)==1,'JSON_MEMBER_COUNT')
        data=z.read(members[0])
    d=json.loads(data,object_pairs_hook=unique)
    imgs,anns=d['imgs'],d['anns']
    need(type(imgs) is dict and type(anns) is dict and len(imgs)<=70000 and len(anns)<=260000,'ROW_BOUNDS')
    splits={}
    for k,row in imgs.items():
        need(re.fullmatch(r'[0-9]+',k) and type(row) is dict and row.get('set') in ('train','val','test'),'IMAGE_SCHEMA')
        splits[k]=row['set']
    counts=collections.Counter();positive=set()
    for k,row in anns.items():
        need(re.fullmatch(r'[0-9]+',k) and type(row) is dict and type(row.get('image_id')) is int,'ANNOTATION_SCHEMA')
        i=str(row['image_id']);need(i in splits,'ORPHAN_ANNOTATION')
        need(splits[i] in ('train','val'),'TEST_ANNOTATION_NOT_ALLOWED')
        counts[splits[i]]+=1;positive.add(i)
    # No reading/scoring text, boxes, test images or test annotation values.
    return dict(train_images=sum(v=='train' for v in splits.values()),val_images=sum(v=='val' for v in splits.values()),
        train_annotations=counts['train'],val_annotations=counts['val'],
        train_images_with_annotations=sum(splits[i]=='train' for i in positive),
        val_images_with_annotations=sum(splits[i]=='val' for i in positive),
        archive_sha256=hashlib.sha256(raw).hexdigest(),annotation_json_sha256=hashlib.sha256(data).hexdigest(),
        archive_bytes=len(raw),publisher_digest_available=False)


class ReleaseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        u=urllib.parse.urlsplit(newurl)
        need(u.scheme=='https' and u.hostname in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com') and not u.username and not u.password,'REDIRECT_SCOPE')
        return super().redirect_request(req,fp,code,msg,headers,newurl)


def download():
    opener=urllib.request.build_opener(ReleaseRedirect())
    with opener.open(urllib.request.Request(URL,headers={'User-Agent':'AlbumistResearch/1.0'}),timeout=20) as res:
        raw=res.read(SIZE+1)
    need(len(raw)==SIZE,'PUBLISHER_SIZE_MISMATCH')
    return raw


def publish(root,report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-cocotext-metadata-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='cocotext-receipt-',dir=str(root)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t07-cocotext-metadata-v1.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private COCO-Text annotation acquisition aggregate',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def main():
    root=Path.home()/'.albumist-oci';sys.path.insert(0,str(root));import telemetry as t
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    os.umask(0o077)
    source=Path(__file__).read_bytes()
    report=dict(schema='albumist-t07-cocotext-metadata-v1',started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        source_blob=hashlib.sha1(('blob %d'%len(source)).encode()+b'\0'+source).hexdigest(),release_asset_id=8115385,
        admitted_images=0,images_downloaded=0,holdout_used=False,model_tests_authorized=False,scientific_admission=False)
    stage='preflight'
    try:
        need(shutil.disk_usage(root).free>=15*1024**3,'DISK_RESERVE')
        with open('/proc/meminfo') as f:available=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
        need(available>=12*1024**2,'RAM_RESERVE')
        folder=root/TASK;folder.mkdir(mode=0o700)
        stage='download';raw=download()
        stage='inspect';report.update(inspect(raw))
        stage='persist';target=folder/'cocotext.v2.zip'
        with target.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        target.chmod(0o400);need(hashlib.sha256(target.read_bytes()).hexdigest()==report['archive_sha256'],'LOCAL_READBACK')
        report.update(status='ANNOTATION_CANDIDATE_VERIFIED',local_archive_retained=True)
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile,StopIteration) as e:
        report.update(status='ANNOTATION_ACQUISITION_BLOCKED',stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and re.fullmatch('[A-Z_]{1,60}',str(e)) else 'SOURCE_OR_FORMAT_ERROR')
        if isinstance(e,urllib.error.HTTPError):report['http_status']=e.code
    report['utc']=dt.datetime.now(dt.timezone.utc).isoformat();publish(root,report)
    return 0 if report['status']=='ANNOTATION_CANDIDATE_VERIFIED' else 75


class Controls(unittest.TestCase):
    def fixture(self,d):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr('annotations.json',json.dumps(d))
        return b.getvalue()
    def test_counts(self):
        r=inspect(self.fixture({'imgs':{'1':{'set':'train'},'2':{'set':'val'},'3':{'set':'test'}},'anns':{'4':{'image_id':1},'5':{'image_id':1}}}))
        self.assertEqual((r['train_images'],r['val_images'],r['train_annotations'],r['val_annotations']),(1,1,2,0))
    def test_test_annotation(self):
        with self.assertRaisesRegex(ValueError,'TEST_ANNOTATION'):inspect(self.fixture({'imgs':{'1':{'set':'test'}},'anns':{'4':{'image_id':1}}}))
    def test_orphan(self):
        with self.assertRaisesRegex(ValueError,'ORPHAN'):inspect(self.fixture({'imgs':{},'anns':{'4':{'image_id':1}}}))
    def test_duplicate(self):
        with self.assertRaises(ValueError):unique([('x',1),('x',2)])
    def test_zip(self):
        with self.assertRaises(zipfile.BadZipFile):inspect(b'not a zip')


if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
