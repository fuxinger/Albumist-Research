"""Development-only paired routing evaluation using pinned actual OCR line metrics.
No new pixel access or inference. No scientific holdout or native performance claim."""
import collections, datetime as dt, fcntl, hashlib, json, math, os, random, re, shutil, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='t07-ocr-adaptive-recover-v2'
JOB=ROOT/TASK
OLD=ROOT/'t07-ocr-adaptive-cached-v1'
OLD_BLOB='1f58c2d053d1ca4962852b61013e36a9a8154ce3'
PRIOR=ROOT/'t07-mannheim-ocr-expansion-v1'
PINS={'selection.json':'134a8b2f94d69d83b30d28c05745951c9ce3683370b32564122bbe4a0c7bbb15','metrics.jsonl':'c2a075bc4f204c155b10730389fa908ba183628998d5e3907146fcb3dd322e64'}
ARMS=('frk_psm13','frk_psm7','deu_psm7')
BASE=ARMS[0]
FOLDS=5
METHODS=ARMS+('train_best_static','geometry_router','geometry_then_nonempty','frk7_then_nonempty','oracle_cer_lower_bound')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def read(p,pin):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=16*1024**2,'PIN_SCOPE')
    b=p.read_bytes();need(sha(b)==pin,'PIN_HASH');return b
def group(page):
    need(re.fullmatch(r'\d{4}_\d+_\d+\.jpg',page) is not None,'PAGE')
    return page.rsplit('_',1)[0]
def bucket(box):
    need(isinstance(box,list) and len(box)==4 and all(type(v) is int for v in box),'BOX')
    w=box[2]-box[0];h=box[3]-box[1];need(w>0 and h>0,'BOX_AREA')
    # Fixed geometric bins, not tuned using evaluation errors.
    a=0 if w<5*h else 1 if w<12*h else 2 if w<25*h else 3
    return (a,0 if h<40 else 1 if h<80 else 2)
def split(groups):
    ordered=sorted(set(groups),key=lambda g:sha(('albumist-ocr-route-v1:'+g).encode()))
    need(len(ordered)>=FOLDS,'GROUP_COUNT')
    return {g:i%FOLDS for i,g in enumerate(ordered)}
def sums(items):
    return {a:(sum(x['arms'][a]['char_errors'] for x in items),sum(x['arms'][a]['chars'] for x in items)) for a in ARMS}
def fit(train):
    need(bool(train),'TRAIN_EMPTY')
    totals=sums(train);rates={a:e/n for a,(e,n) in totals.items()}
    default=min(ARMS,key=lambda a:rates[a])
    bins=collections.defaultdict(list)
    for x in train:bins[x['bucket']].append(x)
    policy={}
    for b,rows in bins.items():
        local=sums(rows)
        # 2,000 reference-character equivalent shrinkage; fixed before execution.
        if len({x['group'] for x in rows})>=3:
            policy[b]=min(ARMS,key=lambda a:(local[a][0]+2000*rates[a])/(local[a][1]+2000))
    return default,policy
def decisions(x,default,policy):
    # Selection sees only the trained policy, geometry and observed empty/failure flags.
    # Reference error counts may be used in the explicitly labelled oracle lower bound only.
    a=policy.get(x['bucket'],default)
    def fallback(arm):
        if arm!=BASE and (x['arms'][arm]['empty'] or x['arms'][arm]['failures']):return BASE,(arm,BASE)
        return arm,(arm,)
    return {**{a:(a,(a,)) for a in ARMS},'train_best_static':(default,(default,)),
      'geometry_router':(a,(a,)),'geometry_then_nonempty':fallback(a),
      'frk7_then_nonempty':fallback('frk_psm7'),
      'oracle_cer_lower_bound':(min(ARMS,key=lambda a:x['arms'][a]['char_errors']),ARMS)}
