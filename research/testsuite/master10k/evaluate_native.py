"""Standard-library port of the pinned JavaScript reference metric engine.
No Node dependency. Unknown/undefined and abstention semantics preserved.
"""
import math,re
from collections import Counter
def need(x,msg):
 if not x:raise ValueError(msg)
def finite(x):return type(x) in (float,int) and math.isfinite(x)
def ratio(a,b):return a/b if b else None
def binary(t,p):
 need(len(t)==len(p),"length mismatch")
 tp=fp=tn=fn=unknown=abstain=0
 for a,b in zip(t,p):
  need(all(x is None or type(x) in (int,float) and x in (0,1) for x in (a,b)),"bad binary value")
  if a is None:unknown+=1
  elif b is None:abstain+=1
  elif a==1 and b==1:tp+=1
  elif a==0 and b==1:fp+=1
  elif a==0:tn+=1
  else:fn+=1
 return dict(tp=tp,fp=fp,tn=tn,fn=fn,unknown=unknown,abstain=abstain,precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn),coverage=ratio(tp+fp+tn+fn,tp+fp+tn+fn+abstain))
def multilabel(t,p):
 need(len(t)==len(p) and len(t)>0,"row mismatch")
 n=len(t[0]);need(n>0 and all(len(x)==n for x in t+p),"column mismatch")
 cs=[binary(list(a),list(b)) for a,b in zip(zip(*t),zip(*p))]
 f=[x["f1"] for x in cs if x["f1"] is not None]
 return dict(micro=binary([x for row in t for x in row],[x for row in p for x in row]),macroF1=ratio(sum(f),len(f)),evaluatedClasses=len(f),perClass=cs)
def retrieval(ranked,relevance,k):
 need(type(k)==int and k>0 and len(set(ranked))==len(ranked),"bad ranking or k")
 need(all(finite(v) and v>=0 for v in relevance.values()),"bad relevance")
 need(all(i in relevance for i in ranked),"unjudged ranked item")
 positive=sum(v>0 for v in relevance.values());hits=ap=dcg=top=0
 for i,j in enumerate(ranked):
  v=relevance[j]
  if v>0:
   hits+=1;ap+=hits/(i+1);top+=i<k
  if i<k:dcg+=(2**v-1)/math.log2(i+2)
 ideal=sum((2**v-1)/math.log2(i+2) for i,v in enumerate(sorted(relevance.values(),reverse=True)[:k]))
 return dict(AP=ratio(ap,positive),recallAtK=ratio(top,positive),ndcgAtK=ratio(dcg,ideal),judged=len(relevance),ranked=len(ranked))
