import json,pathlib,subprocess,sys,random,statistics,itertools,collections
P=pathlib.Path(__file__).parent;old=json.loads((P/'regression_cases.json').read_text());new=[];rng=random.Random(61001)
# New disjoint and overlapping intervals with independent seeds; full permutations of 4 proposals.
for f in ['disjoint','overlap']:
 for seed in range(32):
  w=rng.randint(8,22);starts=[i*(w+2 if f=='disjoint' else max(2,w//3)) for i in range(4)];pp=[list(map(str,range(a,a+w))) for a in starts];aa=[rng.sample(x,rng.randint(3,len(x))) for x in pp[:3]];aa.append(rng.sample(sorted(set().union(*map(set,pp))),rng.randint(3,w)));names=[f'Period {i}' for i in range(4)];an=[f'Album {i}' for i in range(4)]
  if seed%5==0:an[0]=names[0]
  for order in itertools.permutations(range(4)):new.append(dict(id=len(new),family=f,seed=seed,proposals=pp,albums=aa,order=order,names=names,albumNames=an,restricted=[3] if seed%7==0 else [],rejected=[[0,0]] if seed%11==0 else []))
large=[]
for p,n,a in [(24,2000,6),(48,6000,12),(96,12000,24)]:
 for f in ['disjoint','overlap']:
  for seed in range(3):
   r=random.Random(62000+p*10+seed);step=n//p;w=step if f=='disjoint' else step*4;pp=[list(map(str,range(i*step,min(n,i*step+w)))) for i in range(p)];aa=[]
   for j in range(a):
    target=pp[j*(p//a)];sel=r.sample(target,max(3,len(target)//2));aa.append(sel)
   # Repeat same workload three times, with separate IDs; runner measures matching only.
   for rep in range(3):large.append(dict(id=len(large),family=f,seed=seed,rep=rep,scale=p,proposals=pp,albums=aa,order=list(range(p)),names=[f'Period {i}' for i in range(p)],albumNames=[f'Album {j}' for j in range(a)],restricted=[],rejected=[]))
for label,rows in [('regression',old),('new',new),('large',large)]:
 (P/f'{label}_cases.json').write_text(json.dumps(rows,separators=(',',':')));data={}
 for arm,exe in zip(['original','fast','slow'],sys.argv[1:]):
  cp=subprocess.run([exe],input=json.dumps(rows).encode(),capture_output=True,check=True);(P/f'{label}_{arm}.json').write_bytes(cp.stdout);data[arm]=json.loads(cp.stdout)
 for v in data.values():assert len(v)==len(rows)
 # Only compare recorded functional fields, timing/counters excluded.
 eq=sum(x['results']==y['results'] for x,y in zip(data['fast'],data['slow']));dis=sum(x['results']==y['results'] for x,y in zip(data['fast'],data['original']) if rows[x['id']]['family']=='disjoint');nd=sum(r['family']=='disjoint' for r in rows)
 summary=dict(rows=len(rows),fast_slow_equal=eq,original_fast_disjoint_equal=dis,disjoint=nd,scales={});assert eq==len(rows) and dis==nd
 if label=='large':
  for scale in [24,48,96]:
   for f in ['disjoint','overlap']:
    ids=[r['id'] for r in rows if r['scale']==scale and r['family']==f];summary['scales'][f'{scale}:{f}']={arm:{'median_ms':statistics.median(v[i]['ns']/1e6 for i in ids),'median_photoReads':statistics.median(v[i]['photoReads'] for i in ids),'median_reads':statistics.median(v[i]['reads'] for i in ids),'median_runs':statistics.median(v[i]['runs'] for i in ids)} for arm,v in data.items()}
 (P/f'{label}_summary.json').write_text(json.dumps(summary,indent=2));print(label,json.dumps(summary),flush=True)
