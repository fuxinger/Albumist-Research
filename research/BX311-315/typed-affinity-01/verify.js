// Independent replay from extracted descriptors, without executing the evaluator.
function verify(result,data){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const check=(b,s)=>{if(!b)throw Error(s)};
 const near=(a,b)=>typeof a==='number'&&typeof b==='number'&&Math.abs(a-b)<1e-12;
 check(data.length===31&&new Set(data.map(x=>x.id)).size===31,"inventory");
 for(const x of data){check(x.orbit.length===8&&x.orbit.every(v=>/^[01]{63}$/.test(v))&&x.identity===x.orbit[0],"hash format");for(const k of ["rgb","grad","occ"]){let v=x.visual[k];check(v.length==={rgb:64,grad:8,occ:16}[k]&&v.every(y=>Number.isFinite(y)&&y>=0&&y<=1),"visual shape")}}
 const shift={};const groups=["g005","g010","g011"].map(g=>data.filter(x=>x.group===g));
 groups.forEach((g,i)=>g.forEach((x,j)=>shift[x.id]=groups[(i+1)%groups.length][j].title));
 function parts(t){t=t.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();return [Array.from(new Set(t.split(' ').filter(Boolean))),Array.from(new Set(Array.from({length:Math.max(0,t.length-2)},(_,i)=>t.substring(i,i+3))))]}
 function sim(a,b){let A=parts(a),B=parts(b);return A.reduce((s,p,i)=>{let q=B[i],u=new Set(p.concat(q)).size;return s+(u?p.filter(x=>q.includes(x)).length/u:0)/2},0)}
 function pop(x){let n=0;while(x){x=(x&(x-1))>>>0;n++}return n}
 function hd(a,b){return pop(parseInt(a.slice(0,31),2)^parseInt(b.slice(0,31),2))+pop(parseInt(a.slice(31),2)^parseInt(b.slice(31),2))}
 function raw(a,b){let d=63;for(let x of a.orbit)d=Math.min(d,hd(x,b.identity));for(let x of b.orbit)d=Math.min(d,hd(x,a.identity));let v=0;for(let [k,w] of [["rgb",.5],["grad",.25]])for(let i=0;i<a.visual[k].length;i++)v+=w*(a.visual[k][i]+b.visual[k][i]-Math.abs(a.visual[k][i]-b.visual[k][i]))/2;v+=.25*(1-a.visual.occ.map((x,i)=>Math.abs(x-b.visual.occ[i])).reduce((s,x)=>s+x,0)/16);return [1-d/63,v]}
 let pairs=0,scores=0,labels=0,seen=new Set();
 for(const r of result.rows){
  const {i,j}=r,a=data[i],b=data[j],key=i+":"+j;check(i>=0&&j<data.length&&i<j&&!seen.has(key),"pair uniqueness");seen.add(key);
  check(r.split===(j<16?"dev":i>=16?"challenge":"cross"),"split");
  check(same(r.truth,{L:a.product===b.product,G:a.group===b.group,V:a.group===b.group&&a.product!==b.product}),"relation labels");labels+=3;
  let [h,v]=raw(a,b),t=sim(a.title,b.title),s=sim(shift[a.id]??a.title,shift[b.id]??b.title);
  const expected={full:[h,v,t,(v+t)/2],missing:[h,v,j>=16?null:t,j>=16?v:(v+t)/2],mismatch:[h,v,s,(v+s)/2]};
  for(const [m,arr] of Object.entries(expected))for(let [k,arm] of result.arms.entries()){let val=r[m][arm];check(arr[k]===null?val===null:near(arr[k],val),"score");scores++}pairs++;
 }
 check(pairs===465,"pair count");
 function confusion(rr,truth,pred){const z={tp:0,fp:0,tn:0,fn:0};for(let r of rr){let p=pred(r),t=r.truth[truth];z[p?(t?"tp":"fp"):(t?"fn":"tn")]++}return z}
 let fit=0,aggregates=0,ranks=0,details=0;
 const dev=result.rows.filter(x=>x.j<16),test=result.rows.filter(x=>x.i>=16);
 for(const a of result.arms)for(const type of ["L","G"]){
  let threshold=1.01,best=-1;for(let k=1;k<=20;k++){let t=k/20,z=confusion(dev,type,r=>r.full[a]>=t);check(same({t,...z},result.fit[a][type][k-1]),"fit");if(z.fp<=.05*(z.fp+z.tn)&&z.tp>=best){best=z.tp;threshold=t}fit++}check(result.thresholds[a][type]===threshold,"threshold");
 }
 for(let [mode,arms] of Object.entries(result.summary))for(let [a,z] of Object.entries(arms)){
  const positive=(r,k)=>r[mode][a]!==null&&r[mode][a]>=result.thresholds[mode==="missing"&&a==="fusion"?"visual":a][k];
  const L=r=>positive(r,"L"),G=r=>positive(r,"G"),C=r=>L(r)||G(r),V=r=>C(r)&&!L(r);
  for(const [key,type,pred] of [["L","L",L],["G","G",G],["Gclosed","G",C],["V","V",V]]){check(same(confusion(test,type,pred),z[key]),"summary");aggregates++}
  check(z.closureAddedFP===z.Gclosed.fp-z.G.fp&&z.closureAddedTP===z.Gclosed.tp-z.G.tp,"closure");aggregates+=2;
  for(const type of ["L","V"]){let reference=result.ranking[mode][a][type],ds=[];
   for(let i=16;i<31;i++){const rr=result.rows.filter(r=>(r.i===i||r.j===i)&&(type==="L"||!r.truth.L));const pos=rr.filter(r=>r.truth[type]),scored=rr.filter(r=>r[mode][a]!==null);let best=Math.max(...scored.map(r=>r[mode][a]));let top1=scored.length>0&&!scored.some(r=>r[mode][a]===best&&!r.truth[type]);let ap=0;
    // Pessimistic tie handling: each positive's rank includes all negatives at the same score.
    const distinct=[...new Set(scored.map(r=>r[mode][a]))].sort((x,y)=>y-x);let prior=0,priorPos=0;
    for(let value of distinct){let ties=scored.filter(r=>r[mode][a]===value),p=ties.filter(r=>r.truth[type]).length,n=ties.length-p;for(let j=1;j<=p;j++)ap+=(priorPos+j)/(prior+n+j);prior+=ties.length;priorPos+=p}
    let d={i,n:pos.length,scored:scored.length,top1,ap:pos.length?ap/pos.length:null};let ref=reference.details.find(x=>x.i===i);check(ref&&d.n===ref.n&&d.scored===ref.scored&&d.top1===ref.top1&&(d.ap===null?ref.ap===null:near(d.ap,ref.ap)),"ranking row");ds.push(d);details++;
   }
   let valid=ds.filter(x=>x.n>0),map=valid.reduce((s,x)=>s+x.ap,0)/valid.length;check(reference.queries===ds.length&&reference.noPositive===ds.length-valid.length&&reference.top1===valid.filter(x=>x.top1).length&&near(reference.map,map),"rank summary");ranks++;
  }
 }
 return {pairs,score_values:scores,relation_labels:labels,threshold_grid_rows:fit,summary_fields:aggregates,ranking_summaries:ranks,ranking_rows:details,scope:"Stored feature replay, not a second pixel decode; no product-quality acceptance."};
}
