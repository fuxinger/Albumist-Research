import json,itertools,sys,hashlib,inspect
from pathlib import Path
from sklearn.metrics import adjusted_rand_score
import sklearn
P=Path(__file__).parent

def partitions(n):
 def rec(a):
  if len(a)==n:yield tuple(a);return
  for j in range(max(a)+2):yield from rec(a+[j])
 yield from rec([0])

def f(p,r):return 2*p*r/(p+r) if p+r else 0.
def scores(t,p):
 pairs=list(itertools.combinations(range(len(t)),2));a={ij for ij in pairs if t[ij[0]]==t[ij[1]]};b={ij for ij in pairs if p[ij[0]]==p[ij[1]]};pf=2*len(a&b)/(len(a)+len(b)) if a or b else 1.
 pre=[];rec=[]
 for i in range(len(t)):
  T={j for j in range(len(t)) if t[i]==t[j]};Q={j for j in range(len(t)) if p[i]==p[j]};pre.append(len(T&Q)/len(Q));rec.append(len(T&Q)/len(T))
 return [float(adjusted_rand_score(t,p)),pf,f(sum(pre)/len(t),sum(rec)/len(t))]
parts=list(partitions(5));assert len(parts)==52
rows=[];inv=0;rev=0;ties=0
for i,t in enumerate(parts):
 for j,p in enumerate(parts):
  s=scores(t,p);assert all(abs(x-y)<1e-12 for x,y in zip(s,scores(tuple(7*x+100 for x in t[::-1]),tuple(11*x+200 for x in p[::-1]))));inv+=1;rows.append([i,j,*s])
 for a,b in itertools.combinations(rows[-52:],2):
  d1=a[2]-b[2];d2=a[3]-b[3]
  rev+=d1*d2 < -1e-12;ties+=abs(d1)<1e-12 and abs(d2)>1e-12
truth={(0,'A'),(1,'A'),(2,'A'),(2,'B'),(3,'B')};overlap=[]
for labels in itertools.product('AB',repeat=4):
 pred=set(enumerate(labels));overlap.append([labels,2*len(pred&truth)/(len(pred)+len(truth)),pred==truth])
summary=dict(partitions=len(parts),pairs=len(rows),invariance_checks=inv,perfect=[sum(abs(r[k]-1)<1e-12 for r in rows) for k in [2,3,4]],ari_pair_rank_reversals=rev,ari_ties_pair_diff=ties,rank_comparisons=52*52*51//2,overlap_assignments=len(overlap),overlap_best_f1=max(r[1] for r in overlap),overlap_exact=sum(r[2] for r in overlap),sklearn=sklearn.__version__,python=sys.version,ari_source_sha256=hashlib.sha256(Path(inspect.getfile(adjusted_rand_score)).read_bytes()).hexdigest())
(P/'raw.json').write_text(json.dumps(dict(partitions=parts,rows=rows,overlap=overlap),separators=(',',':')));(P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
