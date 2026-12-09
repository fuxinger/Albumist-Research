import json,random,pathlib,sys,subprocess,collections
P=pathlib.Path(__file__).parent
families=['equal','weak','strong','named','assigned','rejected','restricted','reserved'];splits={'dev':(73101,20),'val':(73102,20),'test':(73103,60),'stress':(73104,60)}
rows=[];meta=[]
for split,(seed,n) in splits.items():
 rng=random.Random(seed)
 for family in families:
  for g in range(n):
   group=f'{split}:{family}:{g}'; m=rng.randrange(8,17); target=rng.randrange(2)
   # Common m items plus private contiguous sides. All candidate albums are strict subsets.
   if family=='equal': sizes=[m+rng.randrange(2,m+1)]*2
   elif family in ['weak','strong']:
    near=m+rng.randrange(2,5); delta=rng.randrange(1,4) if family=='weak' else rng.randrange(max(4,m//2),m+1)
    far=min(4*m,near+delta); sizes=[0,0]; informative=target
    if split=='stress' and rng.random()<(.35 if family=='weak' else .25): informative=1-target
    elif split!='stress' and rng.random()<(.08 if family=='weak' else .015): informative=1-target
    sizes[informative]=near;sizes[1-informative]=far
   else:
    sizes=[m+rng.randrange(2,m+1),m+rng.randrange(2,m+1)]
   a=list(map(str,range(100,100+m))); pp=[list(map(str,range(100-(sizes[0]-m),100+m))),list(map(str,range(100,100+sizes[1])))]; names=['Alpha period','Beta interval']; albumName=names[target] if family=='named' else 'Collected memories'
   truth=[0,1] if family=='equal' else [None] if family in ['restricted','reserved'] else [target]
   for swap in [0,1]:
    perm=[swap,1-swap] # physical proposal index per encoded ID
    inv={p:i for i,p in enumerate(perm)}
    # preserve physical order while renaming ids; isolate ID labels from input order
    r=dict(id=len(rows),proposals=[pp[p] for p in perm],albums=[a],order=[inv[0],inv[1]],names=[names[p] for p in perm],albumNames=[albumName],restricted=[0] if family=='restricted' else [],rejected=[[inv[1-target],0]] if family=='rejected' else [],assignment=inv[target] if family=='assigned' else None,reserved=family=='reserved')
    rows.append(r);meta.append(dict(id=r['id'],group=group,split=split,family=family,perm=perm,swap=swap,truth=truth))
(P/'cases.json').write_text(json.dumps(rows,separators=(',',':')));(P/'meta.json').write_text(json.dumps(meta,separators=(',',':')))
data={}
for arm,exe in zip(['original','z6'],sys.argv[1:]):
 out=subprocess.run([exe],input=json.dumps(rows).encode(),capture_output=True,check=True).stdout;(P/f'{arm}.json').write_bytes(out);data[arm]=json.loads(out)
 assert len(data[arm])==len(rows) and all(r['id']==i for i,r in enumerate(data[arm]))
def ext(i,arm):
 res=data[arm][i]['results']; e=[int(x['proposal'][1:]) for x in res if x['status']=='extendable' and x.get('best')=='a0'];assert len(e)<=1;return meta[i]['perm'][e[0]] if e else None
def gap(i):
 r=rows[i];a=set(r['albums'][0]);p=[set(x) for x in r['proposals']];j=[len(a&x)/len(a|x) for x in p];return abs(j[0]-j[1])
amb={'equal','weak','strong'};thresholds=[0,.025,.05,.1,.15,.2,.3,1.01]
def shadow(i,threshold):
 e=ext(i,'z6');return None if meta[i]['family'] in amb and (gap(i)==0 or gap(i)<threshold) else e
def score(indices,method):
 c=collections.Counter()
 for i in indices:
  e=method(i)
  for t in meta[i]['truth']:
   c['rows']+=1
   if e is None: c['correct_hold' if t is None else 'abstain']+=1
   else: c['correct' if e==t else 'wrong']+=1
 return {k:c[k] for k in ['rows','correct','wrong','abstain','correct_hold']}
fit=[];ids=[i for i,m in enumerate(meta) if m['split']=='dev' and m['swap']==0 and m['family'] in amb]
for t in thresholds:
 c=score(ids,lambda i:shadow(i,t));a=c['correct']+c['wrong'];fit.append(dict(threshold=t,**c,accepted=a,error=c['wrong']/a if a else None))
feasible=[x for x in fit if x['accepted'] and x['error']<=.05];chosen=max(feasible,key=lambda x:(x['accepted'],-x['threshold']))['threshold'] if feasible else 1.01
methods={'original':lambda i:ext(i,'original'),'z6':lambda i:ext(i,'z6'),'shadow':lambda i:shadow(i,chosen)}
summary={'fit':fit,'threshold':chosen,'groups':len(meta)//2,'actual_calls':len(meta)*2,'splits':{}}
for split in splits:
 d={};summary['splits'][split]=d
 for family in ['all','nonexplicit']+families:
  ids=[i for i,m in enumerate(meta) if m['split']==split and m['swap']==0 and (family=='all' or family=='nonexplicit' and m['family'] in amb or m['family']==family)]
  d[family]={arm:{**score(ids,func),'id_changes':sum(func(i)!=func(i+1) for i in ids),'groups':len(ids)} for arm,func in methods.items()}
(P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
