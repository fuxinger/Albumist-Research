"""Automated exclusion and task-reference support on existing pinned real-photo metadata.
No pixel access, manual review, holdout scoring, privacy clearance or admission."""
import collections, datetime as dt, hashlib, json, os, re, shutil, sys, tempfile, unittest
from pathlib import Path
TASK='t02-automated-candidate-filter-v1'
ROOT=Path.home()/'.albumist-oci'
JOB=ROOT/TASK
INPUTS={
 'retained':('t03-cross-split-review-v1/retained-devval-candidates.jsonl','a68e75edcd17d6800c6f25ed6be8bdccf1edc8963b11743beb510197498526db'),
 'privacy':('t02-corpus-admission-audit-v1/rights-privacy-review-candidates.jsonl','8719b02c46a4e00b17d86851bf2de3c951fc10a428836105ce45a1aa38541579'),
 'refs':('t03-cross-split-review-v1/retained-devval-reference-candidates.jsonl','76a90bf300c9ee2377d2510f5da7aefcba773b9fe9094dff8db23695fc7a84c2')}
HEX=re.compile('[a-f0-9]{64}')
SPLITS=('dev','validation')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
def pinned(rel,pin):
    p=ROOT/rel
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=64*1024**2,'INPUT_SCOPE')
    raw=p.read_bytes();need(sha(raw)==pin,'INPUT_PIN')
    return raw
def rows(raw):
    for line in raw.splitlines():
        need(len(line)<=1024**2,'ROW_BOUND')
        yield json.loads(line)
def risk(x):
    reasons=set()
    if x['rights_candidate']!='publisher_grant_candidate':reasons.add('rights_candidate_missing')
    m=x['source_metadata']
    if not isinstance(m,list) or not m or any(y.get('license_class') not in ('cc0','cc_by','cc_by_sa') or not {'Author','License','OriginalURL'}<=set(y.get('metadata_present',[])) for y in m):
        reasons.add('license_or_attribution_gap')
    flags=x['devval_label_flags'];meta=x['metadata_flags']
    need(isinstance(flags,list) and isinstance(meta,list),'FLAG_SCHEMA')
    reasons.update('label_'+k for k in flags)
    reasons.update('metadata_'+k for k in meta)
    return reasons
def filter_groups(retained,privacy):
    by={};bad=collections.defaultdict(set);direct={}
    for h,x in retained.items():
        p=privacy[h];need(p['split']==x['proposed_split'] and p['admitted'] is False,'JOIN_SCOPE')
        need(p['source']=='Google Crowdsource Open Images Extended','SOURCE_SCOPE')
        direct[h]=risk(p);bad[x['group']].update(direct[h]);by[h]=x
    out={};excluded={}
    for h,x in by.items():
        reasons=bad[x['group']]
        if reasons:excluded[h]=dict(direct=bool(direct[h]),reasons=sorted(reasons))
        else:out[h]=x
    return out,excluded
def gallery_support(records,retained,eligible):
    seen=set();concepts=collections.defaultdict(dict)
    for x in records:
        s=x['split'];c=x['concept_id'];need(s in SPLITS and (c,s) not in seen,'GALLERY_SCOPE');seen.add((c,s))
        need(x['admitted'] is False,'GALLERY_ADMISSION')
        pos=x['positive'];neg=x['negative']
        need(len(pos)==len(set(pos)) and len(neg)==len(set(neg)) and not set(pos)&set(neg),'LABEL_CONFLICT')
        need(all(h in retained and retained[h]['proposed_split']==s for h in pos+neg),'GALLERY_JOIN')
        p=[h for h in pos if h in eligible];n=[h for h in neg if h in eligible]
        pg={eligible[h]['group'] for h in p};ng={eligible[h]['group'] for h in n}
        need(not pg&ng,'GROUP_LABEL_CONFLICT')
        concepts[c][s]=dict(positive=p,negative=n,positive_groups=len(pg),negative_groups=len(ng))
    supported={c:v for c,v in concepts.items() if set(v)==set(SPLITS) and all(min(z['positive_groups'],z['negative_groups'])>=5 for z in v.values())}
    return concepts,supported
def write(name,items):
    path=JOB/name
    with path.open('xb') as f:
        for x in items:f.write((json.dumps(x,sort_keys=True,allow_nan=False)+'\n').encode())
        f.flush();os.fsync(f.fileno())
    path.chmod(0o400)
    return sha(path.read_bytes())
