// Stored-output evaluation; does not rerun pixels or claim official TFLite parity.
function evaluate(cub,old,proxy,oldProxy,prior){
 const variants=['full','center','auto','oracle'], albums=prior.albums, cubAlbums=['birds','wildlife'];
 if(cub.length!==16||old.length!==16||proxy.length!==8||oldProxy.length!==8)throw Error('inventory');
 const cases=[];
 for(let [i,x] of cub.entries()){
  let p=old[i];if(x.id!==p.id||x.sha256!==p.sha256)throw Error('CUB pairing');
  cases.push({group:'CUB',id:x.id,truth:cubAlbums,albums:cubAlbums,logits:{full:p.outputs.half.full.logits,oracle:p.outputs.half.crop.logits,center:x.outputs.center.logits,auto:x.outputs.auto.logits}});
 }
 for(let [i,x] of proxy.entries()){
  let p=oldProxy[i];if(x.id!==p.id||x.file!==p.file)throw Error('proxy pairing');
  cases.push({group:'proxy',id:x.id,file:x.file,truth:prior.labels[27+i],albums,logits:{full:p.logits,center:x.outputs.center.logits,auto:x.outputs.auto.logits}});
 }
 const rows=[],summary={},transitions=[];
 for(const x of cases)for(const [v,q] of Object.entries(x.logits)){
  if(q.length!==1001||q.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('logits');
  const ranks=Object.fromEntries(x.albums.map(a=>{let set=new Set(prior.classes[a]),best=Math.max(...[...set].map(k=>q[k]));return [a,1+q.reduce((s,n,k)=>s+(!set.has(k)&&n>=best?1:0),0)]}));
  for(let arm of ['class-pooled','class-album'])for(let closure of [false,true]){
   const picked=x.albums.filter(a=>1/ranks[a]>=prior.thresholds[arm][arm==='class-pooled'?'all':a]);
   if(closure&&picked.includes('birds')&&!picked.includes('wildlife'))picked.push('wildlife');
   rows.push({group:x.group,id:x.id,variant:v,arm,closure,truth:x.truth,albums:x.albums,ranks,picked});
  }
 }
 for(let group of ['CUB','proxy'])for(let arm of ['class-pooled','class-album'])for(let closure of [false,true]){
  const key=[group,arm,closure?'closure':'raw'].join(':');summary[key]={};
  for(let variant of variants){
   let rr=rows.filter(r=>r.group===group&&r.arm===arm&&r.closure===closure&&r.variant===variant);
   if(!rr.length)continue;
   let tp=0,fp=0,fn=0,tn=0,exact=0,abstain=0,perAlbum={};
   for(let r of rr){if(r.picked.length===0)abstain++;if(r.picked.length===r.truth.length&&r.truth.every(a=>r.picked.includes(a)))exact++;
    for(let a of r.albums){let t=r.truth.includes(a),p=r.picked.includes(a),k=t?(p?'tp':'fn'):(p?'fp':'tn');if(k==='tp')tp++;if(k==='fp')fp++;if(k==='fn')fn++;if(k==='tn')tn++;perAlbum[a]??={tp:0,fp:0,fn:0,tn:0};perAlbum[a][k]++;
     if(variant!=='full'){let f=rows.find(f=>f.group===group&&f.id===r.id&&f.arm===arm&&f.closure===closure&&f.variant==='full');transitions.push({group,id:r.id,arm,closure,variant,album:a,truth:t,full:f.picked.includes(a),other:p});}
    }}
   summary[key][variant]={tp,fp,fn,tn,exact,abstain,perAlbum};
  }
 }
 const geometry={};
 for(let v of variants){const rr=cub.map(x=>{const b=x.oracle,r=v==='full'?[0,0,x.width,x.height]:v==='oracle'?b:x[v],area=z=>(z[2]-z[0])*(z[3]-z[1]),i=Math.max(0,Math.min(b[2],r[2])-Math.max(b[0],r[0]))*Math.max(0,Math.min(b[3],r[3])-Math.max(b[1],r[1]));return {id:x.id,iou:i/(area(b)+area(r)-i),coverage:i/area(b)}});
 geometry[v]={meanIoU:rr.reduce((s,x)=>s+x.iou,0)/rr.length,meanCoverage:rr.reduce((s,x)=>s+x.coverage,0)/rr.length,iou50:rr.filter(x=>x.iou>=.5).length,rows:rr};}
 return {inventory:{uniqueExistingImages:24,newInferences:48,CUB:16,proxy:8},geometry,summary,rows,transitions};
}