def validate(selection,metrics):
    samples={}
    for x in selection:
        t=x['token'];need(re.fullmatch('[a-f0-9]{64}',t) and t not in samples,'SELECTION_TOKEN')
        need(sha((x['page']+'\0'+x['line_id']).encode())==t,'TOKEN_BIND')
        samples[t]=dict(token=t,page=x['page'],group=group(x['page']),bucket=bucket(x['box']),arms={})
    need(len(samples)==1552 and len({x['page'] for x in samples.values()})==97,'SELECTION_COUNT')
    need(len(metrics)==4656,'METRIC_COUNT')
    for m in metrics:
        x=samples[m['token']];a=m['arm']
        need(m['page']==x['page'] and a in ARMS and a not in x['arms'],'METRIC_JOIN')
        for k in ('chars','words','char_errors','word_errors','exact','empty','failures'):
            need(type(m[k]) is int and m[k]>=0,'METRIC_TYPE')
        need(m['chars']>0 and m['words']>0 and all(m[k] in (0,1) for k in ('exact','empty','failures')),'METRIC_RANGE')
        need(type(m['elapsed_ms']) in (int,float) and math.isfinite(m['elapsed_ms']) and m['elapsed_ms']>=0,'TIME_RANGE')
        x['arms'][a]=m
    out=list(samples.values())
    for x in out:
        need(set(x['arms'])==set(ARMS),'ARM_COVERAGE')
        need(len({(v['chars'],v['words']) for v in x['arms'].values()})==1,'DENOMINATOR')
    need(sums(out)=={'deu_psm7':(11049,51948),'frk_psm7':(10009,51948),'frk_psm13':(7451,51948)},'BASELINE_PARITY')
    return out
def add(c,m,ran):
    for k in ('chars','words','char_errors','word_errors','exact','empty','failures'):c[k]+=m[k]
    c['lines']+=1;c['arm_calls']+=len(ran);c['cached_arm_ms']+=sum(z['elapsed_ms'] for z in ran)
def summarize(c):
    return dict(c,cer=c['char_errors']/c['chars'],wer=c['word_errors']/c['words'],mean_cached_arm_ms=c['cached_arm_ms']/c['lines'],mean_arm_calls=c['arm_calls']/c['lines'])
def ci(groups,method):
    # Paired issue-group resampling, conditional on fitted out-of-fold decisions.
    # Descriptive development uncertainty, not a population confidence guarantee.
    keys=sorted(groups);r=random.Random(20261213);values=[]
    for _ in range(1000):
        chosen=[groups[r.choice(keys)] for _ in keys]
        den=sum(x[BASE]['chars'] for x in chosen)
        values.append(sum(x[method]['char_errors']-x[BASE]['char_errors'] for x in chosen)/den)
    values.sort()
    return [values[25],values[974]]
def evaluate(items):
    assignment=split(x['group'] for x in items)
    totals={a:collections.Counter() for a in METHODS}
    groups=collections.defaultdict(lambda:{a:collections.Counter() for a in METHODS})
    routing=collections.defaultdict(collections.Counter);folds=[];local=[]
    for k in range(FOLDS):
        train=[x for x in items if assignment[x['group']]!=k]
        test=[x for x in items if assignment[x['group']]==k]
        need(not {x['group'] for x in train}&{x['group'] for x in test},'FOLD_LEAKAGE')
        default,policy=fit(train)
        counts={a:collections.Counter() for a in METHODS}
        for x in test:
            choices=decisions(x,default,policy)
            local.append(dict(token=x['token'],fold=k,group=x['group'],choices={a:b[0] for a,b in choices.items()}))
            for method,(a,ran) in choices.items():
                m=x['arms'][a];calls=[x['arms'][i] for i in ran]
                for c in (totals[method],groups[x['group']][method],counts[method]):add(c,m,calls)
                routing[method][a]+=1
        folds.append(dict(fold=k,training_groups=len({x['group'] for x in train}),evaluation_groups=len({x['group'] for x in test}),training_lines=len(train),evaluation_lines=len(test),default=default,geometry_bins=len(policy),metrics={a:summarize(c) for a,c in counts.items()}))
    need(len(local)==len(items) and len({x['token'] for x in local})==len(items),'FOLD_COVERAGE')
    need(all(c['lines']==len(items) and c['chars']==51948 for c in totals.values()),'PAIRED_TOTAL')
    report=dict(metrics={a:summarize(c) for a,c in totals.items()},issue_groups=len(groups),folds=folds,route_counts={a:dict(v) for a,v in routing.items()},paired_group_bootstrap_delta_cer={a:ci(groups,a) for a in METHODS if a!=BASE})
    return report,local
