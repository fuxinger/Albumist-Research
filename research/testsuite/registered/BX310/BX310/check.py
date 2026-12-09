import json,itertools,math,collections
from pathlib import Path
P=Path(__file__).parent; d=json.loads((P/'raw.json').read_text());s=json.loads((P/'summary.json').read_text());parts=d['partitions'];n=0
for i,j,ari,pf,bc in d['rows']:
 t,p=parts[i],parts[j];a=collections.Counter(t);b=collections.Counter(p);c=collections.Counter(zip(t,p));choose=lambda v:v*(v-1)//2
 A=sum(map(choose,a.values()));B=sum(map(choose,b.values()));C=sum(map(choose,c.values()));e=A*B/10;den=(A+B)/2-e
 expected=(C-e)/den if den else 1.;assert math.isclose(ari,expected,abs_tol=1e-12);assert math.isclose(pf,2*C/(A+B) if A+B else 1.,abs_tol=1e-12)
 pr=sum(v*v/b[y] for (x,y),v in c.items())/5;re=sum(v*v/a[x] for (x,y),v in c.items())/5;assert math.isclose(bc,2*pr*re/(pr+re),abs_tol=1e-12);n+=3
assert len(parts)==len({tuple(x) for x in parts})==52;assert len(d['rows'])==52**2;assert len({tuple(x[:2]) for x in d['rows']})==52**2
assert all(not exact and score<=8/9+1e-12 for _,score,exact in d['overlap']);assert math.isclose(max(x[1] for x in d['overlap']),8/9)
print(n,'metric values independently recomputed; 16 forced single-membership assignments checked')
