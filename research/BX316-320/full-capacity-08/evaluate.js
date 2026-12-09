// Compare full model against prior checked COCO half-model decisions.
function evaluate(selection,prior,reference,data){
 const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(k)};
 const variants=['full','center','oracle'],albums=['birds','wildlife'],arms=['class-pooled','class-album'];
 const p=new Map(selection.selected.map(x=>[x.id,x])),keys=new Set(),rows=[],summary={},transitions=[];
 if(data.length!==46||p.size!==20)throw Error('inventory');
 for(let x of data){
  const a=p.get(x.id),key=x.id+':'+x.arm;
  if(!a||keys.has(key)||!variants.includes(x.arm)||x.width!==a.width||x.height!==a.height||!Array.isArray(x.rect))throw Error('pair inventory '+key);
  keys.add(key);let truth=albums.filter(t=>t==='birds'?a.labels.includes(16):a.labels.some(k=>k>=16&&k<=25));
  if(x.arm==='oracle'&&!truth.includes('wildlife'))throw Error('oracle eligibility');
  let q=x.logits;if(q.length!==1001||q.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('logits');
  let ranks=Object.fromEntries(albums.map(t=>{let s=new Set(prior.classes[t]),best=Math.max(...[...s].map(k=>q[k]));return [t,1+q.reduce((n,v,k)=>n+(!s.has(k)&&v>=best?1:0),0)]}));
  for(let arm of arms)for(let closure of [false,true]){
   let picked=albums.filter(t=>1/ranks[t]>=prior.thresholds[arm][arm==='class-pooled'?'all':t]);
   if(closure&&picked.includes('birds')&&!picked.includes('wildlife'))picked.push('wildlife');
   let ref=reference.rows.find(r=>r.id===x.id&&r.variant===x.arm&&r.arm===arm&&r.closure===closure);
   if(!ref)throw Error('reference missing');eq(ref.truth,truth,'truth');eq(ref.scored,a.labels.length>0,'scored');
   rows.push({id:x.id,variant:x.arm,arm,closure,truth,scored:ref.scored,fullModel:{ranks,picked},halfModel:{ranks:ref.ranks,picked:ref.picked}});
   if(ref.scored)for(let album of albums)transitions.push({id:x.id,variant:x.arm,arm,closure,album,truth:truth.includes(album),half:ref.picked.includes(album),full:picked.includes(album)});
  }
 }
 for(let [id,a] of p){for(let v of ['full','center'])if(!keys.has(id+':'+v))throw Error('missing arm');if(a.labels.some(k=>k>=16&&k<=25)!==keys.has(id+':oracle'))throw Error('missing oracle')}
 for(let arm of arms)for(let closure of [false,true]){
  let k=arm+':'+(closure?'closure':'raw');summary[k]={};
  for(let variant of variants)for(let subset of ['all-scored','animal-positive']){
   let rr=rows.filter(r=>r.arm===arm&&r.closure===closure&&r.variant===variant&&r.scored&&(subset==='all-scored'||r.truth.includes('wildlife')));
   let s={images:rr.length};for(let model of ['halfModel','fullModel']){
    let c={tp:0,fp:0,tn:0,fn:0,exact:0,abstain:0,perAlbum:Object.fromEntries(albums.map(a=>[a,{tp:0,fp:0,tn:0,fn:0}]))};
    for(let r of rr){let picked=r[model].picked;c.exact+=Number(albums.every(a=>r.truth.includes(a)===picked.includes(a)));c.abstain+=Number(!picked.length);for(let a of albums){let t=r.truth.includes(a),v=picked.includes(a),z=t?(v?'tp':'fn'):(v?'fp':'tn');c[z]++;c.perAlbum[a][z]++;}}s[model]=c;
   }summary[k][variant+':'+subset]=s;
  }
 }
 return {inventory:{images:p.size,inferences:data.length,full:20,center:20,oracle:6,scoredImages:18,newMedia:0},summary,rows,transitions};
}
