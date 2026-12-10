"use strict";
// Deterministic reference metrics. No model execution; use only adjudicated labels.
// Unknown labels are null, never negatives. Undefined rates are null.
function requireThat(x,msg){if(!x)throw Error(msg)}
const finite=x=>typeof x==="number"&&Number.isFinite(x);
const ratio=(a,b)=>b?a/b:null;
function binary(truth,pred){
 requireThat(Array.isArray(truth)&&truth.length===pred.length,"length mismatch");
 let tp=0,fp=0,tn=0,fn=0,unknown=0,abstain=0;
 for(let i=0;i<truth.length;i++){
  const t=truth[i],p=pred[i];requireThat([0,1,null].includes(t)&&[0,1,null].includes(p),"bad binary value");
  if(t===null){unknown++;continue}
  if(p===null){abstain++;continue}
  if(t===1&&p===1)tp++;else if(t===0&&p===1)fp++;else if(t===0)tn++;else fn++;
 }
 return {tp,fp,tn,fn,unknown,abstain,precision:ratio(tp,tp+fp),recall:ratio(tp,tp+fn),f1:ratio(2*tp,2*tp+fp+fn),coverage:ratio(tp+fp+tn+fn,tp+fp+tn+fn+abstain)};
}
function multilabel(truth,pred){
 requireThat(truth.length===pred.length&&truth.length>0,"row mismatch");
 const n=truth[0].length;requireThat(n>0&&truth.every(x=>x.length===n)&&pred.every(x=>x.length===n),"column mismatch");
 const perClass=Array.from({length:n},(_,j)=>binary(truth.map(x=>x[j]),pred.map(x=>x[j])));
 const f=perClass.filter(x=>x.f1!==null);
 return {micro:binary(truth.flat(),pred.flat()),macroF1:ratio(f.reduce((a,x)=>a+x.f1,0),f.length),evaluatedClasses:f.length,perClass};
}
function retrieval(ranked,relevance,k){
 requireThat(Number.isInteger(k)&&k>0&&new Set(ranked).size===ranked.length,"bad ranking or k");
 requireThat(Object.values(relevance).every(x=>finite(x)&&x>=0),"bad relevance");
 requireThat(ranked.every(id=>Object.prototype.hasOwnProperty.call(relevance,id)),"unjudged ranked item");
 const positive=Object.values(relevance).filter(x=>x>0).length;
 let hits=0,ap=0,dcg=0,topHits=0;
 ranked.forEach((id,i)=>{const v=relevance[id];if(v>0){hits++;ap+=hits/(i+1);if(i<k)topHits++}if(i<k)dcg+=(2**v-1)/Math.log2(i+2)});
 const ideal=Object.values(relevance).sort((a,b)=>b-a).slice(0,k).reduce((a,v,i)=>a+(2**v-1)/Math.log2(i+2),0);
 return {AP:ratio(ap,positive),recallAtK:ratio(topHits,positive),ndcgAtK:ratio(dcg,ideal),judged:Object.keys(relevance).length,ranked:ranked.length};
}
function editDistance(a,b){
 let prev=Array.from({length:b.length+1},(_,i)=>i);
 for(let i=1;i<=a.length;i++){let cur=[i];for(let j=1;j<=b.length;j++)cur[j]=Math.min(cur[j-1]+1,prev[j]+1,prev[j-1]+(a[i-1]===b[j-1]?0:1));prev=cur}
 return prev[b.length]
}
function textError(ref,pred,unit="char"){
 requireThat(typeof ref==="string"&&typeof pred==="string"&&["char","word"].includes(unit),"invalid text");
 const tok=x=>unit==="char"?Array.from(x):x.trim()?x.trim().split(/\s+/u):[];
 const a=tok(ref),b=tok(pred),d=editDistance(a,b);return {errors:d,referenceUnits:a.length,rate:ratio(d,a.length)};
}
function iou(a,b){
 const valid=x=>Array.isArray(x)&&x.length===4&&x.every(finite)&&x[2]>x[0]&&x[3]>x[1];
 requireThat(valid(a)&&valid(b),"invalid xyxy box");
 const area=x=>(x[2]-x[0])*(x[3]-x[1]);
 const inter=Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));
 return inter/(area(a)+area(b)-inter)
}
function boundaries(ref,pred,tol){
 requireThat(finite(tol)&&tol>=0&&ref.every(finite)&&pred.every(finite),"invalid time/tolerance");
 const a=[...ref].sort((x,y)=>x-y),b=[...pred].sort((x,y)=>x-y);
 requireThat(new Set(a).size===a.length&&new Set(b).size===b.length,"duplicate boundaries");
 let i=0,j=0,tp=0;
 while(i<a.length&&j<b.length){if(b[j]<a[i]-tol)j++;else if(a[i]<b[j]-tol)i++;else{tp++;i++;j++}}
 return {tp,fp:b.length-tp,fn:a.length-tp,precision:ratio(tp,b.length),recall:ratio(tp,a.length),f1:ratio(2*tp,a.length+b.length)}
}
function clusters(ref,pred){
 requireThat(ref.length===pred.length&&ref.length>0&&ref.every(x=>typeof x==="string"&&x.length)&&pred.every(x=>typeof x==="string"&&x.length),"invalid partition");
 const a=new Map(),b=new Map(),joint=new Map();let p=0,r=0;
 for(let i=0;i<ref.length;i++){a.set(ref[i],(a.get(ref[i])||0)+1);b.set(pred[i],(b.get(pred[i])||0)+1);const k=JSON.stringify([ref[i],pred[i]]);joint.set(k,(joint.get(k)||0)+1)}
 for(const [k,n] of joint){const [x,y]=JSON.parse(k);p+=n*n/b.get(y);r+=n*n/a.get(x)}
 p/=ref.length;r/=ref.length;return {precision:p,recall:r,f1:ratio(2*p*r,p+r)}
}
function spearman(a,b){
 requireThat(a.length===b.length&&a.length>1&&a.every(finite)&&b.every(finite),"invalid ranks");
 const rank=v=>{let s=v.map((x,i)=>[x,i]).sort((a,b)=>a[0]-b[0]);let out=[];for(let i=0;i<s.length;){let j=i+1;while(j<s.length&&s[j][0]===s[i][0])j++;for(let k=i;k<j;k++)out[s[k][1]]=(i+1+j)/2;i=j}return out};
 const x=rank(a),y=rank(b),m=(a.length+1)/2;let xx=0,yy=0,xy=0;for(let i=0;i<x.length;i++){let u=x[i]-m,v=y[i]-m;xx+=u*u;yy+=v*v;xy+=u*v}return ratio(xy,Math.sqrt(xx*yy))
}
function preference(ref,pred){
 requireThat(ref.length===pred.length&&ref.every(x=>[-1,0,1,null].includes(x))&&pred.every(x=>[-1,0,1,null].includes(x)),"invalid pair judgment");
 let correct=0,judged=0,abstain=0,unknown=0;for(let i=0;i<ref.length;i++){if(ref[i]===null){unknown++;continue}judged++;if(pred[i]===null)abstain++;else if(ref[i]===pred[i])correct++}
 return {correct,judged,unknown,abstain,accuracyAll:ratio(correct,judged),accuracyAnswered:ratio(correct,judged-abstain),coverage:ratio(judged-abstain,judged)}
}
function invariants(checks){
 requireThat(Array.isArray(checks)&&checks.length>0&&checks.every(x=>typeof x.id==="string"&&typeof x.pass==="boolean")&&new Set(checks.map(x=>x.id)).size===checks.length,"invalid checks");
 return {passed:checks.every(x=>x.pass),failures:checks.filter(x=>!x.pass).map(x=>x.id)}
}
module.exports={binary,multilabel,retrieval,editDistance,textError,iou,boundaries,clusters,spearman,preference,invariants};
