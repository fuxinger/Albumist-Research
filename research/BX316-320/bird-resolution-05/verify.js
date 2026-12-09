function verify(z,data,selection,prior){
 const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(k)},variants=["full","tiny","crop"],albums=["birds","wildlife"];let rankChecks=0,decisionChecks=0,transitionChecks=0,summaryChecks=0,seen=new Set();
 if(data.length!==16||new Set(data.map(x=>x.sha256)).size!==16)throw Error("inventory");
 eq(data.map(({id,class:c,path,box})=>({id,class:c,path,box})),selection.selected,"selection");
 for(let m of ["small","half"]){
 let local=[];
 for(let x of data)for(let v of variants){
 const q=x.outputs[m][v].logits;if(q.length!==1001||q.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error("tensor");
 for(let a of albums){let set=new Set(prior[m].classes[a]),sorted=q.map((value,k)=>({value,k})).sort((x,y)=>y.value-x.value||Number(set.has(x.k))-Number(set.has(y.k))),rank=1+sorted.findIndex(r=>set.has(r.k)),row={model:m,id:x.id,variant:v,album:a,rank,score:1/rank};let k=[m,x.id,v,a].join(":");if(seen.has(k))throw Error("duplicate");seen.add(k);eq(row,z.cells.find(r=>r.model===m&&r.id===x.id&&r.variant===v&&r.album===a),"rank");local.push(row);rankChecks++}
 }
 for(let arm of ["class-pooled","class-album"])for(let mode of ["raw","closure"]){
 const key=arm+":"+mode,dec=[];
 for(let x of data)for(let v of variants){let rows=local.filter(r=>r.id===x.id&&r.variant===v),selected=rows.filter(r=>r.score>=prior[m].thresholds[arm][arm==="class-pooled"?"all":r.album]).map(r=>r.album);if(mode==="closure"&&selected.includes("birds"))selected=[...new Set([...selected,"wildlife"])];dec.push({id:x.id,variant:v,selected});decisionChecks++}
 eq(dec,z.decisions.find(x=>x.model===m&&x.key===key).rows,"decisions");
 for(let v of variants){let rows=dec.filter(x=>x.variant===v),s={birds:rows.filter(x=>x.selected.includes("birds")).length,wildlife:rows.filter(x=>x.selected.includes("wildlife")).length,both:rows.filter(x=>x.selected.length===2).length,abstained:rows.filter(x=>x.selected.length===0).length};eq(s,z.summary[m][key][v],"summary");summaryChecks++}
 for(let v of ["tiny","crop"])for(let a of albums){let full=new Set(dec.filter(x=>x.variant==="full"&&x.selected.includes(a)).map(x=>x.id)),other=new Set(dec.filter(x=>x.variant===v&&x.selected.includes(a)).map(x=>x.id)),ids=data.map(x=>x.id),s={retained:ids.filter(i=>full.has(i)&&other.has(i)).length,lost:ids.filter(i=>full.has(i)&&!other.has(i)),gained:ids.filter(i=>!full.has(i)&&other.has(i)),neither:ids.filter(i=>!full.has(i)&&!other.has(i)).length};eq(s,z.transitions[m][key][v+":"+a],"transition");transitionChecks++}
 }}
 if(z.cells.length!==192||z.decisions.length!==8)throw Error("result inventory");
 return {images:16,logit_range_values:96096,class_ranks:rankChecks,decisions:decisionChecks,summary_records:summaryChecks,paired_transition_records:transitionChecks,scope:"Independent stored-logit replay; no official runtime or pixel reexecution."};
}