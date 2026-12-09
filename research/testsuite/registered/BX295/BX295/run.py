import random,json,sys,collections
from pathlib import Path
P=Path(__file__).parent
U=None

def vote(xs):
 c=collections.Counter(x for x in xs if x is not None)
 if not c:return None
 a=c.most_common();return a[0][0] if len(a)==1 or a[0][1]>a[1][1] else None

def evidence(o,k):
 a,b=o['a'],o['b']; xs=[a] if a is not None else []
 if b is not None and o['independent']:xs.append(b)
 if len(set(xs))!=1 or len(xs)<k:return None
 return xs[0]

def gen(seed,split):
 r=random.Random(seed); regime=seed%3; stress=split=='stress'; places=[r.randrange(4) for _ in range(6)]; bias=(places[0]+1)%4
 rows=[]
 for i in range(36):
  truth=places[i//6]; prev=rows[-1] if rows else None
  def obs(miss,err):
   if r.random()<miss:return None
   return (truth+r.randrange(1,4))%4 if r.random()<err else truth
  a=obs(.22 if not stress else .43,.06 if not stress else .16)
  if stress and regime==0 and a is not None:a=bias
  independent=r.random()<(.72 if not stress else .38)
  b=obs(.32,.06 if not stress else .22) if independent else a
  motif=obs(.1,.34 if regime!=1 else .65)
  cue=(i%6==0) if r.random()>(.07 if not stress else .28) else (i%6!=0)
  o=dict(seed=seed,split=split,regime=regime,i=i,truth=truth,boundary=i>0 and i%6==0,a=a,b=b,independent=independent,motif=motif,cue=cue)
  o['place']={'direct':a,'vote':vote([a,b,motif]),'gate1':evidence(o,1),'gate2':evidence(o,2)}
  if prev:
   x,y=prev['place']['direct'],a
   p=None if x is None or y is None else x!=y
   g,h=prev['place']['gate2'],o['place']['gate2']
   o['chapter']={'direct':p,'cue':cue,'hybrid':True if cue else (None if g is None or h is None else g!=h)}
  rows.append(o)
 return rows

def stats(rows,key,m):
 if key=='place':
  vals=[(o[key][m],o['truth']) for o in rows]; acc=sum(x is not None for x,y in vals); wrong=sum(x is not None and x!=y for x,y in vals);return dict(n=len(vals),accepted=acc,wrong=wrong,rate=wrong/acc if acc else None)
 vals=[(o[key][m],o['boundary']) for o in rows if key in o];return dict(n=len(vals),tp=sum(x is True and y for x,y in vals),fp=sum(x is True and not y for x,y in vals),fn=sum(x is not True and y for x,y in vals),unknown=sum(x is None for x,y in vals))
rows=[o for split,start,n in [('dev',29100,30),('validation',29200,30),('test',29300,60),('stress',29400,60)] for seed in range(start,start+n) for o in gen(seed,split)]
s={split:{key:{m:stats([o for o in rows if o['split']==split],key,m) for m in methods} for key,methods in [('place',['direct','vote','gate1','gate2']),('chapter',['direct','cue','hybrid'])]} for split in ['dev','validation','test','stress']}
eligible=[m for m in ['gate1','gate2'] if all(s[k]['place'][m]['rate'] is not None and s[k]['place'][m]['rate']<=.05 for k in ['dev','validation'])]; chosen=max(eligible,key=lambda m:s['validation']['place'][m]['accepted']) if eligible else 'reject_all'
(P/'raw.json').write_text(json.dumps(rows,separators=(',',':')));(P/'summary.json').write_text(json.dumps({'selected':chosen,'splits':s},indent=2)); print(json.dumps({'selected':chosen,'splits':s},indent=2))
