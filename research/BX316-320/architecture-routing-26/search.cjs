"use strict";
const T=[1,2,3,5,10,20,50,100], labels=["birds","wildlife"];
function pairNatural(a,b){
 const map=new Map(b.cells.map(x=>[x.i+":"+x.album,x])), groups=new Map();
 for(const x of a.cells.filter(x=>labels.includes(x.album))){
  const y=map.get(x.i+":"+x.album);if(!y||y.truth!==x.truth||y.split!==x.split)throw Error("natural parity");
  if(!groups.has(x.i))groups.set(x.i,{id:String(x.i),split:x.split,labels:{}});
  groups.get(x.i).labels[x.album]={truth:x.truth,s:x.classRank,h:y.classRank};
 }
 return [...groups.values()].sort((a,b)=>Number(a.id)-Number(b.id));
}
function pairTiny(a){
 const groups=new Map();
 for(const x of a.cells){
  if(!labels.includes(x.album)||!["small","half"].includes(x.model))throw Error("tiny cell");
  if(!groups.has(x.path))groups.set(x.path,{id:x.path,split:"tiny",labels:{}});
  const g=groups.get(x.path),z=g.labels[x.album]||{truth:x.truth};
  if(z.truth!==x.truth)throw Error("tiny truth parity");
  const k=x.model==="small"?"s":"h";if(k in z)throw Error("duplicate model");
  z[k]=x.rank;g.labels[x.album]=z;
 }
 return [...groups.values()].sort((a,b)=>a.id.localeCompare(b.id));
}
function configs(){
 const c=[];
 for(const closure of [false,true]){
  const add=(family,params)=>c.push({id:c.length,family,closure,...params});
  for(const t of T){add("small",{t});add("half",{t});}
  for(const s of T)for(const h of T){add("or",{s,h});add("and",{s,h});}
  for(const lo of T)for(const hi of T)if(lo<hi)for(const t of T){add("cascade-s",{lo,hi,t});add("cascade-h",{lo,hi,t});}
 }
 return c;
}
function decide(c,g){
 const p={},calls=[0,0];const l=labels.map(k=>g.labels[k]);
 if(l.some(z=>!z||typeof z.truth!=="boolean"||!Number.isInteger(z.s)||!Number.isInteger(z.h)||z.s<1||z.h<1))throw Error("bad rank");
 switch(c.family){
 case "small":case "half":{const k=c.family==="small"?"s":"h";calls[k==="s"?0:1]=1;for(const label of labels)p[label]=g.labels[label][k]<=c.t;break;}
 case "or":case "and":calls[0]=calls[1]=1;for(const label of labels){const z=g.labels[label],a=z.s<=c.s,b=z.h<=c.h;p[label]=c.family==="or"?a||b:a&&b;}break;
 case "cascade-s":case "cascade-h":{
  const k=c.family==="cascade-s"?"s":"h",other=k==="s"?"h":"s";calls[k==="s"?0:1]=1;
  calls[other==="s"?0:1]=Number(l.some(z=>z[k]>c.lo&&z[k]<=c.hi));
  for(const label of labels){const z=g.labels[label];p[label]=z[k]<=c.lo||(z[k]<=c.hi&&z[other]<=c.t);}break;
 }
 default:throw Error("family");
 }
 if(c.closure&&p.birds)p.wildlife=true;
 return {p,calls};
}
function evaluate(c,groups,detail=false){
 const m={tp:0,fp:0,tn:0,fn:0,small:0,half:0,exact:0,images:groups.length},rows=[];
 for(const g of groups){
  const {p,calls}=decide(c,g);m.small+=calls[0];m.half+=calls[1];let exact=true;
  for(const label of labels){const t=g.labels[label].truth,v=p[label];m[t?(v?"tp":"fn"):(v?"fp":"tn")]++;exact&&=t===v;}
  m.exact+=Number(exact);if(detail)rows.push({id:g.id,p,calls});
 }
 return detail?{m,rows}:m;
}
const axes=["fp","fn","small","half"];
const dominates=(a,b)=>axes.every(k=>a[k]<=b[k])&&axes.some(k=>a[k]<b[k]);
function run(dev,challenge,tiny){
 if(dev.length!==27||challenge.length!==8||tiny.length!==40)throw Error("split count");
 const grid=configs(),metrics=grid.map(c=>evaluate(c,dev));
 const front=grid.filter((c,i)=>!metrics.some((m,j)=>j!==i&&dominates(m,metrics[i]))).map(c=>c.id);
 const base=grid.filter(c=>!c.closure&&["small","half"].includes(c.family)&&c.t===1).map(c=>c.id);
 const selected=[...new Set([...front,...base])].sort((a,b)=>a-b);
 const transfer=selected.map(id=>({id,challenge:evaluate(grid[id],challenge),tiny:evaluate(grid[id],tiny)}));
 return {axes,grid,metrics,front,base,transfer};
}
module.exports={pairNatural,pairTiny,configs,decide,evaluate,run};
