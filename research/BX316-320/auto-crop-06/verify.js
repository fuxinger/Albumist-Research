// Alternate stored-output verification: sorted outsider scores, integer
// rectangle intersection by pixel-coordinate spans; no independent inference.
function verify(result,cub,old,proxy,oldProxy,prior){
 let ranks=0,decisions=0,transitions=0,geometry=0,windows=0,values=0,summaries=0;
 const eq=(a,b,where)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(where)};
 const cases=new Map();
 for(let i=0;i<cub.length;i++){let x=cub[i],p=old[i];eq(x.id,p.id,'CUB id');eq(x.sha256,p.sha256,'CUB hash');cases.set('CUB:'+x.id,{full:p.outputs.half.full.logits,oracle:p.outputs.half.crop.logits,center:x.outputs.center.logits,auto:x.outputs.auto.logits,truth:['birds','wildlife']});}
 for(let i=0;i<proxy.length;i++){let x=proxy[i],p=oldProxy[i];eq(x.id,p.id,'proxy id');cases.set('proxy:'+x.id,{full:p.logits,center:x.outputs.center.logits,auto:x.outputs.auto.logits,truth:prior.labels[27+i]});}
 for(let x of [...cub,...proxy]){
  let seen=new Set(),best=null;
  for(let w of x.windows){if(![0,4,8,12,16].includes(w.x)||![0,4,8,12,16].includes(w.y)||!Number.isSafeInteger(w.s)||w.s<0||seen.has(w.x+':'+w.y))throw Error('window');seen.add(w.x+':'+w.y);const key=[-w.s,(w.x-8)**2+(w.y-8)**2,w.y,w.x];if(!best||key.some((v,i)=>v<best.key[i]&&key.slice(0,i).every((v,j)=>v===best.key[j])))best={w,key};windows++}
  if(seen.size!==25)throw Error('window count');
  const rect=(x0,y0)=>[Math.floor(x0*x.width/40),Math.floor(y0*x.height/40),Math.ceil((x0+24)*x.width/40),Math.ceil((y0+24)*x.height/40)];
  eq(rect(best.w.x,best.w.y),x.auto,'auto rectangle');eq(rect(8,8),x.center,'center rectangle');
 }
 const geom={};
 for(let v of ['full','center','auto','oracle']){
  const g=result.geometry[v],rr=[];
  for(let x of cub){let a=v==='full'?[0,0,x.width,x.height]:v==='oracle'?x.oracle:x[v],b=x.oracle;
   let i=0;for(let xx=a[0];xx<a[2];xx++)if(xx>=b[0]&&xx<b[2])for(let yy=a[1];yy<a[3];yy++)if(yy>=b[1]&&yy<b[3])i++;
   let aa=(a[2]-a[0])*(a[3]-a[1]),bb=(b[2]-b[0])*(b[3]-b[1]),r={id:x.id,iou:i/(aa+bb-i),coverage:i/bb};
   eq(r,g.rows.find(y=>y.id===x.id),'geometry');if(['center','auto'].includes(v))eq({intersection:i,iou:r.iou,coverage:r.coverage},x.outputs[v].geometry,'raw geometry');rr.push(r);geometry++}
  eq(g.meanIoU,rr.reduce((s,x)=>s+x.iou,0)/rr.length,'IoU');eq(g.meanCoverage,rr.reduce((s,x)=>s+x.coverage,0)/rr.length,'coverage');eq(g.iou50,rr.filter(x=>x.iou>=.5).length,'iou50');
 }
 const independently=new Map(),unique=new Set();
 for(let row of result.rows){
  const key=[row.group,row.id,row.variant,row.arm,row.closure].join('|');if(unique.has(key))throw Error('duplicate decision');unique.add(key);
  const c=cases.get(row.group+':'+row.id),q=c[row.variant];eq(c.truth,row.truth,'truth');
  if(!q||q.length!==1001||q.some(x=>x!==Math.trunc(x)||x<0||x>255))throw Error('tensor');
  const albums=row.group==='CUB'?['birds','wildlife']:prior.albums;eq(albums,row.albums,'albums');
  let picked=[],rr={};
  for(let a of albums){let members=prior.classes[a],order=q.map((value,index)=>({value,index})).sort((a,b)=>b.value-a.value);let highest=order.find(z=>members.includes(z.index)).value;
   let rank=order.filter(z=>z.value>=highest&&!members.includes(z.index)).length+1;rr[a]=rank;ranks++;let threshold=prior.thresholds[row.arm][row.arm==='class-pooled'?'all':a];if(1/rank>=threshold)picked.push(a);decisions++;}
  if(row.closure&&picked.includes('birds')&&!picked.includes('wildlife'))picked.push('wildlife');
  eq(rr,row.ranks,'rank');eq(picked,row.picked,'membership');independently.set(key,{...row,picked});
 }
 for(let c of cases.values())for(let [v,q] of Object.entries(c))if(v!=='truth'){values+=q.length;}
 if(unique.size!==352)throw Error('row count');
 let tr=new Set();
 for(let t of result.transitions){let k=[t.group,t.id,t.variant,t.arm,t.closure].join('|'),f=[t.group,t.id,'full',t.arm,t.closure].join('|'),a=independently.get(k),b=independently.get(f);if(!a||!b||tr.has(k+'|'+t.album))throw Error('transition');tr.add(k+'|'+t.album);eq([a.truth.includes(t.album),b.picked.includes(t.album),a.picked.includes(t.album)],[t.truth,t.full,t.other],'transition values');transitions++;}
 for(let [k,arms] of Object.entries(result.summary)){let [group,arm,closure]=k.split(':');for(let [v,s] of Object.entries(arms)){
  const rows=[...independently.values()].filter(x=>x.group===group&&x.arm===arm&&x.closure===(closure==='closure')&&x.variant===v),a={tp:0,fp:0,fn:0,tn:0,exact:0,abstain:0,perAlbum:{}};
  for(let x of rows){a.exact+=Number(x.albums.every(y=>x.truth.includes(y)===x.picked.includes(y)));a.abstain+=Number(!x.picked.length);for(let y of x.albums){let t=x.truth.includes(y),p=x.picked.includes(y),k=t?(p?'tp':'fn'):(p?'fp':'tn');a[k]++;a.perAlbum[y]??={tp:0,fp:0,fn:0,tn:0};a.perAlbum[y][k]++;}}
  eq(a,s,'summary '+k+v);summaries++;
 }}
 return {images:cub.length+proxy.length,windows,geometry,ranks,decisions,transitions,summaries,storedLogitValues:values,scope:'alternate stored-output replay, no fresh pixel/inference validation'};
}
