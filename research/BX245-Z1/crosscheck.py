import json,sys,hashlib,statistics
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads(p.read_text());rows=r['rows'];crops=r['crops'];assert len(rows)==72 and len(crops)==24
assert len({(x['name'],x['kind'],x['amount']) for x in rows})==72
assert len({x['sha256'] for x in r['manifest']})==12
for k,arm in r['summary'].items():
 rr=[x for x in rows if k=='all' or x['kind']==k]
 for method,v in arm.items():
  diffs=[x['pair'][1]['scores'][method]-x['pair'][0]['scores'][method] for x in rr];correct=sum(x>1e-8 for x in diffs);wrong=sum(x< -1e-8 for x in diffs);assert v==dict(correct=correct,wrong=wrong,tie=len(rr)-correct-wrong)
# Independent polygon/interval formula and candidate selection check.
for c in crops:
 a,b,d,e=c['target']; targetarea=(d-a)*(e-b)
 for q in c['candidates']:
  x,y,X,Y=q['box']; iw=max(0,min(X,d)-max(x,a));ih=max(0,min(Y,e)-max(y,b));assert abs(q['coverage']-iw*ih/targetarea)<1e-12
 assert abs(c['max_coverage']-max(q['coverage'] for q in c['candidates']))<1e-12
 for m,i in c['choices'].items():assert i==max(range(len(c['candidates'])),key=lambda i:c['candidates'][i]['scores'][m])
for m,v in r['cropstats'].items():
 c=[x['candidates'][x['choices'][m]]['coverage'] for x in crops];reg=[x['max_coverage']-v0 for x,v0 in zip(crops,c)]
 assert abs(statistics.mean(c)-v['mean_coverage'])<1e-12 and abs(statistics.mean(reg)-v['mean_regret'])<1e-12 and min(c)==v['worst_coverage'] and sum(abs(x)<1e-8 for x in reg)==v['at_optimum']
# Counterfactual intent: the very same two candidate files with a different designated ROI reverses the oracle.
# This is a logical task ambiguity test, not a new human preference rating or pixel inference.
ambig={m:{'original':v['correct'],'reversed':v['wrong'],'ties':v['tie']} for m,v in r['summary']['all'].items()}
out={'status':'PASS','input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pair_rows':len(rows),'crop_cases':len(crops),'crop_candidates':sum(len(x['candidates']) for x in crops),'score_comparisons':len(rows)*len(r['summary']['all']),'intent_reversal':ambig,'impossible_full_target_crop_cases':sum(x['max_coverage']<1-1e-8 for x in crops),'rmse_focal_higher':{k:sum(x['pair'][0]['rmse']>x['pair'][1]['rmse'] for x in rows if x['kind']==k) for k in ('blur','noise','exposure')}}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
