"""Bounded metadata-only independent OCR source preflight.
No image/archive GET, range requests, extraction, media inspection, admission or inference."""
import datetime as dt, hashlib, json, os, re, shutil, sys, tempfile, time, unittest, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path.home()/'.albumist-oci'
TASK='t07-independent-reference-metadata-v1'
BNL='https://data.bnl.lu/wp-content/uploads/2021/07/bnl-ground-truth-newspapers-before-1878.zip'
CAT='https://data.public.lu/api/1/datasets/digitised-luxembourg-historical-newspapers-journaux-historiques-luxembourgeois-numerises/'
HF='https://huggingface.co/api/datasets/biglam/bnl_ground_truth_newspapers_before_1878'
BERLIN='https://zenodo.org/api/records/2583866'
GT='https://zenodo.org/api/records/1344132'
ALLOW={BNL:'HEAD',CAT:'GET',HF:'GET',BERLIN:'GET',GT:'GET'}
HEX=re.compile(r'[a-f0-9]{40}|[a-f0-9]{64}')
TOKEN=re.compile(r'[A-Za-z0-9_.+ -]{1,120}')
MAX_JSON=2*1024**2
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def safe_token(x):
    return x if isinstance(x,str) and TOKEN.fullmatch(x) else None
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def check_request(url,method):
    need(ALLOW.get(url)==method,'REQUEST_SCOPE')
