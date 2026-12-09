// Independent replay: sorted outsider ranks for both models, exact paired inputs
// prior to resize, decision set and contingency tables. No independent inference.
function verifyPart(selection,prior,old,data,result,variant){
 const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(k)};
 const albums=['birds','wildlife'],arms=['class-pooled','class-album'],p=new Map(selection.selected.map(a=>[a.id,a])),o=new Map(old.map(x=>[x.id,x])),seen=new Set();
 let rankCells=0,decisionCells=0,values=0,paired=0,transitions=0;const verified=[];
 for(let x of data){
  if(x.arm!==variant||seen.has(x.id))throw Error('variant inventory');seen.add(x.id);
  let a=p.get(x.id),b=o.get(x.id);if(!a||!b||!b.outputs[variant])throw Error('pair missing');
  eq([x.sha256,x.source_blob,x.width,x.height,x.rect],[b.sha256,b.source_blob,b.width,b.height,b.rects[variant]],'paired media and rectangle');
  if(!/^[a-f0-9]{64}$/.test(x.input_sha256))throw Error('input hash');
  paired++;
  const truth=[];if(a.annotations.some(z=>z.category_id===16))truth.push('birds');if(a.annotations.some(z=>z.category_id>=16&&z.category_id<=25))truth.push('wildlife');
  const ranks={};
  for(let [m,q] of [['halfModel',b.outputs[variant].logits],['fullModel',x.logits]]){
   if(q.length!==1001||q.some(v=>v<0||v>255||v!==Math.floor(v)))throw Error('tensor');values+=q.length;
   let order=q.map((value,index)=>({value,index})).sort((a,b)=>b.value-a.value);
   ranks[m]={};for(let album of albums){let members=prior.classes[album],best=order.find(z=>members.includes(z.index)).value;ranks[m][album]=1+order.filter(z=>z.value>=best&&!members.includes(z.index)).length;rankCells++;}
  }
  for(let arm of arms)for(let closure of [false,true]){
   let row={id:x.id,variant,arm,closure,truth,scored:a.annotations.length>0};
   for(let m of ['fullModel','halfModel']){
    let picked=[];for(let album of albums)if(1/ranks[m][album]>=prior.thresholds[arm][arm==='class-pooled'?'all':album])picked.push(album);
    if(closure&&picked.includes('birds')&&!picked.includes('wildlife'))picked.push('wildlife');
    row[m]={ranks:ranks[m],picked};decisionCells+=2;
   }
   let match=result.rows.filter(r=>r.id===x.id&&r.variant===variant&&r.arm===arm&&r.closure===closure);
   if(match.length!==1)throw Error('row missing/duplicated');eq(row,match[0],'decision');verified.push(row);
   if(row.scored)for(let album of albums){let t={id:x.id,variant,arm,closure,album,truth:truth.includes(album),half:row.halfModel.picked.includes(album),full:row.fullModel.picked.includes(album)},rr=result.transitions.filter(z=>z.id===x.id&&z.variant===variant&&z.arm===arm&&z.closure===closure&&z.album===album);if(rr.length!==1)throw Error('transition inventory');eq(t,rr[0],'transition');transitions++}
  }
 }
 const expected=selection.selected.filter(a=>variant!=='oracle'||a.annotations.some(z=>z.category_id>=16&&z.category_id<=25)).map(a=>a.id).sort((a,b)=>a-b);
 eq([...seen].sort((a,b)=>a-b),expected,'expected cases');
 if(result.rows.filter(r=>r.variant===variant).length!==verified.length||result.transitions.filter(r=>r.variant===variant).length!==transitions)throw Error('result count');
 let summaries=0;for(let arm of arms)for(let closure of [false,true])for(let subset of ['all-scored','animal-positive']){
  let key=arm+':'+(closure?'closure':'raw'),rows=verified.filter(r=>r.arm===arm&&r.closure===closure&&r.scored&&(subset==='all-scored'||r.truth.includes('wildlife'))),s={images:rows.length};
  for(let m of ['halfModel','fullModel']){
   let c={tp:0,fp:0,tn:0,fn:0,exact:0,abstain:0,perAlbum:{}};
   for(let album of albums){let tp=rows.filter(r=>r.truth.includes(album)&&r[m].picked.includes(album)).length,fp=rows.filter(r=>!r.truth.includes(album)&&r[m].picked.includes(album)).length,tn=rows.filter(r=>!r.truth.includes(album)&&!r[m].picked.includes(album)).length,fn=rows.length-tp-fp-tn;c.perAlbum[album]={tp,fp,tn,fn};c.tp+=tp;c.fp+=fp;c.tn+=tn;c.fn+=fn;}
   c.exact=rows.filter(r=>r.truth.join()===r[m].picked.join()).length;c.abstain=rows.filter(r=>!r[m].picked.length).length;s[m]=c;
  }eq(s,result.summary[key][variant+':'+subset],'summary');summaries++;
 }
 return {variant,paired,rankCells,decisionCells,transitions,summaries,logitValues:values};
}
