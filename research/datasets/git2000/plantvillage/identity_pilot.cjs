"use strict";
// Frozen before pixel decoding. RGB histogram, dHash and fixed equal hybrid.
// All pairs reported, rank within same class and globally. No fitted parameters.
function feature(im) {
 const {width:w,height:h,data:p}=im;
 if(!Number.isInteger(w)||!Number.isInteger(h)||w<9||h<8||p.length!==3*w*h)throw Error("RGB shape");
 const hist=Array(512).fill(0), grid=Array(72).fill(0), n=Array(72).fill(0);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const i=3*(y*w+x),r=p[i],g=p[i+1],b=p[i+2];
  hist[(r>>5)*64+(g>>5)*8+(b>>5)]++;
  const j=Math.floor(y*8/h)*9+Math.floor(x*9/w);
  grid[j]+=0.299*r+0.587*g+0.114*b;n[j]++;
 }
 for(let i=0;i<72;i++){if(!n[i])throw Error("empty cell");grid[i]/=n[i];}
 const dh=[];for(let y=0;y<8;y++)for(let x=0;x<8;x++)dh.push(Number(grid[y*9+x]>grid[y*9+x+1]));
 return {hist:hist.map(x=>Math.sqrt(x/(w*h))),dh};
}
function scores(a,b) {
 const hist=Math.max(0,Math.min(1,a.hist.reduce((s,x,i)=>s+x*b.hist[i],0)));
 const dh=1-a.dh.reduce((s,x,i)=>s+Number(x!==b.dh[i]),0)/64;
 return {hist,dh,hybrid:(hist+dh)/2};
}
function evaluate(items) {
 if(items.length!==12||new Set(items.map(x=>x.leaf)).size!==6)throw Error("pilot cardinality");
 const f=items.map(x=>feature(x.image)),pairs=[];
 for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){
  const a=items[i],b=items[j];pairs.push({i,j,relation:a.leaf===b.leaf?"same-leaf":a.class===b.class?"different-leaf-same-class":"cross-class",...scores(f[i],f[j])});
 }
 const out={pairs,metrics:{}};
 for(const k of ["hist","dh","hybrid"]){
  const pos=pairs.filter(x=>x.relation==="same-leaf"),neg=pairs.filter(x=>x.relation==="different-leaf-same-class");
  let wins=0,ties=0;
  for(const a of pos)for(const b of neg){if(a[k]>b[k])wins++;else if(a[k]===b[k])ties++;}
  let strictTop=0,tieTop=0,allTop=0;
  for(let i=0;i<items.length;i++){
   const ps=pairs.filter(x=>x.i===i||x.j===i),p=ps.find(x=>x.relation==="same-leaf")[k];
   const q=Math.max(...ps.filter(x=>x.relation==="different-leaf-same-class").map(x=>x[k]));
   const g=Math.max(...ps.filter(x=>x.relation!=="same-leaf").map(x=>x[k]));
   strictTop+=Number(p>q);tieTop+=Number(p===q);allTop+=Number(p>g);
  }
  out.metrics[k]={sameClassAUC:(wins+0.5*ties)/(pos.length*neg.length),aucWins:wins,aucTies:ties,aucComparisons:pos.length*neg.length,sameClassStrictTop1:strictTop,sameClassTiedTop1:tieTop,globalStrictTop1:allTop,queries:items.length};
 }
 return out;
}
module.exports={feature,scores,evaluate};
