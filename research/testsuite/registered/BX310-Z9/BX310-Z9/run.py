import random,json,pathlib,subprocess,sys,collections
P=pathlib.Path(__file__).parent;rng=random.Random(93101);rows=[]
families=['neutral','ignored','excluded','neverTarget','neverSource','selectedExclusion','rejected','deleted','missingTarget','restrictedTarget','missingSource','restrictedSource']
for f in families:
 for seed in range(16):
  # Same source and target memberships, and a distinct proposal-only set per paired test.
  a=list(map(str,range(0,10+rng.randrange(6))));b=list(map(str,range(9,25+rng.randrange(6))));t=list(map(str,range(0,5+rng.randrange(4))));extra=list(map(str,range(40,48+rng.randrange(4))));union=sorted(set(a+b+extra));outside=sorted(set(a+b)-set(t));
  for target_kind in ['existing','new']:
   if target_kind=='new' and f in ['missingTarget','restrictedTarget','neverTarget']:continue
   target='t' if target_kind=='existing' else None; albums={'a':a,'b':b,'t':t}; restricted=[];sourceIDs=['a','b'];ignored=[];blocked=[];neverTarget=[];neverSource=[];excluded=[]
   selected=rng.sample(outside,2); # specifically present in sources and absent from target
   if f=='ignored':ignored=selected
   elif f=='excluded':blocked=selected
   elif f=='neverTarget':neverTarget=selected
   elif f=='neverSource':neverSource=selected
   elif f=='selectedExclusion':excluded=selected
   elif f=='missingTarget':del albums['t']
   elif f=='restrictedTarget':restricted=['t']
   elif f=='missingSource':del albums['b']
   elif f=='restrictedSource':restricted=['b']
   shared=dict(family=f,seed=seed,targetKind=target_kind,excluded=excluded,target=target,sourceIDs=sourceIDs,albums=albums,restricted=restricted,ignored=ignored,blocked=blocked,neverTarget=neverTarget,neverSource=neverSource,rejected=f=='rejected',deleted=f=='deleted')
   for mode in ['merge','control']:
    # Control has same potential union as proposal, unlike merge where source membership is included independently.
    rows.append(dict(id=len(rows),mode=mode,proposal=extra if mode=='merge' else union,**shared))
(P/'cases.json').write_text(json.dumps(rows,separators=(',',':')));data={}
for arm,exe in zip(['original','strict'],sys.argv[1:]):
 cp=subprocess.run([exe],input=json.dumps(rows).encode(),capture_output=True,check=True);(P/f'{arm}.json').write_bytes(cp.stdout);data[arm]=json.loads(cp.stdout);assert len(data[arm])==len(rows)
summary={}
for f in families:
 summary[f]={}
 for kind in ['existing','new']:
  ii=[i for i,r in enumerate(rows) if r['family']==f and r['targetKind']==kind and r['mode']=='merge'];
  if not ii:continue
  result={}
  for arm,d in data.items():
   z=collections.Counter()
   for i in ii:
    r=rows[i];a=d[i];c=d[i+1];forbidden=set(r['excluded']+r['ignored']+r['blocked']+r['neverSource']+r['neverTarget']);z['cases']+=1;z['blocking']+=a['blocked'];z['creations']+=a['creates'];z['forbidden_adds']+=len(forbidden&set(a['adds']));z['forbidden_wishes']+=len(forbidden&set(a['wishes']));z['cases_with_forbidden_adds']+=bool(forbidden&set(a['adds']));z['control_forbidden_adds']+=len(forbidden&set(c['adds']));z['adds']+=len(a['adds']);z['deletes']+=a['deletes'];z['removes']+=a['removes'];z['blocked_with_steps']+=bool(a['blocked'] and a['operations'])
   result[arm]=dict(z)
  summary[f][kind]=result
(P/'summary.json').write_text(json.dumps(summary,indent=2));print('Inputs',len(rows),'actual calls',len(rows)*2);print(json.dumps(summary,indent=2))
