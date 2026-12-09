'use strict';
function requireValid(ok,m){if(!ok)throw Error(m);}
function match(edges,n){
 const mate=Array(n).fill(-1);
 function visit(i,seen){for(const j of edges[i]){if(seen[j])continue;seen[j]=true;if(mate[j]===-1||visit(mate[j],seen)){mate[j]=i;return true;}}return false;}
 let tp=0;for(let i=0;i<edges.length;i++)if(visit(i,Array(n).fill(false)))tp++;
 return tp;
}
function iou(a,b){
 const inter=Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));
 const area=x=>(x[2]-x[0])*(x[3]-x[1]);
 return inter/(area(a)+area(b)-inter);
}
function evaluate(truth,pred,vocabulary){
 requireValid(Array.isArray(truth)&&Array.isArray(pred)&&Array.isArray(vocabulary),'arrays');
 const vocab=new Set(vocabulary);
 requireValid(vocab.size===vocabulary.length&&vocabulary.length>0&&vocabulary.every(x=>typeof x==='string'&&x.trim().length>0),'vocabulary');
 const valid=(x,p)=>{requireValid(x&&vocab.has(x.category),'category');const b=x.box;
 requireValid(Array.isArray(b)&&b.length===4&&b.every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1)&&b[2]>b[0]&&b[3]>b[1],'box');
 if(p)requireValid(typeof x.score==='number'&&Number.isFinite(x.score)&&x.score>=0&&x.score<=1,'score');};
 truth.forEach(x=>valid(x,false));pred.forEach(x=>valid(x,true));
 const kept=pred.filter(x=>x.score>=0.5);
 const edges=kept.map(p=>truth.flatMap((t,j)=>p.category===t.category&&iou(p.box,t.box)>=0.5?[j]:[]));
 const tp=match(edges,truth.length);
 const perClass=Object.fromEntries(vocabulary.map(category=>{
 const t=truth.filter(x=>x.category===category),p=kept.filter(x=>x.category===category),m=match(p.map(x=>t.flatMap((y,j)=>iou(x.box,y.box)>=0.5?[j]:[])),t.length);
 return [category,{tp:m,fp:p.length-m,fn:t.length-m}];}));
 return {tp,fp:kept.length-tp,fn:truth.length-tp,abstain:kept.length===0,negative:truth.length===0,negativeFalsePositive:truth.length===0&&kept.length>0,perClass};
}
