"""Bind existing non-admitted dev/validation metadata to exact candidate identities.
No pixels, no admission contract, no synthetic privacy approval, no holdout use."""
import collections,datetime as dt,hashlib,json,os,re,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='t02-candidate-evidence-binding-v1'
JOB=ROOT/TASK
SOURCE='Google Crowdsource Open Images Extended'
INPUTS={
 'remaining':('t02-automated-candidate-filter-v1/remaining_candidates.jsonl','b670350458e46e0bf5846274fc0573669fee4d1a39b2ed5d38702c01cc315462'),
 'galleries':('t02-automated-candidate-filter-v1/remaining_reference_galleries.jsonl','87206cfdd9503f3b222e58b0bfe9fc65b0a4c07eb95478bd8ef906bb690decf9'),
 'rights':('t02-corpus-admission-audit-v1/rights-privacy-review-candidates.jsonl','8719b02c46a4e00b17d86851bf2de3c951fc10a428836105ce45a1aa38541579'),
 'manifest':('archive-extract-v1/manifest.jsonl','39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d'),
 'decode':('archive-decode-v1/decoded.jsonl','18aa73e4638ff859a12d63912ea855d61dec171e324bf4b835eb296f2133d55d')
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def hexpin(x):return isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x) is not None
def records(key):
    rel,pin=INPUTS[key];p=ROOT/rel
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=64*1024**2,'INPUT_SCOPE')
    raw=p.read_bytes();need(len(raw)<=64*1024**2 and sha(raw)==pin,'INPUT_PIN')
    for line in raw.splitlines():
        need(len(line)<=1024**2,'ROW_BOUND');yield json.loads(line)
def identity(h,size,g,split):
    need(hexpin(h) and hexpin(g) and type(size) is int and 0<size<=128*1024**2 and split in ('dev','validation'),'IDENTITY_SCOPE')
    row=dict(id=h,sha256=h,bytes=size,kind='natural_photo',source=SOURCE,split=split,groups=[g])
    return row,sha(canon(row))
def reference_check(pos,neg,by,split):
    need(type(pos) is list and type(neg) is list and len(set(pos))==len(pos) and len(set(neg))==len(neg) and not set(pos)&set(neg),'LABEL_CONFLICT')
    need(all(h in by and by[h]['split']==split for h in pos+neg),'LABEL_SCOPE')
    pg={by[h]['group'] for h in pos};ng={by[h]['group'] for h in neg}
    need(not pg&ng,'GROUP_LABEL_CONFLICT')
    return len(pg),len(ng)
