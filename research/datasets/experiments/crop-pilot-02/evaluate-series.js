function seriesEvaluate(gallery,prior,distances){
const series=gallery.filter(x=>x.meta.dataset==="series"),rows=[];if(series.length!==6||gallery.length!==37)throw Error("inventory");
for(const q of series)for(const v of q.qs)rows.push({id:q.id,kind:v.name,scores:gallery.map(r=>({id:r.id,d:distances(v,r.refs)}))});
const m=new Map(gallery.map(x=>[x.id,x.meta]));const summary={};
for(const [i,a] of prior.arms.entries()){const t=prior.selected[a];function stat(kind=null){let z={queries:0,top1:0,pos:0,fp:0,neg:0,sameFamilyFP:0,sameFamilyN:0};for(const r of rows){if(kind&&r.kind!==kind)continue;z.queries++;const p=r.scores.find(s=>s.id===r.id).d[i],n=r.scores.filter(s=>s.id!==r.id);z.top1+=n.every(x=>x.d[i]>p);z.pos+=p<=t;for(const v of n){z.neg++;z.fp+=v.d[i]<=t;if(m.get(v.id).family&&m.get(v.id).family===m.get(r.id).family){z.sameFamilyN++;z.sameFamilyFP+=v.d[i]<=t}}}return z}
 let familyCorrect=0,ties=0,nearest=[];for(const r of rows.filter(x=>x.kind==="identity")){const candidates=r.scores.filter(s=>s.id!==r.id&&m.get(s.id).dataset==="series");const b=Math.min(...candidates.map(s=>s.d[i]));const best=candidates.filter(s=>s.d[i]===b);ties+=best.length!==1;const correct=best.length===1&&m.get(best[0].id).family===m.get(r.id).family;familyCorrect+=correct;nearest.push({query:r.id,nearest:best.map(x=>x.id),distance:b,correct});}
 summary[a]={threshold:t,all:stat(),variants:Object.fromEntries(series[0].qs.map(q=>[q.name,stat(q.name)])),familyProxy:{queries:6,strictCorrect:familyCorrect,ties,nearest}};
}return {rows,summary};}
