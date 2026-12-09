function evaluate(data,fns){
 const arms=["dct","visual","title","fusion"],types=["L","G"],modes=["full","missing","mismatch"];
 const dev=data.slice(0,16),challenge=data.slice(16);
 if(data.length!==31||new Set(data.map(x=>x.id)).size!==31||dev.some(x=>!["g001","g002","g003","g004"].includes(x.group))||challenge.some(x=>!["g005","g010","g011"].includes(x.group)))throw Error("inventory");
 const shifted=new Map();const groups=["g005","g010","g011"].map(g=>challenge.filter(x=>x.group===g));if(groups.some(g=>g.length!==5))throw Error("group size");
 for(let k=0;k<3;k++)for(let i=0;i<5;i++)shifted.set(groups[k][i].id,groups[(k+1)%3][i].title);
 const group=x=>dev.includes(x)?"dev":"challenge";
 const label=(a,b)=>({L:a.product===b.product,G:a.group===b.group,V:a.group===b.group&&a.product!==b.product});
 let rows=[];
 for(let i=0;i<data.length;i++)for(let j=i+1;j<data.length;j++){
  let a=data[i],b=data[j],v=fns.visual(a.visual,b.visual),h=fns.dct(a,b),t=fns.title(a.title,b.title),s=fns.title(shifted.get(a.id)??a.title,shifted.get(b.id)??b.title),missing=group(a)==="challenge"||group(b)==="challenge";
  rows.push({i,j,split:group(a)===group(b)?group(a):"cross",truth:label(a,b),full:{dct:h,visual:v,title:t,fusion:(v+t)/2},missing:{dct:h,visual:v,title:missing?null:t,fusion:missing?v:(v+t)/2},mismatch:{dct:h,visual:v,title:s,fusion:(v+s)/2}});
 }
 const count=(rr,type,pred)=>{let tp=0,fp=0,tn=0,fn=0;for(let r of rr){let p=pred(r),t=r.truth[type];if(p&&t)tp++;else if(p)fp++;else if(t)fn++;else tn++}return {tp,fp,tn,fn}};
 const fit={},thresholds={};
 for(let a of arms){fit[a]={};thresholds[a]={};for(let type of types){let cand=Array.from({length:20},(_,i)=>(i+1)/20).map(t=>({t,...count(rows.filter(r=>r.split==="dev"),type,r=>r.full[a]>=t)}));fit[a][type]=cand;let ok=cand.filter(x=>x.fp*20<=x.fp+x.tn).sort((x,y)=>y.tp-x.tp||y.t-x.t);thresholds[a][type]=ok.length?ok[0].t:1.01}}
 const threshold=(a,type,mode)=>mode==="missing"&&a==="fusion"?thresholds.visual[type]:thresholds[a][type];
 const accept=(r,a,t,mode)=>r[mode][a]!==null&&r[mode][a]>=threshold(a,t,mode);
 const summary={};
 for(let mode of modes){summary[mode]={};for(let a of arms){let rr=rows.filter(r=>r.split==="challenge"),l=count(rr,"L",r=>accept(r,a,"L",mode)),g=count(rr,"G",r=>accept(r,a,"G",mode)),gclosed=count(rr,"G",r=>accept(r,a,"G",mode)||accept(r,a,"L",mode)),v=count(rr,"V",r=>(accept(r,a,"G",mode)||accept(r,a,"L",mode))&&!accept(r,a,"L",mode));
 summary[mode][a]={L:l,G:g,Gclosed:gclosed,V:v,closureAddedFP:gclosed.fp-g.fp,closureAddedTP:gclosed.tp-g.tp};}}
 const ranking={};
 for(let mode of modes){ranking[mode]={};for(let a of arms){ranking[mode][a]={};for(let type of ["L","V"]){let details=[];for(let i=16;i<data.length;i++){let rr=rows.filter(r=>r.i===i||r.j===i).filter(r=>type!=="V"||!r.truth.L),n=rr.filter(r=>r.truth[type]).length;let scored=rr.filter(r=>r[mode][a]!==null).sort((x,y)=>y[mode][a]-x[mode][a]||Number(x.truth[type])-Number(y.truth[type]));let best=scored[0]?.[mode][a],top1=!!scored.length&&scored.filter(r=>r[mode][a]===best).every(r=>r.truth[type]);let k=0,ap=0;for(let j=0;j<scored.length;j++)if(scored[j].truth[type])ap+=++k/(j+1);details.push({i,n,scored:scored.length,top1,ap:n?ap/n:null});}
 let valid=details.filter(r=>r.n);ranking[mode][a][type]={queries:details.length,noPositive:details.length-valid.length,top1:valid.filter(r=>r.top1).length,map:valid.length?valid.reduce((s,r)=>s+r.ap,0)/valid.length:null,details};}}}
 return {inventory:{dev:dev.length,challenge:challenge.length,pairs:rows.length,devPairs:rows.filter(r=>r.split==="dev").length,challengePairs:rows.filter(r=>r.split==="challenge").length,crossPairs:rows.filter(r=>r.split==="cross").length},arms,thresholds,fit,summary,ranking,rows};
}
