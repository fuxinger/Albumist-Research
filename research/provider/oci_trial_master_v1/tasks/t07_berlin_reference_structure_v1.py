"""Audit only publisher-supplied historical PAGE-XML annotation archive.
No scanned image acquisition, display, OCR inference, or scientific admission."""
import datetime as dt, hashlib, io, json, os, re, shutil, stat, sys, tempfile, time, unittest, urllib.request, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
ROOT=Path.home()/'.albumist-oci'
TASK='t07-berlin-reference-structure-v1'
API='https://zenodo.org/api/records/2583866'
FILE='gt_page.zip'
SIZE=813883
MD5='02598a36eb09d50ccb6276f87d81be6c'
URLS={'https://zenodo.org/api/records/2583866/files/gt_page.zip/content','https://zenodo.org/records/2583866/files/gt_page.zip','https://zenodo.org/records/2583866/files/gt_page.zip?download=1'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def fetch(url,cap):
    need(url==API or url in URLS,'SOURCE_SCOPE')
    req=urllib.request.Request(url,headers={'User-Agent':'Albumist-reference-structure/1','Accept':'application/json' if url==API else 'application/zip,application/octet-stream'})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=15) as f:
        need(f.geturl()==url and f.status==200,'RESPONSE_SCOPE')
        n=f.headers.get('Content-Length')
        if n is not None:need(n.isdigit() and int(n)<=cap,'DOWNLOAD_BOUND')
        data=f.read(cap+1);need(len(data)<=cap,'DOWNLOAD_BOUND')
        return data
def asset(d):
    need(d.get('id')==2583866,'RECORD_ID')
    lic=d['metadata']['license'];need(isinstance(lic,dict) and lic.get('id')=='cc-zero','RECORD_LICENSE')
    files=[f for f in d.get('files',[]) if f.get('key')==FILE]
    need(len(files)==1,'FILE_IDENTITY');f=files[0]
    need(f.get('size')==SIZE and f.get('checksum')=='md5:'+MD5,'FILE_PIN')
    url=f.get('links',{}).get('self')
    need(url in URLS,'FILE_LINK_SCOPE')
    return url
def inspect_xml(raw):
    need(0<len(raw)<=4*1024**2,'XML_SIZE')
    # UTF-8/ASCII only; block DTD/entity declarations before parsing.
    text=raw.decode('utf-8-sig',errors='strict')
    need(not re.search(r'<!\s*(?:DOCTYPE|ENTITY)',text,re.I) and '\0' not in text,'XML_DECLARATION')
    root=ET.fromstring(text)
    def tag(e):return e.tag.rsplit('}',1)[-1]
    need(tag(root)=='PcGts','PAGE_ROOT')
    pages=[e for e in root.iter() if tag(e)=='Page'];need(len(pages)==1,'PAGE_COUNT')
    p=pages[0]
    w=int(p.attrib['imageWidth']);h=int(p.attrib['imageHeight'])
    need(0<w<=100000 and 0<h<=100000 and w*h<=100_000_000,'PAGE_DIMENSIONS')
    name=p.attrib['imageFilename']
    need(0<len(name)<=512 and not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts and '\\' not in name,'PAGE_FILENAME')
    lines=regions=with_text=chars=bad_geometry=multi_text=0;ids=set()
    for e in p.iter():
        if tag(e)=='TextRegion':regions+=1
        if tag(e)!='TextLine':continue
        lines+=1;need(lines<=20000,'LINE_BOUND')
        i=e.attrib.get('id');need(i and i not in ids,'LINE_ID');ids.add(i)
        coords=[c for c in e if tag(c)=='Coords']
        if len(coords)!=1:bad_geometry+=1
        else:
            try:
                pts=[tuple(map(int,z.split(','))) for z in coords[0].attrib['points'].split()]
                need(len(pts)>=3 and all(len(q)==2 and 0<=q[0]<=w and 0<=q[1]<=h for q in pts),'COORDS')
            except (ValueError,KeyError):bad_geometry+=1
        texts=[u.text or '' for c in e if tag(c)=='TextEquiv' for u in c if tag(u)=='Unicode']
        if len(texts)>1:multi_text+=1
        if len(texts)==1 and texts[0].strip():with_text+=1;chars+=len(texts[0])
    return name,dict(lines=lines,regions=regions,lines_with_single_nonempty_unicode=with_text,reference_characters=chars,lines_with_invalid_geometry=bad_geometry,lines_with_multiple_transcriptions=multi_text)
