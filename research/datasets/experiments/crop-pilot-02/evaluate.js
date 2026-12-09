const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function decode(s){let b=new Uint8Array(s.length*3/4-(s.endsWith("==")?2:s.endsWith("=")?1:0)),k=0;for(let i=0;i<s.length;i+=4){let x=abc.indexOf(s[i])<<18|abc.indexOf(s[i+1])<<12|Math.max(0,abc.indexOf(s[i+2]))<<6|Math.max(0,abc.indexOf(s[i+3]));b[k++]=x>>16;if(k<b.length)b[k++]=x>>8;if(k<b.length)b[k++]=x}let v=new DataView(b.buffer);return Array.from({length:b.length/2},(_,i)=>v.getInt16(i*2))}
function unpack(x){return {...x,refs:x.refs.map(y=>({...y,q:decode(y.q)})),qs:x.qs.map(y=>({...y,q:decode(y.q)}))}}
function evaluate(data,distances,prev){
if(data.length!==31||new Set(data.map(x=>x.id)).size!==31||data.some(x=>x.refs.length!==224||x.qs.length!==10))throw Error("data shape");
const arms=["global","bank","ncc","combo"],rows=[];
for(const q of data)for(const v of q.qs){let s=data.filter(r=>q.meta.dataset==="abo"||r.meta.dataset==="natural").map(r=>({id:r.id,d:distances(v,r.refs)}));rows.push({id:q.id,kind:v.name,scores:s})}
const byId=new Map(data.map(x=>[x.id,x.meta]));const variants=data[0].qs.map(x=>x.name);
function summarize(which,arm,threshold,kind=null){
 let rr=rows.filter(r=>byId.get(r.id).dataset===(which==="dev"?"natural":"abo")&&(!kind||r.kind===kind));let top1=0,pos=0,fp=0,neg=0,sameListingFP=0,sameListingN=0,sameGroupFP=0,sameGroupN=0;let ai=arms.indexOf(arm);
 for(const row of rr){let candidates=row.scores.filter(r=>which!=="abo"||byId.get(r.id).dataset==="abo"),p=candidates.find(r=>r.id===row.id).d[ai],n=candidates.filter(r=>r.id!==row.id);top1+=n.every(r=>r.d[ai]>p);pos+=p<=threshold;for(const r of n){let a=byId.get(r.id),b=byId.get(row.id),accept=r.d[ai]<=threshold;neg++;fp+=accept;if(a.dataset==="abo"&&b.dataset==="abo"){if(a.product&&a.product===b.product){sameListingN++;sameListingFP+=accept}else if(a.group&&a.group===b.group){sameGroupN++;sameGroupFP+=accept}}}}
 return {queries:rr.length,top1,pos,fp,neg,sameListingFP,sameListingN,sameGroupFP,sameGroupN};
}
const fit={},selected={},summary={};
for(const a of arms){fit[a]=[.05,.10,.15,.20,.25,.30,.35,.40].map(t=>({threshold:t,...summarize("dev",a,t)}));let feasible=fit[a].filter(x=>100*x.fp<=x.neg).sort((x,y)=>y.pos-x.pos||x.threshold-y.threshold);selected[a]=feasible.length?feasible[0].threshold:-1;summary[a]={};for(const s of ["dev","abo","pooled"]){summary[a][s]={fixed:summarize(s,a,.20),fitted:summarize(s,a,selected[a]),variants:Object.fromEntries(variants.map(v=>[v,summarize(s,a,selected[a],v)]))}}}
let hashes=0,mismatches=[];for(const x of data.filter(x=>x.meta.dataset==="natural")){let old=prev.features.find(y=>y.id===x.id);for(let i=0;i<8;i++){hashes++;if(old.refs.orbit[i]!==x.refs[i].p)mismatches.push([x.id,"ref",i])}for(const [a,b] of [["identity","identity"],["exposure","exposure"],["mirror","mirror"],["rot90","rot90"],["crop76","crop"]]){hashes++;if(old.queries.find(y=>y.kind===b).features.p!==x.qs.find(y=>y.name===a).p)mismatches.push([x.id,a])}}
return {arms,metadata:data.map(x=>({id:x.id,...x.meta})),rows,fit,selected,summary,prior_hash_checks:{hashes,mismatches}};
}