def run():
    by={};groups={};sizes={};decode={};rights={};references=collections.defaultdict(list)
    for x in records('remaining'):
        h=x['sha256'];g=x['group'];s=x['split']
        need(hexpin(h) and hexpin(g) and s in ('dev','validation') and h not in by and x['admitted'] is False and x['privacy_basis'] is None and x['status']=='LOWER_RISK_CANDIDATE_ONLY','CANDIDATE_SCOPE')
        need(groups.setdefault(g,s)==s,'GROUP_LEAKAGE');by[h]=x
    need(len(by)==14344 and len(groups)==14284,'CANDIDATE_COUNT')
    for x in records('manifest'):
        h=x['sha256']
        if h not in by:continue
        n=x['bytes'];need(type(n) is int and 0<n<=128*1024**2 and x['admitted'] is False,'SIZE_SCOPE')
        need(sizes.setdefault(h,n)==n,'SIZE_CONFLICT')
    for x in records('decode'):
        h=x['sha256']
        if h not in by:continue
        need(h not in decode and x['technical_state']=='DECODE_OK' and x['admitted'] is False,'DECODE_SCOPE')
        w=x['width'];hh=x['height'];need(type(w) is int and type(hh) is int and w>0 and hh>0,'DECODE_DIMENSIONS');decode[h]=(w,hh)
    for x in records('rights'):
        h=x['sha256']
        if h not in by:continue
        need(h not in rights and x['admitted'] is False and x['split']==by[h]['split'] and x['source']==SOURCE and x['rights_candidate']=='publisher_grant_candidate','RIGHTS_SCOPE')
        m=x['source_metadata']
        need(isinstance(m,list) and m and all(z['license_class'] in ('cc0','cc_by','cc_by_sa') and {'Author','License','OriginalURL'}<=set(z['metadata_present']) for z in m),'RIGHTS_METADATA')
        rights[h]=sorted({z['license_class'] for z in m})
    need(set(sizes)==set(decode)==set(rights)==set(by),'JOIN_COVERAGE')
    seen=set();assignments=0;counts={}
    for x in records('galleries'):
        c=x['concept_id'];s=x['split'];need(isinstance(c,str) and len(c)<=200 and s in ('dev','validation') and (c,s) not in seen and x['admitted'] is False,'REFERENCE_SCOPE')
        seen.add((c,s));p=x['positive'];n=x['negative'];pg,ng=reference_check(p,n,by,s)
        need(pg>=5 and ng>=5,'REFERENCE_GROUPS')
        counts[c+'_'+s]=dict(positive_groups=pg,negative_groups=ng)
        for k,hs in ((1,p),(0,n)):
            for h in hs:references[h].append([c,k])
            assignments+=len(hs)
    need(len(seen)==68 and assignments==4962,'REFERENCE_COUNTS')
    out=JOB/'candidate-evidence-ledger.jsonl'
    with out.open('xb') as f:
        for h,x in sorted(by.items()):
            row,key=identity(h,sizes[h],x['group'],x['split'])
            # Explicitly not an accepted producer receipt or frozen manifest.
            ledger=dict(identity=row,identity_sha256=key,source_evidence_pins={k:v[1] for k,v in INPUTS.items()},historical_decode_dimensions=decode[h],publisher_license_candidates=rights[h],provisional_reference_labels=sorted(references[h]),states=dict(rights='METADATA_CANDIDATE_ONLY',privacy='NO_POSITIVE_BASIS',decode='HISTORICAL_DECODE_METADATA_ONLY',reference='PROVISIONAL_LABELS' if references[h] else 'NO_TASK_LABEL',group_split='EXISTING_COMPONENT_DISJOINT_IN_DEVVAL_ONLY'),admitted=False)
            f.write(canon(ledger)+b'\n')
        f.flush();os.fsync(f.fileno())
    out.chmod(0o400)
    return dict(candidate_identities=len(by),existing_disjoint_components=len(groups),bound_historical_decode_rows=len(decode),bound_license_metadata_rows=len(rights),candidate_rows_with_reference_labels=sum(bool(references[h]) for h in by),reference_assignments=assignments,provisional_concepts=len(seen)//2,ledger_sha256=sha(out.read_bytes()),positive_privacy_basis_rows=0,admitted_images=0,actual_trusted_producer_contract=False,model_tests_authorized=False)
class Controls(unittest.TestCase):
    def test_identity(self):
        r,h=identity('a'*64,42,'b'*64,'dev');self.assertEqual(h,sha(canon(r)))
    def test_holdout(self):
        with self.assertRaises(ValueError):identity('a'*64,42,'b'*64,'holdout')
    def test_invalid_size(self):
        with self.assertRaises(ValueError):identity('a'*64,0,'b'*64,'dev')
    def test_labels(self):
        self.assertEqual(reference_check(['a'],['b'],{'a':dict(split='dev',group='1'),'b':dict(split='dev',group='2')},'dev'),(1,1))
    def test_conflict(self):
        with self.assertRaises(ValueError):reference_check(['a'],['b'],{'a':dict(split='dev',group='1'),'b':dict(split='dev',group='1')},'dev')
def publish(report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t02-candidate-evidence-binding-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='auto-filter-receipt-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t02-candidate-evidence-binding-v1.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private byte-bound candidate evidence inventory',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE');JOB.mkdir(mode=0o700)
    report=dict(schema='albumist-t02-candidate-evidence-binding-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),scope='Byte-bound join of pre-existing candidate metadata only. No current decode, new independent evidence, trusted admission contract, pixels or raw metadata publication.',manual_media_review=False,holdout_used=False,pixels_read=0,scientific_admission=False,admitted_images=0,model_tests_authorized=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==5,'CONTROLS');report['fixture_controls']=p.testsRun
        report.update(run(),status='CANDIDATE_EVIDENCE_BOUND_NO_ADMISSION')
    except Exception as e:
        report.update(status='CANDIDATE_EVIDENCE_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report['utc']=stamp()
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n')
    publish(report);return 0 if report['status']=='CANDIDATE_EVIDENCE_BOUND_NO_ADMISSION' else 75
if __name__=='__main__':sys.exit(main())