class Controls(unittest.TestCase):
    def item(self,g='a',errors=(3,1,2),empty=False):
        return dict(group=g,bucket=(0,0),arms={a:dict(char_errors=e,chars=10,empty=int(empty and a=='frk_psm7'),failures=0) for a,e in zip(ARMS,errors)})
    def test_group(self):self.assertEqual(group('1820_84_0220.jpg'),'1820_84')
    def test_split(self):
        gs=['g'+str(i) for i in range(20)];self.assertEqual(split(gs),split(list(reversed(gs))));self.assertEqual(set(split(gs).values()),set(range(5)))
    def test_bins(self):
        self.assertEqual(bucket([0,0,20,20]),(0,0));self.assertEqual(bucket([0,0,600,40]),(2,1))
    def test_fit(self):
        d,p=fit([self.item(g) for g in ('a','b','c')]);self.assertEqual(d,'frk_psm7');self.assertEqual(p[(0,0)],d)
    def test_no_eval_errors_in_router(self):
        a=self.item(errors=(9,1,0));b=self.item(errors=(0,9,1))
        x=decisions(a,BASE,{(0,0):'frk_psm7'});y=decisions(b,BASE,{(0,0):'frk_psm7'})
        self.assertEqual({k:v for k,v in x.items() if not k.startswith('oracle')},{k:v for k,v in y.items() if not k.startswith('oracle')})
    def test_fallback(self):
        x=decisions(self.item(empty=True),BASE,{(0,0):'frk_psm7'})
        self.assertEqual(x['geometry_then_nonempty'],(BASE,('frk_psm7',BASE)))
    def test_unknown_bucket(self):
        self.assertEqual(decisions(self.item(),BASE,{})['geometry_router'],(BASE,(BASE,)))
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='ocr-router-report-',dir=str(ROOT)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/('oracle-'+TASK+'.json')
        with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private cached OCR routing development aggregate',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
def bounded(p):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=16*1024**2,'RECOVERY_SCOPE')
    return p.read_bytes()
def recover(items):
    # Revalidate every stored decision by replaying the lightweight policy,
    # including aggregates/intervals. Never re-run OCR.
    saved_raw=bounded(OLD/'status.json')
    saved=json.loads(saved_raw)
    need(saved['source_blob']==OLD_BLOB and saved['input_sha256']==PINS,'OLD_SOURCE')
    need(saved['status']=='ADAPTIVE_CACHED_DEVELOPMENT_COMPLETE' and saved['fixture_controls']==7,'OLD_COMPLETE')
    need(saved['new_inferences']==0 and saved['pixels_read']==0 and saved['holdout_used'] is False,'OLD_BOUNDARY')
    decisions_raw=bounded(OLD/'decisions.json')
    need(sha(decisions_raw)==saved['local_decisions_sha256'],'OLD_DECISIONS_HASH')
    result,local=evaluate(items)
    need(json.loads(decisions_raw)==local,'DECISION_PARITY')
    need(all(saved[k]==v for k,v in result.items()),'RESULT_PARITY')
    return result,local,sha(saved_raw),sha(decisions_raw)
def main():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    JOB.mkdir(mode=0o700);start=time.monotonic()
    report=dict(schema='albumist-t07-ocr-adaptive-recover-v2',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),previous_source_blob=OLD_BLOB,input_sha256=PINS,manual_media_review=False,holdout_used=False,scientific_admission=False,admitted_images=0,new_inferences=0,pixels_read=0,cached_input_inferences=4656,scope='Retrospective development-only issue-group cross-validation on previously scored public-document lines. Recovery of local v1 result with exact deterministic parity; no independent holdout, native latency, deployed hybrid or new OCR execution. Oracle bound not deployable. Synchronous private task runner owns telemetry lock; publisher must not reacquire it.')
    try:
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==7,'CONTROLS');report['fixture_controls']=p.testsRun
        selection=json.loads(read(PRIOR/'selection.json',PINS['selection.json']))
        metrics=[json.loads(line) for line in read(PRIOR/'metrics.jsonl',PINS['metrics.jsonl']).splitlines()]
        items=validate(selection,metrics)
        result,local,old_sha,old_decisions=recover(items)
        report.update(result,lines=len(items),pages=len({x['page'] for x in items}),status='ADAPTIVE_CACHED_RECOVERY_COMPLETE',recovered_status_sha256=old_sha,recovered_decisions_sha256=old_decisions,exact_replay_parity=True)
    except Exception as e:
        report.update(status='ADAPTIVE_CACHED_RECOVERY_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    # Runner already holds telemetry.lock throughout synchronous invocation.
    publish(report);return 0 if report['status']=='ADAPTIVE_CACHED_RECOVERY_COMPLETE' else 75
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:unittest.main(argv=[sys.argv[0]])
    else:need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
