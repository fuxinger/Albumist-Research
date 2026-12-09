// Fixed arms and prior thresholds; COCO presence/absence is a taxonomy proxy.
function evaluate(p,data,prior){
 const variants=['full','center','auto','oracle'],albums=['birds','wildlife'],rows=[],summary={},geometry={},transitions=[];
 if(data.length!==p.selected.length||new Set(data.map(x=>x.sha256)).size!==data.length)throw Error('inventory');
 for(let i=0;i<data.length;i++){
  const x=data[i],a=p.selected[i];if(x.id!==a.id)throw Error('order');
  const truth=albums.filter(t=>t==='birds'?a.labels.includes(16):a.labels.some(k=>k>=16&&k<=25));
  for(let [variant,z] of Object.entries(x.outputs)){
   const q=z.logits;if(q.length!==1001||q.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('logits');
   const ranks=Object.fromEntries(albums.map(t=>{let s=new Set(prior.classes[t]),best=Math.max(...[...s].map(k=>q[k]));return [t,1+q.reduce((n,v,k)=>n+(!s.has(k)&&v>=best?1:0),0)]}));
   for(let arm of ['class-pooled','class-album'])for(let closure of [false,true]){
    const picked=albums.filter(t=>1/ranks[t]>=prior.thresholds[arm][arm==='class-pooled'?'all':t]);
    if(closure&&picked.includes('birds')&&!picked.includes('wildlife'))picked.push('wildlife');
    rows.push({id:x.id,variant,arm,closure,truth,picked,ranks,scored:a.labels.length>0,multilabel:a.labels.length>1});
   }
  }
 }
 for(let arm of ['class-pooled','class-album'])for(let closure of [false,true]){
  let key=arm+':'+(closure?'closure':'raw');summary[key]={};
  for(let variant of variants){
   let r=rows.filter(x=>x.arm===arm&&x.closure===closure&&x.variant===variant&&x.scored);
   let s={images:r.length,tp:0,fp:0,tn:0,fn:0,exact:0,abstain:0,perAlbum:Object.fromEntries(albums.map(a=>[a,{tp:0,fp:0,tn:0,fn:0}]))};
   for(let x of r){s.exact+=Number(albums.every(a=>x.truth.includes(a)===x.picked.includes(a)));s.abstain+=Number(!x.picked.length);
    for(let a of albums){let t=x.truth.includes(a),v=x.picked.includes(a),k=t?(v?'tp':'fn'):(v?'fp':'tn');s[k]++;s.perAlbum[a][k]++;
     if(variant!=='full'){let f=rows.find(y=>y.id===x.id&&y.arm===arm&&y.closure===closure&&y.variant==='full');transitions.push({id:x.id,arm,closure,variant,album:a,truth:t,full:f.picked.includes(a),other:v});}
    }
   }summary[key][variant]=s;
  }
 }
 for(let variant of variants){let g=data.flatMap(x=>x.outputs[variant]?.geometry.map(z=>({image:x.id,...z}))||[]);
  geometry[variant]={boxes:g.length,meanIoU:g.length?g.reduce((s,z)=>s+z.iou,0)/g.length:null,meanCoverage:g.length?g.reduce((s,z)=>s+z.coverage,0)/g.length:null,iou50:g.filter(z=>z.iou>=.5).length,rows:g};}
 return {inventory:{images:data.length,inferences:data.reduce((n,x)=>n+Object.keys(x.outputs).length,0),scored:p.selected.filter(x=>x.labels.length).length,multilabel:p.selected.filter(x=>x.labels.length>1).length,animalBoxes:data.reduce((n,x)=>n+x.boxes.length,0)},summary,geometry,rows,transitions};
}
