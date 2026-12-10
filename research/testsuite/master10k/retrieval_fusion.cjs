"use strict";
// Bounded late-fusion on fully judged, identical retrieval candidates.
// Scores must be comparable, dev-calibrated [0,1] evidence, not raw incomparable logits.
function make(m){
 const need=(x,msg)=>{if(!x)throw Error(msg)};
 const keys=o=>Object.keys(o).sort();const eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 function validate(cases,arms,split){
  need(cases.length>0&&arms.length>=2&&arms.length<=12&&new Set(arms).size===arms.length,"invalid cases/arms");
  need(new Set(cases.map(x=>x.id)).size===cases.length,"duplicate query");
  for(const x of cases){
   need(x.split===split&&x.adjudicated===true&&typeof x.group==="string"&&x.group,"unreviewed or wrong split");
   const ids=keys(x.relevance);need(ids.length>=2&&Object.values(x.relevance).some(v=>v>0),"no judged positives");
   need(eq(keys(x.scores),[...arms].sort()),"missing/extra candidate");
   for(const a of arms)need(eq(keys(x.scores[a]),ids)&&Object.values(x.scores[a]).every(v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=1),"incomplete or uncalibrated scores");
  }
 }
 function evaluate(cases,arms,weights,k){
  need(weights.length===arms.length&&weights.every(v=>Number.isFinite(v)&&v>=0)&&Math.abs(weights.reduce((a,b)=>a+b,0)-1)<1e-10,"invalid weights");
  const rows=cases.map(x=>{
   const ranked=keys(x.relevance).map(id=>({id,s:arms.reduce((a,b,i)=>a+weights[i]*x.scores[b][id],0)})).sort((a,b)=>b.s-a.s||(a.id<b.id?-1:a.id>b.id?1:0)).map(x=>x.id);
   return {id:x.id,group:x.group,ap:m.retrieval(ranked,x.relevance,k).AP};
  });
  return {mAP:rows.reduce((s,x)=>s+x.ap,0)/rows.length,rows};
 }
 function candidates(arms){
  const n=arms.length,out=[];
  for(let i=0;i<n;i++)out.push({id:"single:"+arms[i],weights:arms.map((a,j)=>i===j?1:0)});
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(const w of [.25,.5,.75])out.push({id:"pair:"+arms[i]+":"+arms[j]+":"+w,weights:arms.map((a,k)=>k===i?w:k===j?1-w:0)});
  if(n>2)out.push({id:"all-equal",weights:arms.map(()=>1/n)});
  return out;
 }
 function select(dev,val,arms,k,shortlist){
  validate(dev,arms,"dev");validate(val,arms,"validation");need(Number.isInteger(k)&&k>0&&Number.isInteger(shortlist)&&shortlist>=2,"invalid policy");
  const groups=new Set(dev.map(x=>x.group));need(val.every(x=>!groups.has(x.group)),"group leakage dev/validation");
  const rank=(a,b)=>b.mAP-a.mAP||(a.id<b.id?-1:a.id>b.id?1:0);
  const devRank=candidates(arms).map(c=>({...c,mAP:evaluate(dev,arms,c.weights,k).mAP})).sort(rank);
  const chosen=devRank.slice(0,shortlist);
  const baseline=devRank.find(x=>x.id.startsWith("single:"));
  if(!chosen.some(x=>x.id===baseline.id))chosen.push(baseline);
  const valRank=chosen.map(c=>({...c,devMAP:c.mAP,mAP:evaluate(val,arms,c.weights,k).mAP})).sort(rank);
  return {status:"SELECTED_NOT_CONFIRMED",arms:[...arms],k,devGroups:[...groups].sort(),validationGroups:[...new Set(val.map(x=>x.group))].sort(),baseline:{id:baseline.id,weights:baseline.weights},finalist:{id:valRank[0].id,weights:valRank[0].weights},devRank,valRank};
 }
 function confirm(holdout,lock,margin,seed=32,reps=2000){
  need(lock.status==="SELECTED_NOT_CONFIRMED"&&Number.isFinite(margin)&&margin>=0&&Number.isInteger(seed)&&Number.isInteger(reps)&&reps>=1000,"bad locked policy");
  validate(holdout,lock.arms,"holdout");const seen=new Set([...lock.devGroups,...lock.validationGroups]);need(holdout.every(x=>!seen.has(x.group)),"holdout group leakage");
  const a=evaluate(holdout,lock.arms,lock.finalist.weights,lock.k),b=evaluate(holdout,lock.arms,lock.baseline.weights,lock.k);
  const g=new Map();for(let i=0;i<a.rows.length;i++){const x=a.rows[i],y=b.rows[i];need(x.id===y.id&&x.group===y.group,"paired mismatch");const z=g.get(x.group)||[];z.push(x.ap-y.ap);g.set(x.group,z)}
  const data=[...g.values()];need(data.length>=2,"insufficient groups");
  let s=seed>>>0;function random(){s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}
  const dist=[];for(let i=0;i<reps;i++){let sum=0,n=0;for(let j=0;j<data.length;j++){const v=data[Math.floor(random()*data.length)];sum+=v.reduce((a,b)=>a+b,0);n+=v.length}dist.push(sum/n)}
  dist.sort((a,b)=>a-b);const ci=[dist[Math.floor(.025*(reps-1))],dist[Math.ceil(.975*(reps-1))]];
  const verdict=ci[0]>margin?"PRACTICAL_SUPERIORITY_ON_THIS_METRIC":ci[1]<-margin?"PRACTICALLY_INFERIOR_ON_THIS_METRIC":"INCONCLUSIVE";
  return {status:"HOLDOUT_EVALUATED_NOT_RELEASED",finalist:lock.finalist.id,baseline:lock.baseline.id,finalistMAP:a.mAP,baselineMAP:b.mAP,delta:a.mAP-b.mAP,ci95:ci,groups:data.length,reps,seed,margin,verdict,limitations:"Single prespecified retrieval metric, paired group bootstrap. No device, privacy or product acceptance. Independent source holdout and power analysis remain required."};
 }
 return {select,confirm,evaluate,candidates};
}
module.exports=make;
