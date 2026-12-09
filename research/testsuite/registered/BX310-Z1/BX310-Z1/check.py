# Independent exhaustive reference. No import from run.py; no SciPy.
import json,itertools as it,math
from fractions import Fraction
from pathlib import Path
p=Path('.'); cases=json.loads(p.joinpath('raw.json').read_text()); summary=json.loads(p.joinpath('summary.json').read_text()); actual=json.loads(p.joinpath('swift_outputs.json').read_text()); inputs=json.loads(p.joinpath('swift_inputs.json').read_text()); opts=summary['selected']; count=0; opt_count=0; margin_count=0; original_count=0; agg={}
def original(trial):
 prev,cur=trial['previous'],trial['current']; owner={a:j for j,g in enumerate(prev) for a in g['members']}; edges=[]
 for i,c in enumerate(cur):
  for j,g in enumerate(prev):
   overlap=sum(owner.get(a)==j for a in c['members']);
   if overlap and 2*overlap>=min(len(c['members']),len(g['members'])):edges.append((-overlap,i,j))
 out=[c['id'] for c in cur];seen=set();taken=set()
 for _,i,j in sorted(edges):
  if i not in seen and j not in taken:out[i]=prev[j]['id'];seen.add(i);taken.add(j)
 return out
for trial,out in zip(inputs,actual):assert original(trial)==out;original_count+=len(out)
assert len(inputs)==len(actual)==len(cases)*12
A=[a for a in it.product(range(-1,3),repeat=4) if len([j for j in a if j!=-1])==len(set(j for j in a if j!=-1))]
for c in cases:
 prev=[set(g['members']) for g in c['previous']];cur=[set(g['members']) for g in c['current']];mat={}
 for metric in ['jaccard','overlap']:
  mat[metric]=[[Fraction(len(a&b),len(a|b) if metric=='jaccard' else min(len(a),len(b))) for b in prev] for a in cur]
 for method,metric in [('global_j','jaccard'),('global_o','overlap'),('hybrid','jaccard')]:
  t=Fraction(str(opts[method][0]));m=mat[metric];good=[(a,sum(m[i][j] for i,j in enumerate(a) if j!=-1)) for a in A if all(j==-1 or m[i][j]>=t for i,j in enumerate(a))];best=max(v for a,v in good); rec=c['objective'][method];sel=tuple(-1 if x is None else x for x in rec['assignment']);assert (sel,best) in good;assert abs(float(best)-rec['score'])<1e-9;opt_count+=1
  for i,j in enumerate(sel):
   if j==-1:assert rec['margin'][i] is None;continue
   alt=max(v for a,v in good if a[i]!=j);assert abs(float(best-alt)-rec['margin'][i])<1e-9;margin_count+=1
   unique=sum(sum(x in s for s in prev)==1 for x in cur[i]&prev[j])/len(cur[i]&prev[j]);assert abs(unique-rec['unique'][i])<1e-9
  if method=='hybrid':
   for variant in ['hybrid','hybrid_no_unique','hybrid_no_margin']:
    _,margin,unique=opts[variant]; expected=[f'P{j}' if j!=-1 and rec['margin'][i]>=margin-1e-10 and rec['unique'][i]>=unique-1e-10 else None for i,j in enumerate(sel)];assert c['pred'][variant]==expected
  else:assert c['pred'][method]==[None if j==-1 else f'P{j}' for j in sel]
 for m,pred in c['pred'].items():
  truth=c['truth'];assert len(pred)==len(truth)==4;assert len([v for v in pred if v is not None])==len(set(v for v in pred if v is not None));ok=sum(p==t and t is not None for p,t in zip(pred,truth));wrong=sum(p is not None and p!=t for p,t in zip(pred,truth));miss=sum(t is not None and p!=t for p,t in zip(pred,truth));count+=4
  for reg in ['all',c['regime']]:
   k=(c['split'],reg,m);old=agg.get(k,[0,0,0]);agg[k]=[old[0]+ok,old[1]+wrong,old[2]+miss]
for (sp,r,m),v in agg.items():assert v==[summary['summary'][sp][r][m][key] for key in ['correct','wrong','miss']]
print(json.dumps({'original_swift_output_ids_independently_replayed':original_count,'exhaustive_assignment_checks':opt_count,'exhaustive_global_margin_checks':margin_count,'scored_decisions_recounted':count,'valid_partial_assignments_per_matrix':len(A)},indent=2))
