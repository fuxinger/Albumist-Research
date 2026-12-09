import json,itertools as it,statistics as st,collections as co
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).parent;load=lambda f:json.loads((P/f).read_text());cases=load('cases.json');raw=load('raw.json');sw=load('raw_swift.json');s=load('summary.json');
def canonical(groups):return sorted(tuple(sorted(g)) for g in groups)
def sets(r):return list(map(set,r['albums']))
def elig(r,a):return {i for i,p in enumerate(a) if len(p)>=5 and i not in r['excluded'] and i not in r['restricted']}
def comb(g):return set(it.combinations(sorted(g),2))
def pairset(gs):return set().union(*(comb(g) for g in gs)) if gs else set()
def affinity(a,i,k,j,c):return max(F(len(a[i]&a[k]),len(a[i]|a[k]))/F(str(j)),F(len(a[i]&a[k]),min(len(a[i]),len(a[k])))/F(str(c)))
def graph(r,j,c):
 a=sets(r);e=elig(r,a);aff={p:affinity(a,*p,j,c) for p in comb(e)};edge={p for p,v in aff.items() if v>=1};return a,e,aff,edge
def valid(a,g):return len(g)>1 and len(set().union(*(a[i] for i in g)))>max(len(a[i]) for i in g)
def components(a,e,edges):
 groups=[];left=e.copy()
 while left:
  g={left.pop()}
  while True:
   add={v for v in left if any(tuple(sorted((v,u))) in edges for u in g)}
   if not add:break
   g|=add;left-=add
  if valid(a,g):groups.append(g)
 return canonical(groups)
checks=0;records=0;actual={}
for z in sw:
 r=cases[z['case_id']];inp=z['input'];o=z['output'];assert all(inp[k]==r[k] for k in ['albums','excluded','restricted']) and o['id']==inp['id'];a,e,af,ed=graph(r,inp['j'],inp['c']);gs=components(a,e,ed);assert gs==canonical(g['ids'] for g in o['groups']);actual[(r['id'],inp['j'],inp['c'])]=gs;checks+=1
 for g in o['groups']:
  assert g['distinct']==len(set().union(*(a[i] for i in g['ids']))) and g['memberships']==sum(len(a[i]) for i in g['ids']);records+=1
clique_checks=0;method_checks=0;allopts=s['options']
for r,z in zip(cases,raw):
 assert r['id']==z['id'];a=sets(r);e=elig(r,a)
 for arm,gs0 in z['pred'].items():
  gs=canonical(gs0);assert all(set(g)<=e and valid(a,g) for g in gs);method_checks+=1
  if arm.startswith('original'):
   opt=(.3,.7) if arm=='original_default' else tuple(allopts['original'][k] for k in ['j','c']);assert gs==actual[(r['id'],*opt)]
  else:
   opt=allopts[arm];a,e,af,ed=graph(r,opt['j'],opt['c']);assert all(comb(g)<=ed for g in gs)
   if arm in ['clique','selective']:
    cliques=[set(g) for n in range(2,len(e)+1) for g in it.combinations(sorted(e),n) if comb(g)<=ed]; maximal=[g for g in cliques if not any(g<h for h in cliques) and valid(a,g)]
    if arm=='selective':
     v=[min(af[p] for p in comb(g)) for g in maximal];maximal=[g for i,g in enumerate(maximal) if all(not g&h or v[i]>v[k]+F(str(opt['margin'])) for k,h in enumerate(maximal) if k!=i)]
    assert gs==canonical(maximal),(r['id'],arm,gs,maximal);clique_checks+=1
   else:assert len(set().union(*(set(g) for g in gs)))==sum(map(len,gs))
def metrics(indices,arm):
 sums=co.Counter();macro=[];nn=[];over=0
 for i in indices:
  r=cases[i];gs=raw[i]['pred'][arm];pp=pairset(gs);nn.append(len(gs));over+=sum(v>1 for v in co.Counter(x for g in gs for x in g).values());per=[]
  for truth in r['truth']:
   tt=pairset(truth);t=len(tt&pp);f=len(pp-tt);n=len(tt-pp);sums.update(tp=t,fp=f,fn=n,truth_alternatives=1,exact=int(tt==pp),unsafe=int(f>0));per.append(2*t/(2*t+f+n) if t+f+n else 1)
  macro.append(st.mean(per))
 t,f,n=[sums[k] for k in ['tp','fp','fn']];return dict(groups=len(indices),**{k:sums[k] for k in ['truth_alternatives','tp','fp','fn','exact','unsafe']},macro_f1=st.mean(macro),precision=t/(t+f) if t+f else None,recall=t/(t+n) if t+n else None,mean_suggestions=st.mean(nn),overlapping_recs=over)
aggregates=0
for split,fs in s['splits'].items():
 for family,arms in fs.items():
  ids=[r['id'] for r in cases if r['split']==split and (family=='all' or r['family']==family)]
  for arm,d in arms.items():
   v=metrics(ids,arm);assert v==d,(split,family,arm,v,d);aggregates+=1
# Fit table optimum independently checked from recorded aggregate values, not full dev predictor rerun.
for arm,opts in s['fit'].items():
 best=max(opts,key=lambda z:(z['metrics']['macro_f1'],-z['metrics']['mean_suggestions'],-(abs(z['j']-.3)+abs(z['c']-.7))));assert allopts[arm]=={k:best[k] for k in ['j','c','margin']}
print('PASS',checks,'actual Swift group outputs reconstructed;',records,'original group union/membership counts;',method_checks,'method group contracts;',clique_checks,'exhaustive clique checks;',aggregates,'aggregate metric rows; 4 recorded dev grid optima')
