function verifySeries(prior,series,features){
 const m=new Map(features.map(x=>[x.id,{meta:x.meta,refs:x.refs.map(feature),qs:new Map(x.qs.map(q=>[q.name,feature(q)]))}]));
 if(m.size!==37||series.rows.length!==60)throw Error("inventory");
 let pair=0,values=0,windows=0,aggregates=0;
 for(const r of series.rows){let item=m.get(r.id),q=item.qs.get(r.kind);if(item.meta.dataset!=="series"||JSON.stringify(r.scores.map(s=>s.id))!==JSON.stringify([...m.keys()]))throw Error("gallery");
 for(const s of r.scores){let a=[1,1,1,1];for(const [i,v] of m.get(s.id).refs.entries()){const [h,c]=compare(q,v);if(i<8)a[0]=Math.min(a[0],h);a[1]=Math.min(a[1],h);a[2]=Math.min(a[2],c);a[3]=Math.min(a[3],Math.max(h,c));windows++}for(let i=0;i<4;i++){if(Math.abs(a[i]-s.d[i])>1e-12)throw Error("distance");values++}pair++}}
 const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error("aggregate");aggregates++};
 for(const [i,a] of prior.arms.entries()){let t=prior.selected[a],z=series.summary[a];if(t!==z.threshold)throw Error("threshold");
 function stats(rr){let x={queries:rr.length,top1:0,pos:0,fp:0,neg:0,sameFamilyFP:0,sameFamilyN:0};for(const r of rr){let q=m.get(r.id).meta,p=r.scores.find(s=>s.id===r.id).d[i],neg=r.scores.filter(s=>s.id!==r.id);x.top1+=p<Math.min(...neg.map(s=>s.d[i]));x.pos+=p<=t;x.neg+=neg.length;x.fp+=neg.filter(s=>s.d[i]<=t).length;let family=neg.filter(s=>m.get(s.id).meta.family===q.family);x.sameFamilyN+=family.length;x.sameFamilyFP+=family.filter(s=>s.d[i]<=t).length}return x}
 eq(stats(series.rows),z.all);for(const [k,v] of Object.entries(z.variants))eq(stats(series.rows.filter(r=>r.kind===k)),v);
 let nearest=series.rows.filter(r=>r.kind==="identity").map(r=>{let n=r.scores.filter(s=>s.id!==r.id&&m.get(s.id).meta.dataset==="series").sort((a,b)=>a.d[i]-b.d[i]),best=n.filter(s=>s.d[i]===n[0].d[i]),correct=best.length===1&&m.get(best[0].id).meta.family===m.get(r.id).meta.family;return {query:r.id,nearest:best.map(s=>s.id),distance:n[0].d[i],correct}});
 eq({queries:6,strictCorrect:nearest.filter(x=>x.correct).length,ties:nearest.filter(x=>x.nearest.length>1).length,nearest},z.familyProxy);
 }
 return {rows:series.rows.length,pair,values,windows,aggregates,thresholds:4};
}