def request(url,method):
    check_request(url,method)
    req=urllib.request.Request(url,method=method,headers={'Accept':'application/json' if method=='GET' else '*/*','User-Agent':'Albumist-research-metadata-preflight/1'})
    r=dict(method=method,status='UNVERIFIED')
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=10) as f:
            need(f.geturl()==url,'RESPONSE_SCOPE')
            r['http_status']=f.status
            r['status']='HTTP_RESPONSE'
            n=f.headers.get('Content-Length')
            if n and n.isascii() and n.isdigit() and len(n)<=12:r['content_length']=int(n)
            r['content_type']=safe_token(f.headers.get_content_type().replace('/','-'))
            if method=='HEAD':return r,None
            need(f.headers.get_content_type() in ('application/json','application/vnd.invenio+json'),'JSON_CONTENT_TYPE')
            need(r.get('content_length',0)<=MAX_JSON,'JSON_SIZE')
            b=f.read(MAX_JSON+1);need(len(b)<=MAX_JSON,'JSON_SIZE')
            d=json.loads(b);need(type(d) is dict,'JSON_OBJECT')
            r.update(metadata_sha256=sha(b),metadata_bytes=len(b))
            return r,d
    except urllib.error.HTTPError as e:
        r.update(status='HTTP_ERROR_OR_REDIRECT',http_status=e.code)
        e.close()
    except Exception as e:
        r.update(status='METADATA_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):r['reason']=str(e)
    return r,None
def catalog(d):
    need(isinstance(d.get('resources'),list) and len(d['resources'])<=200,'CATALOG_SCHEMA')
    exact=[x for x in d['resources'] if x.get('url')==BNL]
    need(len(exact)==1,'RESOURCE_IDENTITY')
    r=exact[0];c=r.get('checksum') or {}
    h=c.get('value') if isinstance(c,dict) else None
    typ=c.get('type') if isinstance(c,dict) else None
    # Never normalize an invalid publisher checksum or infer missing digits.
    expected=h if isinstance(h,str) and HEX.fullmatch(h) else None
    n=r.get('filesize')
    return dict(catalog_license=safe_token(d.get('license')),exact_resource_matched=True,resource_size_bytes=n if type(n) is int and n>0 else None,publisher_checksum_type=safe_token(typ),publisher_checksum=expected,publisher_checksum_format_valid=expected is not None,archive_bytes_verified=False)
def hf(d):
    need(d.get('id')=='biglam/bnl_ground_truth_newspapers_before_1878','MIRROR_IDENTITY')
    pin=d.get('sha');need(isinstance(pin,str) and re.fullmatch('[a-f0-9]{40}',pin),'MIRROR_REVISION')
    card=d.get('cardData') or {};need(type(card) is dict,'CARD_SCHEMA')
    siblings=d.get('siblings') or [];need(type(siblings) is list and len(siblings)<=5000,'FILE_COUNT')
    counts={}
    for s in siblings:
        p=s.get('rfilename')
        need(isinstance(p,str) and len(p)<=2048,'FILENAME')
        ext=Path(p).suffix.lower()
        k=ext if ext in ('.md','.json','.parquet','.zip','.txt','.py','.gitattributes') else 'other'
        counts[k]=counts.get(k,0)+1
    return dict(revision=pin,private=d.get('private') is True,gated=d.get('gated') is not False and d.get('gated') is not None,declared_license=safe_token(card.get('license')),file_extension_counts=counts,mirror_to_publisher_identity_verified=False,source_group_mapping_verified=False)
def zenodo(d,id):
    need(str(d.get('id'))==str(id),'RECORD_IDENTITY')
    meta=d.get('metadata');need(type(meta) is dict,'RECORD_META')
    lic=meta.get('license');lic=lic.get('id') if isinstance(lic,dict) else lic
    fs=d.get('files') or [];need(type(fs) is list and len(fs)<=200,'RECORD_FILES')
    rows=[]
    for f in fs:
        name=f.get('key');need(isinstance(name,str) and re.fullmatch('[A-Za-z0-9_.+-]{1,180}',name) and not name.startswith('.'),'RECORD_FILENAME')
        c=f.get('checksum');n=f.get('size')
        rows.append(dict(name=name,size_bytes=n if type(n) is int and n>0 else None,publisher_checksum=c if isinstance(c,str) and re.fullmatch('(?:md5:[a-f0-9]{32}|sha256:[a-f0-9]{64}|sha1:[a-f0-9]{40})',c) else None))
    return dict(record_id=id,declared_license=safe_token(lic),files=rows,asset_specific_rights_verified=False,privacy_scope_verified=False,training_overlap_verified=False)
class Controls(unittest.TestCase):
    def test_head(self):check_request(BNL,'HEAD')
    def test_archive_get(self):
        with self.assertRaises(ValueError):check_request(BNL,'GET')
    def test_unknown(self):
        with self.assertRaises(ValueError):check_request(HF+'/rows','GET')
    def test_catalog(self):
        x=catalog(dict(license='cc-zero',resources=[dict(url=BNL,checksum=dict(type='sha1',value='a'*40),filesize=123)]))
        self.assertTrue(x['publisher_checksum_format_valid']);self.assertFalse(x['archive_bytes_verified'])
    def test_bad_checksum(self):
        x=catalog(dict(resources=[dict(url=BNL,checksum=dict(type='sha1',value='\\'+'a'*40))]))
        self.assertIsNone(x['publisher_checksum'])
    def test_mirror(self):
        x=hf(dict(id='biglam/bnl_ground_truth_newspapers_before_1878',sha='a'*40,cardData=dict(license='cc0-1.0'),siblings=[dict(rfilename='data/a.parquet')]))
        self.assertEqual(x['file_extension_counts'],{'.parquet':1});self.assertFalse(x['mirror_to_publisher_identity_verified'])
    def test_record(self):
        with self.assertRaises(ValueError):zenodo(dict(id=9),2583866)
    def test_redirect(self):self.assertIsNone(NoRedirect().redirect_request(None,None,302,'',{},'https://example.com'))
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
    report=dict(schema='albumist-t07-independent-reference-metadata-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='HEAD and bounded metadata APIs only, no archive GET or redirect following. Evidence is not rights, privacy, source independence or scientific approval.',sources={},manual_media_review=False,media_downloaded_bytes=0,pixels_read=0,admitted_images=0,holdout_used=False,scientific_admission=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==8,'CONTROLS');report['fixture_controls']=p.testsRun
        for key,url,method,parse in [('bnl_archive',BNL,'HEAD',None),('bnl_catalog',CAT,'GET',catalog),('bnl_mirror',HF,'GET',hf),('berlin',BERLIN,'GET',lambda x:zenodo(x,2583866)),('gt4histocr',GT,'GET',lambda x:zenodo(x,1344132))]:
            if time.monotonic()-start>85:
                report['sources'][key]=dict(status='TIME_BUDGET');continue
            r,d=request(url,method)
            if d is not None and parse is not None:
                try:r['metadata']=parse(d);r['status']='METADATA_PARSED'
                except Exception as e:
                    r.update(status='METADATA_SCHEMA_BLOCKED',error_type=type(e).__name__)
                    if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):r['reason']=str(e)
            report['sources'][key]=r
        report['status']='METADATA_SCREEN_COMPLETE_NO_ADMISSION'
    except Exception as e:
        report.update(status='METADATA_SCREEN_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
    publish(report);return 0 if report['status']=='METADATA_SCREEN_COMPLETE_NO_ADMISSION' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
