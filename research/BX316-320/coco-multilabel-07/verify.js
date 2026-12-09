// Independent stored-output check, alternate rank and rectangle arithmetic.
// No claim of independent neural inference.
function verify(p,data,prior,s){
 const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(k)};
 let values=0,rankCells=0,decisions=0,geometry=0,windows=0,transitions=0,summaries=0;
 const source=new Map(p.selected.map(x=>[x.id,x])),by=new Map(data.map(x=>[x.id,x])),arms=['class-pooled','class-album'],albums=['birds','wildlife'],rowMap=new Map();
 if(source.size!==20||by.size!==20||new Set(data.map(x=>x.sha256)).size!==20)throw Error('inventory');
 for(let x of data){
  let a=source.get(x.id);eq([x.width,x.height],[a.width,a.height],'dims');if(![4,5].includes(a.license))throw Error('license');
  let labels=[...new Set(a.annotations.map(z=>z.category_id))].sort((a,b)=>a-b);eq(labels,a.labels,'labels');
  let best=x.windows.reduce((best,w)=>{let key=[-w.s,(w.x-8)**2+(w.y-8)**2,w.y,w.x];return !best||key.some((n,i)=>n<best.key[i]&&key.slice(0,i).every((v,j)=>v===best.key[j]))?{w,key}:best},null);
  if(new Set(x.windows.map(w=>w.x+':'+w.y)).size!==25||x.windows.some(w=>![0,4,8,12,16].includes(w.x)||![0,4,8,12,16].includes(w.y)||!Number.isSafeInteger(w.s)||w.s<0))throw Error('windows');
  windows+=25;const rect=(u,v)=>[Math.floor(u*x.width/40),Math.floor(v*x.height/40),Math.ceil((u+24)*x.width/40),Math.ceil((v+24)*x.height/40)];
  eq(x.rects.full,[0,0,x.width,x.height],'full');eq(x.rects.center,rect(8,8),'center');eq(x.rects.auto,rect(best.w.x,best.w.y),'auto');
  let boxes=a.annotations.filter(z=>z.category_id>=16&&z.category_id<=25).map(z=>{let [u,v,w,h]=z.bbox;return {id:z.id,category_id:z.category_id,iscrowd:z.iscrowd,area:w*h,rect:[Math.max(0,Math.floor(u)),Math.max(0,Math.floor(v)),Math.min(x.width,Math.ceil(u+w)),Math.min(x.height,Math.ceil(v+h))]}}).filter(z=>z.rect[0]<z.rect[2]&&z.rect[1]<z.rect[3]);eq(boxes,x.boxes,'box pin');
  if(boxes.length){let largest=boxes.reduce((a,b)=>b.area>a.area||b.area===a.area&&b.id<a.id?b:a);eq(x.rects.oracle,largest.rect,'oracle');}else if(x.rects.oracle)throw Error('unexpected oracle');
  eq(Object.keys(x.outputs),Object.keys(x.rects),'arms');
  for(let [variant,o] of Object.entries(x.outputs)){
   let q=o.logits;if(q.length!==1001||q.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('logit');values+=q.length;
   let g=o.geometry;eq(g.map(z=>z.id),boxes.map(z=>z.id),'geometry inventory');let r=x.rects[variant];
   for(let b of boxes){let n=0;for(let xx=r[0];xx<r[2];xx++)if(xx>=b.rect[0]&&xx<b.rect[2])for(let yy=r[1];yy<r[3];yy++)if(yy>=b.rect[1]&&yy<b.rect[3])n++;let area=(r[2]-r[0])*(r[3]-r[1]),ba=(b.rect[2]-b.rect[0])*(b.rect[3]-b.rect[1]);eq(g.find(z=>z.id===b.id),{id:b.id,intersection:n,iou:n/(area+ba-n),coverage:n/ba},'geometry');geometry++;}
   let truth=[];if(labels.indexOf(16)>=0)truth.push('birds');if(labels.find(k=>k>=16&&k<=25)!==undefined)truth.push('wildlife');
   let ranks={};for(let album of albums){let members=prior.classes[album],sorted=q.map((value,index)=>({value,index})).sort((a,b)=>b.value-a.value),top=sorted.find(z=>members.includes(z.index)).value;ranks[album]=sorted.filter(z=>z.value>=top&&!members.includes(z.index)).length+1;rankCells++;}
   for(let arm of arms)for(let closure of [false,true]){
    let picked=[];for(let album of albums)if(1/ranks[album]>=prior.thresholds[arm][arm==='class-pooled'?'all':album])picked.push(album);
    if(closure&&picked.indexOf('birds')>=0&&picked.indexOf('wildlife')<0)picked.push('wildlife');
    let key=[x.id,variant,arm,closure].join('|');rowMap.set(key,{id:x.id,variant,arm,closure,truth,picked,ranks,scored:labels.length>0,multilabel:labels.length>1});decisions+=2;
   }
  }
 }
 if(rowMap.size!==s.rows.length||new Set(s.rows.map(r=>[r.id,r.variant,r.arm,r.closure].join('|'))).size!==rowMap.size)throw Error('row count');
 for(let r of s.rows)eq(r,rowMap.get([r.id,r.variant,r.arm,r.closure].join('|')),'decision row');
 let seen=new Set();for(let t of s.transitions){let key=[t.id,t.variant,t.arm,t.closure].join('|'),a=rowMap.get(key),b=rowMap.get([t.id,'full',t.arm,t.closure].join('|'));if(!a||!b||!a.scored||seen.has(key+'|'+t.album))throw Error('transition');seen.add(key+'|'+t.album);eq([t.truth,t.full,t.other],[a.truth.includes(t.album),b.picked.includes(t.album),a.picked.includes(t.album)],'transition');transitions++;}
 if(transitions!==[...rowMap.values()].filter(r=>r.scored&&r.variant!=='full').length*2)throw Error('transition count');
 for(let [arm,ss] of Object.entries(s.summary))for(let [variant,m] of Object.entries(ss)){
  let [method,closure]=arm.split(':'),rr=[...rowMap.values()].filter(x=>x.arm===method&&x.closure===(closure==='closure')&&x.variant===variant&&x.scored);
  let v={images:rr.length,tp:0,fp:0,tn:0,fn:0,exact:0,abstain:0,perAlbum:{}};
  for(let a of albums){let c={tp:0,fp:0,tn:0,fn:0};for(let r of rr){let t=r.truth.includes(a),z=r.picked.includes(a);c[t?(z?'tp':'fn'):(z?'fp':'tn')]++;}v.perAlbum[a]=c;for(let k of Object.keys(c))v[k]+=c[k];}
  v.exact=rr.filter(x=>x.truth.join()===x.picked.join()).length;v.abstain=rr.filter(x=>!x.picked.length).length;eq(v,m,'summary');summaries++;
 }
 for(let [variant,g] of Object.entries(s.geometry)){let rows=data.flatMap(x=>x.outputs[variant]?.geometry.map(z=>({image:x.id,...z}))||[]);eq(rows,g.rows,'geometry rows');eq([rows.length,rows.reduce((a,b)=>a+b.iou,0)/rows.length,rows.reduce((a,b)=>a+b.coverage,0)/rows.length,rows.filter(z=>z.iou>=.5).length],[g.boxes,g.meanIoU,g.meanCoverage,g.iou50],'geometry summary');}
 return {images:data.length,windows,geometry,uniqueRankCells:rankCells,decisionCells:decisions,transitions,summaries,logitValues:values,scope:'alternate stored-output checks, not independent inference or original COCO re-download'};
}
