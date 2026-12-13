"""Read-only local audit of the completed Mannheim quarantine and OCR runtime.
No inference, new data acquisition, admission, install, or resource change."""
import collections, datetime as dt, hashlib, json, os, re, shutil, subprocess
import sys, tempfile, unittest, xml.etree.ElementTree as ET
from pathlib import Path

TASK='t07-mannheim-reference-audit-v2'
ROOT=Path.home()/'.albumist-oci'
JOB=ROOT/'t07-mannheim-collection-v1'
PIN='1d1eac7020adbdc60e6e17962674004d6817f1ec4b75fabc922164d1adb69a7c'
OLD='1820_84_0220.jpg'
HEX=re.compile(r'[0-9a-f]{64}')
NAME=re.compile(r'[0-9]{4}_[0-9]+_[0-9]+\.jpg')


def need(ok,reason):
    if not ok: raise ValueError(reason)


def stamp(): return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(raw): return hashlib.sha256(raw).hexdigest()


def blob(raw): return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()


def checked(path,limit):
    need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,'FILE_SCOPE')
    return path


def filehash(path,limit):
    h=hashlib.sha256()
    with checked(path,limit).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def tag(e): return e.tag.rsplit('}',1)[-1]


def analyze(raw,name,width,height):
    need(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(),'XML_SCOPE')
    doc=ET.fromstring(raw)
    pages=[e for e in doc.iter() if tag(e)=='Page']
    need(len(pages)==1,'PAGE_COUNT')
    p=pages[0]
    need(p.attrib.get('imageFilename')==name and int(p.attrib['imageWidth'])==width and int(p.attrib['imageHeight'])==height,'PAGE_IDENTITY')
    c=collections.Counter()
    seen=set()
    for e in p.iter():
        kind=tag(e)
        if kind=='TextRegion': c['text_regions']+=1
        if kind!='TextLine': continue
        c['lines']+=1
        i=e.attrib.get('id')
        if not i or i in seen: c['missing_or_duplicate_ids']+=1
        if i:seen.add(i)
        coords=[x for x in e if tag(x)=='Coords']
        if len(coords)!=1: c['malformed_polygons']+=1
        else:
            try:
                pts=[tuple(map(int,x.split(','))) for x in coords[0].attrib['points'].split()]
                need(len(pts)>=3 and all(len(q)==2 for q in pts),'POLYGON')
                if any(x<0 or y<0 or x>=width or y>=height for x,y in pts):c['out_of_bounds_polygons']+=1
                if len(set(pts))<3 or sum(pts[j][0]*pts[(j+1)%len(pts)][1]-pts[(j+1)%len(pts)][0]*pts[j][1] for j in range(len(pts)))==0:c['zero_area_polygons']+=1
            except (ValueError,KeyError):c['malformed_polygons']+=1
        equiv=[x for x in e if tag(x)=='TextEquiv']
        vals=[x.text or '' for y in equiv for x in y if tag(x)=='Unicode']
        if len(vals)!=1:c['nonunique_or_missing_unicode']+=1
        elif not vals[0].strip():c['empty_unicode']+=1
        else:
            c['reference_characters']+=len(vals[0]);c['reference_words']+=len(vals[0].split())
    return c


def audit():
    raw=checked(JOB/'state.json',1024**2).read_bytes()
    need(sha(raw)==PIN,'CHECKPOINT_PIN')
    state=json.loads(raw)
    need(type(state) is dict and len(state)==101 and OLD in state,'CHECKPOINT_SCOPE')
    total=collections.Counter();flagged=0;issues=set();years=set()
    problem_keys=('missing_or_duplicate_ids','malformed_polygons','out_of_bounds_polygons','zero_area_polygons','nonunique_or_missing_unicode','empty_unicode')
    for name,row in sorted(state.items()):
        need(NAME.fullmatch(name) and type(row) is dict,'NAME_SCOPE')
        need(type(row.get('width')) is int and type(row.get('height')) is int and 0<row['width']*row['height']<=130_000_000,'PIXELS')
        need(type(row.get('bytes')) is int and type(row.get('reference_bytes')) is int and HEX.fullmatch(row['sha256']) and HEX.fullmatch(row['reference_sha256']),'ROW_SCHEMA')
        p=ROOT/'t07-mannheim-scan-v2'/name if name==OLD else JOB/'images'/name
        x=JOB/'references'/name.replace('.jpg','.xml')
        need(checked(p,64*1024**2).stat().st_size==row['bytes'] and filehash(p,64*1024**2)==row['sha256'],'SCAN_HASH')
        xr=checked(x,5*1024**2).read_bytes()
        need(len(xr)==row['reference_bytes'] and sha(xr)==row['reference_sha256'] and blob(xr)==row['reference_blob'],'REFERENCE_HASH')
        c=analyze(xr,name,row['width'],row['height'])
        if c['lines']==0 or any(c[k] for k in problem_keys):flagged+=1
        total.update(c);total['pages']+=1;total['image_bytes']+=row['bytes'];total['reference_bytes']+=row['reference_bytes']
        issues.add('_'.join(name.split('_')[:2]));years.add(name.split('_')[0])
    for k in problem_keys:total[k]+=0
    return dict(total,flagged_pages=flagged,filename_issue_groups=len(issues),filename_years=len(years),all_checkpoint_hashes_match=True)