def edit_distance(a,b):
 prev=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  cur=[i]
  for j,y in enumerate(b,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
  prev=cur
 return prev[-1]
def text_error(a,b,unit="char"):
 need(isinstance(a,str) and isinstance(b,str) and unit in ("char","word"),"invalid text")
 a,b=(list(a),list(b)) if unit=="char" else (a.split(),b.split())
 n=edit_distance(a,b);return dict(errors=n,referenceUnits=len(a),rate=ratio(n,len(a)))
def iou(a,b):
 need(all(isinstance(x,list) and len(x)==4 and all(map(finite,x)) and x[2]>x[0] and x[3]>x[1] for x in (a,b)),"invalid xyxy box")
 area=lambda x:(x[2]-x[0])*(x[3]-x[1])
 inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
 return inter/(area(a)+area(b)-inter)
def boundaries(a,b,tol):
 need(finite(tol) and tol>=0 and all(map(finite,a+b)),"invalid time/tolerance")
 need(len(set(a))==len(a) and len(set(b))==len(b),"duplicate boundaries")
 a=sorted(a);b=sorted(b);i=j=tp=0
 while i<len(a) and j<len(b):
  if b[j]<a[i]-tol:j+=1
  elif a[i]<b[j]-tol:i+=1
  else:tp+=1;i+=1;j+=1
 return dict(tp=tp,fp=len(b)-tp,fn=len(a)-tp,precision=ratio(tp,len(b)),recall=ratio(tp,len(a)),f1=ratio(2*tp,len(a)+len(b)))
def clusters(a,b):
 need(len(a)==len(b) and bool(a) and all(isinstance(x,str) and x for x in a+b),"invalid partition")
 ac=Counter(a);bc=Counter(b);joint=Counter(zip(a,b))
 p=sum(n*n/bc[y] for (x,y),n in joint.items())/len(a);r=sum(n*n/ac[x] for (x,y),n in joint.items())/len(a)
 return dict(precision=p,recall=r,f1=ratio(2*p*r,p+r))
def spearman(a,b):
 need(len(a)==len(b) and len(a)>1 and all(map(finite,a+b)),"invalid ranks")
 def rank(v):
  s=sorted(range(len(v)),key=lambda i:v[i]);out=[0.]*len(v);i=0
  while i<len(v):
   j=i+1
   while j<len(v) and v[s[j]]==v[s[i]]:j+=1
   for k in range(i,j):out[s[k]]=(i+1+j)/2
   i=j
  return out
 m=(len(a)+1)/2;x=[v-m for v in rank(a)];y=[v-m for v in rank(b)]
 return ratio(sum(u*v for u,v in zip(x,y)),math.sqrt(sum(u*u for u in x)*sum(v*v for v in y)))
def preference(a,b):
 need(len(a)==len(b) and all(x is None or type(x) in (int,float) and x in (-1,0,1) for x in a+b),"invalid pair judgment")
 judged=sum(x is not None for x in a);abstain=sum(x is not None and y is None for x,y in zip(a,b));correct=sum(x is not None and x==y for x,y in zip(a,b))
 return dict(correct=correct,judged=judged,unknown=len(a)-judged,abstain=abstain,accuracyAll=ratio(correct,judged),accuracyAnswered=ratio(correct,judged-abstain),coverage=ratio(judged-abstain,judged))
ALLOWED={"T01":["invariants"],"T02":["multilabel"],"T03":["binary","retrieval","clusters"],"T04":["spearman","binary"],"T05":["preference","spearman"],"T06":["multilabel","iou"],"T07":["cer","wer","iou","binary"],"T08":["retrieval","binary"],"T09":["boundaries","clusters"],"T10":["multilabel","binary","invariants"],"T11":["retrieval"],"T12":["boundaries","preference","binary"],"T13":["preference","invariants","binary"],"T14":["invariants"]}
def mean(v):
 a=[x for x in v if x is not None];return dict(value=ratio(sum(a),len(a)),defined=len(a),total=len(v))
def evaluate(plan,reference,prediction):
 task=plan["task"];metric=plan["metric"];split=plan["split"]
 need(plan["frozen"] is True and metric in ALLOWED.get(task,[]),"invalid/unfrozen task metric")
 need(split in ("dev","validation","holdout"),"invalid split")
 is_hash=lambda x:isinstance(x,str) and bool(re.fullmatch("[0-9a-f]{64}",x))
 need(all(is_hash(plan.get(k)) for k in ("corpus_sha256","reference_sha256","plan_sha256")),"missing evidence pin")
 need(all(prediction[k]==plan[k] for k in ("plan_sha256","corpus_sha256")),"wrong prediction identity")
 need(isinstance(prediction["arm"],str) and prediction["arm"] and is_hash(prediction["execution_sha256"]),"missing candidate execution pin")
 expected=sorted(plan["case_ids"]);need(bool(expected) and len(set(expected))==len(expected) and all(isinstance(x,str) for x in expected),"bad case registry")
 need(sorted(x["id"] for x in reference)==expected==sorted(x["id"] for x in prediction["rows"]),"missing, duplicate or unexpected cases")
 need(all(x["split"]==split and isinstance(x["group"],str) and x["group"] and x["adjudicated"] is True and is_hash(x["evidence_sha256"]) for x in reference),"unadjudicated or wrong-split reference")
 by={x["id"]:x for x in prediction["rows"]};paired=[(x,by[x["id"]]) for x in reference]
 need(all(y["status"] in ("ok","abstain") for x,y in paired),"failed/missing inference blocks evaluation")
 t=[x["truth"] for x,y in paired];p=[None if y["status"]=="abstain" else y["prediction"] for x,y in paired];per=None
 if metric=="binary":result=binary(t,p)
 elif metric=="multilabel":result=multilabel(t,[[None]*len(a) if b is None else b for a,b in zip(t,p)])
 elif metric=="preference":result=preference(t,p)
 elif metric=="spearman":
  a=[(x,y) for x,y in zip(t,p) if x is not None and y is not None];need(len(a)>1,"insufficient paired ranks")
  result=dict(rho=spearman([x for x,y in a],[y for x,y in a]),answered=len(a),total=sum(x is not None for x in t))
 elif metric=="invariants":
  need(all(x is True for x in t),"hard-gate reference must be true");fail=[x["id"] for (x,y),v in zip(paired,p) if v is not True];result=dict(passed=not fail,failures=fail)
 else:
  per=[]
  for (x,y),a,b in zip(paired,t,p):
   v=None
   if b is not None:
    if metric=="retrieval":v=retrieval(b,a,plan["k"])
    elif metric=="iou":v=iou(a,b)
    elif metric in ("cer","wer"):v=text_error(a,b,"char" if metric=="cer" else "word")
    elif metric=="boundaries":v=boundaries(a,b,plan["tolerance"])
    elif metric=="clusters":v=clusters(a,b)
   per.append(dict(id=x["id"],group=x["group"],value=v,status=y["status"]))
  vals=[x["value"] for x in per]
  if metric=="retrieval":result={k:mean([None if x is None else x[j] for x in vals]) for k,j in (("mAP","AP"),("recallAtK","recallAtK"),("ndcgAtK","ndcgAtK"))}
  elif metric=="iou":result=dict(meanIoU=mean(vals))
  elif metric in ("cer","wer"):
   valid=[x for x in vals if x is not None];n=sum(x["referenceUnits"] for x in valid);e=sum(x["errors"] for x in valid);result=dict(totalErrors=e,totalReferenceUnits=n,rate=ratio(e,n),meanCaseRate=mean([None if x is None else x["rate"] for x in vals]))
  else:result=dict(macroF1=mean([None if x is None else x["f1"] for x in vals]))
 return dict(status="EVALUATED_NOT_ACCEPTED",task=task,metric=metric,split=split,arm=prediction["arm"],plan_sha256=plan["plan_sha256"],execution_sha256=prediction["execution_sha256"],cases=len(paired),independentGroups=len({x["group"] for x in reference}),abstentions=sum(y["status"]=="abstain" for x,y in paired),coverage=sum(y["status"]=="ok" for x,y in paired)/len(paired),result=result,perCase=per,limitations="Answered-case metrics require coverage and abstention policy; confirmatory group uncertainty, practical margins, scope completeness and native verification remain separate.")