class Controls(unittest.TestCase):
    def item(self,flags=()):
        return dict(split='dev',admitted=False,source='Google Crowdsource Open Images Extended',rights_candidate='publisher_grant_candidate',source_metadata=[dict(license_class='cc_by',metadata_present=['Author','License','OriginalURL'])],devval_label_flags=list(flags),metadata_flags=[])
    def test_group_exclusion(self):
        r={h:dict(proposed_split='dev',group=g) for h,g in [('a','x'),('b','x'),('c','y')]}
        p={h:self.item(['person'] if h=='a' else []) for h in r}
        e,b=filter_groups(r,p);self.assertEqual(set(e),{'c'});self.assertEqual(set(b),{'a','b'});self.assertFalse(b['b']['direct'])
    def test_attribution(self):
        x=self.item();x['source_metadata'][0]['metadata_present']=['License']
        self.assertIn('license_or_attribution_gap',risk(x))
    def test_license(self):
        x=self.item();x['source_metadata'][0]['license_class']='other'
        self.assertIn('license_or_attribution_gap',risk(x))
    def test_metadata(self):
        x=self.item();x['metadata_flags']=['gps_ifd']
        self.assertIn('metadata_gps_ifd',risk(x))
    def test_unflagged_not_clearance(self):
        self.assertEqual(risk(self.item()),set())
    def test_gallery_threshold(self):
        r={};a=[]
        for s in SPLITS:
            p=[s+'p'+str(i) for i in range(5)];n=[s+'n'+str(i) for i in range(5)]
            for h in p+n:r[h]=dict(proposed_split=s,group=h)
            a.append(dict(split=s,concept_id='c',admitted=False,positive=p,negative=n))
        self.assertEqual(set(gallery_support(a,r,r)[1]),{'c'})
        e=dict(r);e.pop('devp0');self.assertEqual(gallery_support(a,r,e)[1],{})
def run():
    data={k:pinned(*v) for k,v in INPUTS.items()}
    retained={};groups={}
    for x in rows(data['retained']):
        h=x['sha256'];s=x['proposed_split'];g=x['group']
        need(HEX.fullmatch(h) and HEX.fullmatch(g) and h not in retained and s in SPLITS and x['original_split']==s and x['admitted'] is False,'RETAINED_SCOPE')
        need(groups.setdefault(g,s)==s,'GROUP_SPLIT')
        retained[h]=x
    need(len(retained)==21828 and collections.Counter(x['proposed_split'] for x in retained.values())=={'dev':15594,'validation':6234},'RETAINED_COUNT')
    privacy={}
    for x in rows(data['privacy']):
        h=x['sha256']
        if h not in retained:continue
        need(h not in privacy,'DUPLICATE_PRIVACY');privacy[h]=x
    need(set(privacy)==set(retained),'PRIVACY_COVERAGE')
    eligible,excluded=filter_groups(retained,privacy)
    concepts,supported=gallery_support(rows(data['refs']),retained,eligible)
    need(len(concepts)==60,'CONCEPT_COUNT')
    counts=collections.Counter();reason=collections.Counter();split=collections.Counter()
    for h,v in excluded.items():
        counts['direct_excluded' if v['direct'] else 'group_propagated_excluded']+=1
        reason.update(v['reasons']);split[retained[h]['proposed_split']]+=1
    ecounts=collections.Counter(x['proposed_split'] for x in eligible.values())
    labelcounts=collections.Counter()
    for v in supported.values():
        for s,z in v.items():
            for polarity in ('positive','negative'):labelcounts[s+'_'+polarity]+=len(z[polarity])
    pins={}
    pins['remaining_candidates.jsonl']=write('remaining_candidates.jsonl',(
      dict(sha256=h,group=x['group'],split=x['proposed_split'],status='LOWER_RISK_CANDIDATE_ONLY',privacy_basis=None,admitted=False) for h,x in sorted(eligible.items())))
    pins['automatic_exclusions.jsonl']=write('automatic_exclusions.jsonl',(
      dict(sha256=h,split=retained[h]['proposed_split'],**v) for h,v in sorted(excluded.items())))
    pins['remaining_reference_galleries.jsonl']=write('remaining_reference_galleries.jsonl',(
      dict(concept_id=c,split=s,**z,admitted=False) for c,v in sorted(supported.items()) for s,z in sorted(v.items())))
    return dict(status='AUTOMATED_CANDIDATE_FILTER_COMPLETE',candidate_rows=len(retained),excluded_rows=len(excluded),remaining_rows=len(eligible),exclusion_counts=dict(counts),excluded_by_split=dict(split),remaining_by_split=dict(ecounts),exclusion_reason_counts=dict(reason),remaining_groups=len({x['group'] for x in eligible.values()}),original_concepts=len(concepts),remaining_supported_concepts=len(supported),remaining_reference_assignments=dict(labelcounts),local_output_sha256=pins)
def publish(report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-t02-automated-candidate-filter-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='auto-filter-receipt-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-t02-automated-candidate-filter-v1.json'
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private automated candidate filter aggregate',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077)
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    JOB.mkdir(mode=0o700)
    report=dict(schema='albumist-t02-automated-candidate-filter-v1',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),manual_media_review=False,holdout_used=False,pixels_read=0,privacy_approved_rows=0,admitted_images=0,model_tests_authorized=False,scientific_admission=False)
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==6,'FIXTURES');report['fixture_controls']=p.testsRun
        report.update(run())
    except Exception as e:
        report.update(status='AUTOMATED_CANDIDATE_FILTER_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp())
    (JOB/'status.json').write_text(json.dumps(report,sort_keys=True)+'\n')
    publish(report)
    return 0 if report['status']=='AUTOMATED_CANDIDATE_FILTER_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
