"use strict";
// Evaluation of adjudicated reference cases and independently generated predictions.
// Not a model runner, an annotation system, or a release decision.
function engine(m){
 const allowed={T01:["invariants"],T02:["multilabel"],T03:["binary","retrieval","clusters"],T04:["spearman","binary"],T05:["preference","spearman"],T06:["multilabel","iou"],T07:["cer","wer","iou","binary"],T08:["retrieval","binary"],T09:["boundaries","clusters"],T10:["multilabel","binary","invariants"],T11:["retrieval"],T12:["boundaries","preference","binary"],T13:["preference","invariants","binary"],T14:["invariants"]};
 const need=(x,msg)=>{if(!x)throw Error(msg)};
 const ids=x=>x.map(y=>y.id);
 const equal=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 const isHash=x=>typeof x==="string"&&/^[0-9a-f]{64}$/.test(x);
 const mean=x=>{const a=x.filter(v=>v!==null);return {value:a.length?a.reduce((s,v)=>s+v,0)/a.length:null,defined:a.length,total:x.length}};
 function evaluate(plan,reference,prediction){
  need(plan.frozen===true&&allowed[plan.task]&&allowed[plan.task].includes(plan.metric),"invalid/unfrozen task metric");
  need(["dev","validation","holdout"].includes(plan.split),"invalid split");
  need(isHash(plan.corpus_sha256)&&isHash(plan.reference_sha256)&&isHash(plan.plan_sha256),"missing evidence pin");
  need(prediction.plan_sha256===plan.plan_sha256&&prediction.corpus_sha256===plan.corpus_sha256,"wrong prediction identity");
  need(typeof prediction.arm==="string"&&prediction.arm&&isHash(prediction.execution_sha256),"missing candidate execution pin");
  need(Array.isArray(reference)&&reference.length>0&&Array.isArray(prediction.rows)&&Array.isArray(plan.case_ids),"no reference cases");
  need(new Set(plan.case_ids).size===plan.case_ids.length&&plan.case_ids.every(x=>typeof x==="string"),"bad case registry");
  const expected=[...plan.case_ids].sort();
  need(equal(ids(reference).sort(),expected)&&equal(ids(prediction.rows).sort(),expected),"missing, duplicate or unexpected cases");
  need(reference.every(x=>x.split===plan.split&&typeof x.group==="string"&&x.group&&x.adjudicated===true&&isHash(x.evidence_sha256)),"unadjudicated or wrong-split reference");
  const by=new Map(prediction.rows.map(x=>[x.id,x]));
  const paired=reference.map(x=>[x,by.get(x.id)]);
  need(paired.every(([x,y])=>y.status==="ok"||y.status==="abstain"),"failed/missing inference blocks evaluation");
  const truths=paired.map(([x])=>x.truth);
  const preds=paired.map(([,y])=>y.status==="abstain"?null:y.prediction);
  const metric=plan.metric;
  let result,perCase=null;
  if(metric==="binary")result=m.binary(truths,preds);
  else if(metric==="multilabel"){need(truths.every(Array.isArray),"multilabel truth missing");result=m.multilabel(truths,preds.map((p,i)=>p===null?truths[i].map(()=>null):p))}
  else if(metric==="preference")result=m.preference(truths,preds);
  else if(metric==="spearman"){const a=truths.map((t,i)=>[t,preds[i]]).filter(x=>x.every(v=>v!==null));need(a.length>1,"insufficient paired ranks");result={rho:m.spearman(a.map(x=>x[0]),a.map(x=>x[1])),answered:a.length,total:truths.filter(x=>x!==null).length}}
  else if(metric==="invariants"){need(truths.every(x=>x===true),"hard-gate reference must be true");result=m.invariants(paired.map(([x,y],i)=>({id:x.id,pass:preds[i]===true})))}
  else{
   perCase=paired.map(([x,y],i)=>{const a=x.truth,b=preds[i];let v=null;
    if(b!==null){
     if(metric==="retrieval")v=m.retrieval(b,a,plan.k);
     else if(metric==="iou")v=m.iou(a,b);
     else if(metric==="cer"||metric==="wer")v=m.textError(a,b,metric==="cer"?"char":"word");
     else if(metric==="boundaries")v=m.boundaries(a,b,plan.tolerance);
     else if(metric==="clusters")v=m.clusters(a,b);
    }
    return {id:x.id,group:x.group,value:v,status:y.status};
   });
   const vals=perCase.map(x=>x.value);
   if(metric==="retrieval")result={mAP:mean(vals.map(v=>v===null?null:v.AP)),recallAtK:mean(vals.map(v=>v===null?null:v.recallAtK)),ndcgAtK:mean(vals.map(v=>v===null?null:v.ndcgAtK))};
   else if(metric==="iou")result={meanIoU:mean(vals)};
   else if(metric==="cer"||metric==="wer"){const valid=vals.filter(x=>x!==null);const n=valid.reduce((s,x)=>s+x.referenceUnits,0);const e=valid.reduce((s,x)=>s+x.errors,0);result={totalErrors:e,totalReferenceUnits:n,rate:n?e/n:null,meanCaseRate:mean(vals.map(v=>v===null?null:v.rate))}}
   else result={macroF1:mean(vals.map(v=>v===null?null:v.f1))};
  }
  return {status:"EVALUATED_NOT_ACCEPTED",task:plan.task,metric,split:plan.split,arm:prediction.arm,plan_sha256:plan.plan_sha256,execution_sha256:prediction.execution_sha256,cases:paired.length,independentGroups:new Set(reference.map(x=>x.group)).size,abstentions:prediction.rows.filter(x=>x.status==="abstain").length,coverage:prediction.rows.filter(x=>x.status==="ok").length/paired.length,result,perCase,limitations:"Answered-case metrics require coverage and abstention policy; confirmatory group uncertainty, practical margins, scope completeness and native verification remain separate."};
 }
 return {evaluate,allowed};
}
module.exports=engine;
