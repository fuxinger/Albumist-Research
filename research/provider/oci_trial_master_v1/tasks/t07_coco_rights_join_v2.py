"""Bounded official COCO image-license metadata join; no image fetch or admission."""
import collections, datetime as dt, hashlib, io, json, os, re, shutil, sys, tempfile, time
import unittest, urllib.request, urllib.error, urllib.parse, zipfile
from pathlib import Path

TASK='t07-coco-rights-join-v2'
URL='https://storage.googleapis.com/images.cocodataset.org/annotations/annotations_trainval2014.zip'
SIZE=252872794
PIN='031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009'
TEXT_PIN='1444893ce7dbcd8419b2ec9be6beb0dba9cf8a43bf36cab4293d5ba6cecb7fb1'
JSON_PIN='293009e891f5f1a17ced077cea2eb2defa6f500aee29066e57f2534fac31f47a'
MEMBER='annotations/captions_train2014.json'


def need(ok,reason):
    if not ok: raise ValueError(reason)


def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'DUPLICATE_KEY');d[k]=v
    return d


def sha(raw):return hashlib.sha256(raw).hexdigest()


def member(z,name,maxsize):
    entries=[x for x in z.infolist() if x.filename==name]
    need(len(entries)==1 and 0<entries[0].file_size<=maxsize,'ZIP_MEMBER_BOUND')
    return z.read(entries[0])


def join(text,coco):
    targets={}
    for k,v in text['imgs'].items():
        if v['set'] not in ('train','val'):continue
        i=int(k);need(i not in targets and v['file_name']==('COCO_train2014_%012d.jpg'%i),'TEXT_IDENTITY')
        targets[i]=v
    licenses={}
    for v in coco['licenses']:
        i=v['id'];need(type(i) is int and i not in licenses and isinstance(v['url'],str),'LICENSE_SCHEMA');licenses[i]=v['url']
    rows={};conflicts=set();seen=set()
    for v in coco['images']:
        i=v['id']
        if i not in targets:continue
        if i in seen:conflicts.add(i);continue
        seen.add(i);t=targets[i]
        if any(v.get(k)!=t.get(k) for k in ('file_name','width','height')):conflicts.add(i);continue
        url=licenses.get(v.get('license'),'');u=urllib.parse.urlsplit(url)
        m=re.fullmatch(r'/licenses/(by|by-sa|by-nc|by-nc-sa|by-nd|by-nc-nd)/([0-9.]+)/?',u.path)
        kind=m.group(1) if m and u.hostname=='creativecommons.org' and u.scheme in ('http','https') else 'other_or_unknown'
        flickr=v.get('flickr_url','');f=urllib.parse.urlsplit(flickr)
        valid_flickr=f.scheme in ('http','https') and bool(f.hostname) and (f.hostname.endswith('.staticflickr.com') or f.hostname.endswith('.static.flickr.com'))
        rows[i]=dict(image_id=i,split=t['set'],filename=t['file_name'],declared_license_url=url,license_class=kind,
                     flickr_source_url=flickr if valid_flickr else None,attribution_verified=False,admitted=False)
    for i in conflicts:rows.pop(i,None)
    counts=collections.Counter(v['license_class'] for v in rows.values())
    return rows,dict(target_devval=len(targets),matched=len(rows),unmatched=len(targets)-len(seen),conflicting=len(conflicts),
        declared_license_classes=dict(counts),declared_by_or_by_sa=sum(counts[k] for k in ('by','by-sa')),
        attribution_verified=0,images_downloaded=0,admitted_images=0)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None


def download(path):
    opener=urllib.request.build_opener(NoRedirect());h=hashlib.sha256();n=0;start=time.monotonic()
    with opener.open(URL,timeout=12) as res, path.open('xb') as out:
        need(res.geturl()==URL,'SOURCE_REDIRECT')
        while True:
            need(time.monotonic()-start<70,'DOWNLOAD_DEADLINE')
            b=res.read(1024**2)
            if not b:break
            n+=len(b);need(n<=SIZE,'DOWNLOAD_BOUND');h.update(b);out.write(b)
    need(n==SIZE and h.hexdigest()==PIN,'ARCHIVE_PIN')


