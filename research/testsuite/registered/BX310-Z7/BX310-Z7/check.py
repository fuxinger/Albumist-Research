from fractions import Fraction
from collections import Counter
from pathlib import Path
import json
P=Path(__file__).parent
read=lambda f:json.loads((P/f).read_text()); x=read('cases.json'); m=read('meta.json'); y={k:read(k+'.json') for k in ['original','z6']}; s=read('summary.json'); checked=0; pairs=0
pred={k:[] for k in y}; gaps=[]; explicit=[]
for i,(r,t) in enumerate(zip(x,m)):
 a=set(r['albums'][0]); pp=list(map(set,r['proposals'])); j=[Fraction(len(a&p),len(a|p)) for p in pp];gaps.append(abs(j[0]-j[1]));
 # independent observable classification; no reliance on regime to decide gate.
 explicit.append(bool(r['restricted'] or r['reserved'] or r['rejected'] or r['assignment'] is not None or r['albumNames'][0] in r['names']))
 assert explicit[-1]==(t['family'] not in ['equal','weak','strong'])
 for arm,values in y.items():
  z=values[i];assert z['id']==i; e=[]
  for q in z['results']:
   p=pp[int(q['proposal'][1:])];inter=len(a&p)
   for c in q['candidates']:
    assert c['album']=='a0' and c['shared']==inter and abs(c['purity']-inter/len(a))<1e-12 and abs(c['coverage']-inter/len(p))<1e-12 and c['editable']==(not r['restricted']); checked+=1
   if q['status']=='extendable':assert q['best']=='a0';e.append(t['perm'][int(q['proposal'][1:])]);assert not r['restricted'] and not r['reserved']
  assert len(e)<=1;pred[arm].append(e[0] if e else None)
 if i%2==0:
  rr=x[i+1];tt=m[i+1];assert t['group']==tt['group'] and t['truth']==tt['truth'] and t['perm']==tt['perm'][::-1];assert r['proposals']==rr['proposals'][::-1] and r['names']==rr['names'][::-1] and r['albums']==rr['albums'] and r['albumNames']==rr['albumNames'];assert [t['perm'][v] for v in r['order']]==[tt['perm'][v] for v in rr['order']];pairs+=1
  if t['family']=='equal':assert len(t['truth'])==2 and set(t['truth'])=={0,1} and j[0]==j[1]
def shadow(i,v):return None if not explicit[i] and (gaps[i]==0 or gaps[i]<Fraction(str(v))) else pred['z6'][i]
def tally(ii,values):
 c=Counter(rows=0,correct=0,wrong=0,abstain=0,correct_hold=0)
 for i in ii:
  for truth in m[i]['truth']:
   c['rows']+=1; v=values[i]; c['correct_hold' if truth is None and v is None else 'abstain' if v is None else 'correct' if v==truth else 'wrong']+=1
 return dict(c)
ids=[i for i in range(0,len(x),2) if m[i]['split']=='dev' and not explicit[i]]
fit=[]
for row in s['fit']:
 v=row['threshold']; vals=[shadow(i,v) for i in range(len(x))]; c=tally(ids,vals);assert all(row[k]==val for k,val in c.items()); n=c['correct']+c['wrong'];assert n==row['accepted'];
 if n and c['wrong']*20<=n:fit.append((n,-v))
chosen=-max(fit)[1] if fit else 1.01;assert chosen==s['threshold'];pred['shadow']=[shadow(i,chosen) for i in range(len(x))]
checks=0
for split,fs in s['splits'].items():
 for family,arms in fs.items():
  ii=[i for i in range(0,len(x),2) if m[i]['split']==split and (family=='all' or family=='nonexplicit' and not explicit[i] or family==m[i]['family'])]
  for k,summary in arms.items():
   t=tally(ii,pred[k]);t.update(groups=len(ii),id_changes=sum(pred[k][i]!=pred[k][i+1] for i in ii));assert t==summary;checks+=1
print('PASS',len(x)*2,'actual output calls checked;',checked,'candidate metric records;',pairs,'ID permutation pairs;',checks,'aggregate rows; independent rational gate and threshold reconstruction')