def runtime():
    p=shutil.which('tesseract')
    if not p:return {'available':False}
    p=Path(p).resolve()
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    v=subprocess.run([str(p),'--version'],capture_output=True,timeout=10,env=e)
    a=subprocess.run([str(p),'--list-langs'],capture_output=True,timeout=10,env=e)
    need(len(v.stdout)<8192 and len(a.stdout)<8192,'RUNTIME_OUTPUT_BOUND')
    ver=re.search(rb'tesseract\s+([0-9][0-9A-Za-z.+~-]{0,40})',v.stdout)
    langs=[s for s in a.stdout.decode('utf-8',errors='replace').splitlines() if re.fullmatch(r'[A-Za-z0-9_/-]{1,60}',s)]
    wanted=['deu','deu_frak','frk','eng','script/Fraktur','script/Latin']
    found=[x for x in wanted if x in langs]
    models={}
    for lang in found:
        for folder in ('/usr/share/tesseract-ocr/5/tessdata','/usr/share/tessdata','/usr/local/share/tessdata'):
            x=Path(folder)/(lang+'.traineddata')
            if x.is_file() and not x.is_symlink():
                models[lang]=filehash(x,128*1024**2);break
    return dict(available=v.returncode==0 and a.returncode==0,version=ver.group(1).decode('ascii') if ver else None,binary_sha256=filehash(p,64*1024**2),listed_relevant_languages=found,standard_path_model_sha256=models,active_model_path_verified=False)


def publish(report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t07-mannheim-reference-audit-v2-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='mannheim-audit-receipt-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t07-mannheim-reference-audit-v2.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private Mannheim integrity and runtime evidence',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def fixture(points='0,0 5,0 5,5',text='abc',name='a.jpg'):
    return ('<PcGts><Page imageFilename="'+name+'" imageWidth="10" imageHeight="10"><TextRegion><TextLine id="l1"><Coords points="'+points+'"/><TextEquiv><Unicode>'+text+'</Unicode></TextEquiv></TextLine></TextRegion></Page></PcGts>').encode()


class Controls(unittest.TestCase):
    def test_valid(self):
        c=analyze(fixture(),'a.jpg',10,10);self.assertEqual((c['lines'],c['reference_characters'],c['malformed_polygons']), (1,3,0))
    def test_outside(self):self.assertEqual(analyze(fixture('0,0 10,0 5,5'),'a.jpg',10,10)['out_of_bounds_polygons'],1)
    def test_zero_area(self):self.assertEqual(analyze(fixture('0,0 1,1 2,2'),'a.jpg',10,10)['zero_area_polygons'],1)
    def test_empty(self):self.assertEqual(analyze(fixture(text=' '),'a.jpg',10,10)['empty_unicode'],1)
    def test_wrong_name(self):
        with self.assertRaisesRegex(ValueError,'PAGE_IDENTITY'):analyze(fixture(name='b.jpg'),'a.jpg',10,10)
    def test_doctype(self):
        with self.assertRaisesRegex(ValueError,'XML_SCOPE'):analyze(b'<!DOCTYPE x>'+fixture(),'a.jpg',10,10)
    def test_filehash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data'; raw=b'a'*(1024*1024+17); p.write_bytes(raw)
            self.assertEqual(filehash(p,len(raw)),sha(raw))
            with self.assertRaisesRegex(ValueError,'FILE_SCOPE'):filehash(p,len(raw)-1)
    def test_bad_polygon(self):self.assertEqual(analyze(fixture('0,0 bad 5,5'),'a.jpg',10,10)['malformed_polygons'],1)


def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    report=dict(schema='albumist-t07-mannheim-reference-audit-v2',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),collection_checkpoint_sha256=PIN,python_version=sys.version.split()[0],scientific_admission=False,admitted_images=0,holdout_used=False,ocr_inference_executed=False)
    stage='fixtures'
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==8,'FIXTURES')
        report['fixture_controls']=p.testsRun
        stage='audit';report['audit']=audit()
        stage='runtime';report['runtime']=runtime()
        report['status']='REFERENCE_AUDIT_COMPLETE'
    except Exception as e:
        report.update(status='AUDIT_BLOCKED',stage=stage,error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch(r'[A-Z_]{1,60}',str(e)):report['reason']=str(e)
    report['utc']=stamp();publish(report)
    return 0 if report['status']=='REFERENCE_AUDIT_COMPLETE' else 75


if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