def inspect_archive(data):
    names=set();pages=set();totals={};expanded=0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        members=z.infolist();need(1<=len(members)<=1000,'ZIP_COUNT')
        for m in members:
            p=PurePosixPath(m.filename)
            need(not p.is_absolute() and '..' not in p.parts and '\\' not in m.filename and m.filename not in names,'ZIP_PATH')
            names.add(m.filename);need(not m.flag_bits&1 and not stat.S_ISLNK(m.external_attr>>16),'ZIP_TYPE')
            if m.is_dir():continue
            need(p.suffix.lower()=='.xml' and 0<m.file_size<=4*1024**2,'XML_ONLY')
            expanded+=m.file_size;need(expanded<=64*1024**2,'ZIP_EXPANDED')
            raw=z.read(m);need(len(raw)==m.file_size,'ZIP_SIZE')
            name,row=inspect_xml(raw);need(name not in pages,'DUPLICATE_PAGE');pages.add(name)
            for k,v in row.items():totals[k]=totals.get(k,0)+v
    need(len(pages)==50,'EXPECTED_PAGES')
    return dict(pages=len(pages),expanded_xml_bytes=expanded,**totals,document_group_identity_verified=False,reference_semantics_verified=False,media_pairing_verified=False)
class Controls(unittest.TestCase):
    def test_asset(self):self.assertIn(asset(dict(id=2583866,metadata={'license':{'id':'cc-zero'}},files=[dict(key=FILE,size=SIZE,checksum='md5:'+MD5,links={'self':sorted(URLS)[0]})])),URLS)
    def test_wrong_asset(self):
        with self.assertRaises(ValueError):asset(dict(id=1))
    def test_dtd(self):
        with self.assertRaises(ValueError):inspect_xml(b'<!DOCTYPE a><PcGts/>')
    def test_xml(self):
        name,row=inspect_xml(b'<PcGts><Page imageFilename="a.tif" imageWidth="20" imageHeight="20"><TextRegion><TextLine id="l1"><Coords points="0,0 10,0 10,10"/><TextEquiv><Unicode>Test</Unicode></TextEquiv></TextLine></TextRegion></Page></PcGts>')
        self.assertEqual(row['lines_with_single_nonempty_unicode'],1);self.assertEqual(row['lines_with_invalid_geometry'],0)
    def test_nonxml(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr('x.png',b'x')
        with self.assertRaises(ValueError):inspect_archive(b.getvalue())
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
    report=dict(schema='albumist-t07-berlin-reference-structure-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Publisher CC0 historical PAGE-XML annotation structure only; local references, no raw text or names published. No image download, privacy/source independence or scientific approval.',manual_media_review=False,media_downloaded_bytes=0,pixels_read=0,admitted_images=0,holdout_used=False,scientific_admission=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==5,'CONTROLS');report['fixture_controls']=p.testsRun
        meta=fetch(API,2*1024**2);url=asset(json.loads(meta))
        report['metadata_sha256']=sha(meta)
        data=fetch(url,SIZE);need(len(data)==SIZE and hashlib.md5(data).hexdigest()==MD5,'PUBLISHER_CHECKSUM')
        report.update(reference_archive_bytes=len(data),reference_archive_sha256=sha(data),publisher_md5_verified=True)
        result=inspect_archive(data)
        with (job/FILE).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        (job/FILE).chmod(0o400)
        report.update(result,status='REFERENCE_STRUCTURE_COMPLETE_NO_ADMISSION')
    except Exception as e:
        report.update(status='REFERENCE_STRUCTURE_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (job/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='REFERENCE_STRUCTURE_COMPLETE_NO_ADMISSION' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
