import random,json,pathlib,subprocess,sys,collections
P=pathlib.Path(__file__).parent;rng=random.Random(93102);rows=[]
for f in ['neutral','ignored','excluded','neverTarget']:
 for seed in range(16):
  a=set(map(str,range(0,30+rng.randrange(10))));b=set(map(str,range(20,45+rng.randrange(5))));assert len(a)>len(b);sel=rng.sample(sorted(b-a),2)
  rows.append(dict(id=len(rows),family=f,seed=seed,caller=True,mode='merge',proposal=[],excluded=[],target='a',sourceIDs=['a','b'],albums={'a':sorted(a),'b':sorted(b)},restricted=[],ignored=sel if f=='ignored' else [],blocked=sel if f=='excluded' else [],neverTarget=sel if f=='neverTarget' else [],neverSource=[],rejected=False,deleted=False))
(P/'caller_cases.json').write_text(json.dumps(rows,separators=(',',':')));summary={}
for arm,exe in zip(['original','strict'],sys.argv[1:]):
 out=subprocess.run([exe],input=json.dumps(rows).encode(),capture_output=True,check=True).stdout;(P/f'caller_{arm}.json').write_bytes(out);data=json.loads(out);assert len(data)==len(rows);summary[arm]={}
 for r,z in zip(rows,data):
  d=summary[arm].setdefault(r['family'],{'cases':0,'adds':0,'forbidden_adds':0,'cases_with_forbidden_adds':0,'blocked':0});f=set(r['ignored']+r['blocked']+r['neverTarget']);d['cases']+=1;d['adds']+=len(z['adds']);d['forbidden_adds']+=len(f&set(z['adds']));d['cases_with_forbidden_adds']+=bool(f&set(z['adds']));d['blocked']+=z['blocked']
(P/'caller_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