def publish(root,report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-coco-rights-join-v2-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='coco-rights-receipt-',dir=str(root)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t07-coco-rights-join-v2.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private COCO license metadata candidate join',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def main():
    root=Path.home()/'.albumist-oci';sys.path.insert(0,str(root));import telemetry as t
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    os.umask(0o077);source=Path(__file__).read_bytes()
    report=dict(schema='albumist-t07-coco-rights-join-v2',started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        source_blob=hashlib.sha1(('blob %d'%len(source)).encode()+b'\0'+source).hexdigest(),
        images_downloaded=0,admitted_images=0,attribution_verified=0,holdout_used=False,model_tests_authorized=False,scientific_admission=False)
    stage='preflight'
    try:
        need(shutil.disk_usage(root).free>=16*1024**3,'DISK_RESERVE')
        with open('/proc/meminfo') as f:available=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
        need(available>=12*1024**2,'RAM_RESERVE')
        path=root/'t07-cocotext-metadata-v1'/'cocotext.v2.zip'
        need(path.is_file() and not path.is_symlink() and path.stat().st_size==12173449,'TEXT_ARCHIVE')
        raw=path.read_bytes();need(sha(raw)==TEXT_PIN,'TEXT_PIN')
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=[x.filename for x in z.infolist() if not x.is_dir() and x.filename.lower().endswith('.json')]
            need(len(names)==1,'TEXT_MEMBER');data=member(z,names[0],128*1024**2)
        need(sha(data)==JSON_PIN,'TEXT_JSON_PIN');text=json.loads(data,object_pairs_hook=unique);del data,raw
        folder=root/TASK;folder.mkdir(mode=0o700)
        with tempfile.TemporaryDirectory(prefix='coco-rights-',dir=str(folder)) as tmp:
            stage='download';archive=Path(tmp)/'coco.zip';download(archive)
            stage='join'
            with zipfile.ZipFile(archive) as z:data=member(z,MEMBER,256*1024**2)
            coco=json.loads(data,object_pairs_hook=unique);del data
            rows,result=join(text,coco);need(result['target_devval']==53686,'TARGET_COUNT')
            need(result['matched']+result['unmatched']+result['conflicting']==53686,'ACCOUNTING')
            report.update(result,metadata_archive_sha256=PIN,metadata_archive_bytes=SIZE,checksum_source='TFDS published checksum',text_archive_sha256=TEXT_PIN)
            stage='persist';target=folder/'candidate-license-metadata.jsonl';h=hashlib.sha256()
            with target.open('xb') as out:
                for i in sorted(rows):
                    b=(json.dumps(rows[i],sort_keys=True)+'\n').encode();out.write(b);h.update(b)
                out.flush();os.fsync(out.fileno())
            target.chmod(0o400);need(sha(target.read_bytes())==h.hexdigest(),'LOCAL_READBACK')
            report.update(status='LICENSE_METADATA_JOIN_VERIFIED',local_candidate_sha256=h.hexdigest())
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile,StopIteration) as e:
        report.update(status='LICENSE_METADATA_JOIN_BLOCKED',stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and re.fullmatch('[A-Z_]{1,60}',str(e)) else 'SOURCE_OR_FORMAT_ERROR')
        if isinstance(e,urllib.error.HTTPError):report['http_status']=e.code
    report['utc']=dt.datetime.now(dt.timezone.utc).isoformat();publish(root,report)
    return 0 if report['status']=='LICENSE_METADATA_JOIN_VERIFIED' else 75


class Controls(unittest.TestCase):
    def fixture(self):
        a={'set':'train','file_name':'COCO_train2014_000000000001.jpg','width':10,'height':20}
        return {'imgs':{'1':a,'2':dict(a,set='test')}},{'licenses':[{'id':1,'url':'http://creativecommons.org/licenses/by/2.0/'}],'images':[dict(a,id=1,license=1,flickr_url='https://farm1.staticflickr.com/a.jpg')]}
    def test_exact_join(self):
        t,c=self.fixture();rows,r=join(t,c);self.assertEqual((r['target_devval'],r['matched'],r['declared_by_or_by_sa'],r['admitted_images']),(1,1,1,0));self.assertFalse(rows[1]['attribution_verified'])
    def test_conflict(self):
        t,c=self.fixture();c['images'][0]['width']=11;self.assertEqual(join(t,c)[1]['conflicting'],1)
    def test_duplicate(self):
        t,c=self.fixture();c['images']*=2;self.assertEqual(join(t,c)[1]['conflicting'],1)
    def test_no_match(self):
        t,c=self.fixture();c['images']=[];self.assertEqual(join(t,c)[1]['unmatched'],1)
    def test_unknown_license(self):
        t,c=self.fixture();c['licenses'][0]['url']='https://example.org/licenses/by/2.0/';self.assertEqual(join(t,c)[1]['declared_by_or_by_sa'],0)
    def test_bad_text_name(self):
        t,c=self.fixture();t['imgs']['1']['file_name']='wrong.jpg'
        with self.assertRaises(ValueError):join(t,c)
    def test_member_bound(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr('x','abc')
        with zipfile.ZipFile(b) as z:
            with self.assertRaises(ValueError):member(z,'x',2)


if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
