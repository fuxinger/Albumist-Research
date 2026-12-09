// Alternate arithmetic, calibration, ranking and independent graph reconstruction.
function verify(result,data){
 const check=(b,m)=>{if(!b)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),near=(a,b)=>Math.abs(a-b)<1e-12;
 check(data.length===51&&new Set(data.map(x=>x.id)).size===51,"inventory");
 const split=i=>i<16?"dev":i<41?"inspected":"new",N=data.length;
 const arms=["dct","visual","mobile","mean","typed"],keys=["L","G"];
 const score=(r,a,k)=>r.scores[a==="typed"?"typed"+(k==="V"?"G":k):a];
 const idx=new Map(),pkey=(i,j)=>Math.min(i,j)+":"+Math.max(i,j);
 function pop(x){let n=0;while(x){x=(x&(x-1))>>>0;n++}return n}
 function hd(a,b){return pop(parseInt(a.slice(0,31),2)^parseInt(b.slice(0,31),2))+pop(parseInt(a.slice(31),2)^parseInt(b.slice(31),2))}
 let scores=0,labels=0;
 for(const r of result.rows){const {i,j}=r,a=data[i],b=data[j],key=pkey(i,j);check(i>=0&&j<N&&i<j&&!idx.has(key),"pair index");idx.set(key,r);
  check(eq(r.truth,{L:a.product===b.product,G:a.group===b.group,V:a.group===b.group&&a.product!==b.product}),"labels");labels+=3;
  let d=Math.min(...a.orbit.map(x=>hd(x,b.identity)),...b.orbit.map(x=>hd(x,a.identity)));
  let v=.25*(1-a.visual.occ.reduce((s,x,k)=>s+Math.abs(x-b.visual.occ[k]),0)/16);
  for(let [k,w] of [["rgb",.5],["grad",.25]])for(let p=0;p<a.visual[k].length;p++){let x=a.visual[k][p],y=b.visual[k][p];v+=w*(x+y-Math.abs(x-y))/2}
  let dot=0,na=0,nb=0;check(a.embedding_scale===b.embedding_scale&&a.embedding_zero===b.embedding_zero,"quant");for(let k=0;k<256;k++){let x=a.embedding[k]-a.embedding_zero,y=b.embedding[k]-b.embedding_zero;dot+=x*y;na+=x*x;nb+=y*y}check(na>0&&nb>0,"norm");let m=Math.min(1,Math.max(0,dot/Math.sqrt(na*nb)));
  const expect={dct:1-d/63,visual:v,mobile:m,mean:(m+v)/2,typedL:result.weights.L*m+(1-result.weights.L)*v,typedG:result.weights.G*m+(1-result.weights.G)*v};
  for(let [k,x] of Object.entries(expect)){check(near(x,r.scores[k]),"score "+key+" "+k);scores++}
 }
 check(idx.size===1275,"pair count");
 const dev=result.rows.filter(r=>r.j<16),touch=result.rows.filter(r=>r.j>=41);
 function count(rs,k,pred){const p=rs.filter(x=>x.truth[k]),n=rs.filter(x=>!x.truth[k]);const tp=p.filter(pred).length,fp=n.filter(pred).length;return {tp,fp,tn:n.length-fp,fn:p.length-tp}}
 let fit=0,aggregates=0,ranks=0,rankSummaries=0,partitions=0,graphPairs=0;
 function checkFit(rows,k,fn){let best=null;for(let i=1;i<=20;i++){let t=i/20,z={t,...count(dev,k,r=>fn(r)>=t)};check(eq(z,rows[i-1]),"grid");if(z.fp*20<=z.fp+z.tn&&(!best||z.tp>=best.tp))best=z;fit++}check(best!==null,"abstention path not exercised");return best}
 for(let a of arms.slice(0,4))for(let k of keys){let x=checkFit(result.fit[a][k],k,r=>r.scores[a]);check(x.t===result.thresholds[a][k],"threshold")}
 for(let k of keys){let best=null;for(let [i,w] of [0,.25,.5,.75,1].entries()){let c=result.fit.typed[k][i];check(c.w===w,"weight grid");let b=checkFit(c.grid,k,r=>w*r.scores.mobile+(1-w)*r.scores.visual);check(eq(b,c.best),"weight calibration");let rank=[-b.tp,b.fp,Math.abs(w-.5),w];let better=!best||rank.some((v,i)=>v<best.rank[i]&&rank.slice(0,i).every((x,j)=>x===best.rank[j]));if(better)best={w,b,rank}}check(best.w===result.weights[k]&&best.b.t===result.thresholds.typed[k],"typed selection")}
 for(let s of ["inspected","new"]){const ids=data.map((_,i)=>i).filter(i=>split(i)===s),rr=ids.flatMap(i=>data.map((_,j)=>j).filter(j=>i!==j).map(j=>idx.get(pkey(i,j))));
  for(let a of arms){for(let k of keys){check(eq(count(rr,k,r=>score(r,a,k)>=result.thresholds[a][k]),result.summary[s][a][k]),"summary");aggregates++}
  for(let k of ["L","G","V"]){let target=result.ranking[s][a][k],ds=[];for(let i of ids){let rs=data.map((_,j)=>j).filter(j=>j!==i).map(j=>idx.get(pkey(i,j))).filter(r=>k!=="V"||!r.truth.L),n=rs.filter(r=>r.truth[k]).length,best=Math.max(...rs.map(r=>score(r,a,k))),top1=!rs.some(r=>score(r,a,k)===best&&!r.truth[k]);let distinct=[...new Set(rs.map(r=>score(r,a,k)))].sort((x,y)=>y-x),done=0,hits=0,ap=0;for(let t of distinct){let tied=rs.filter(r=>score(r,a,k)===t),p=tied.filter(r=>r.truth[k]).length,neg=tied.length-p;for(let q=1;q<=p;q++)ap+=(hits+q)/(done+neg+q);hits+=p;done+=tied.length}let x={i,n,top1,ap:n?ap/n:null},old=target.details.find(x=>x.i===i);check(old&&old.n===n&&old.top1===top1&&(n?near(x.ap,old.ap):old.ap===null),"rank row");ds.push(x);ranks++}let valid=ds.filter(x=>x.n);check(target.queries===ids.length&&target.noPositive===ids.length-valid.length&&target.top1===valid.filter(x=>x.top1).length&&near(target.map,valid.reduce((s,x)=>s+x.ap,0)/valid.length),"rank summary");rankSummaries++}
 }}
 const canonical=c=>c.map(x=>x.slice().sort((a,b)=>a-b).join(",")).sort();
 for(let a of arms){const threshold=result.thresholds[a].G,edge=r=>score(r,a,"G")>=threshold,expected=result.graph[a];check(eq(count(touch,"G",edge),expected.edge),"edge count");
  // BFS connected components, not merge-based construction.
  let visited=new Set(),cc=[];for(let i=0;i<N;i++){if(visited.has(i))continue;let q=[i],g=[];visited.add(i);while(q.length){let v=q.shift();g.push(v);for(let u=0;u<N;u++)if(v!==u&&!visited.has(u)&&edge(idx.get(pkey(v,u)))){visited.add(u);q.push(u)}}cc.push(g)}
  // Independently maintain a complete-link similarity cache, updating by min.
  let groups=new Map(data.map((_,i)=>[i,[i]])),cache=new Map();for(let r of result.rows)cache.set(pkey(r.i,r.j),score(r,a,"G"));let serial=N;
  while(true){let cand=[];const ids=[...groups.keys()];for(let x=0;x<ids.length;x++)for(let y=x+1;y<ids.length;y++){let i=ids[x],j=ids[y],v=cache.get(pkey(i,j));if(v>=threshold){let key=[groups.get(i).map(p=>data[p].id).sort().join(","),groups.get(j).map(p=>data[p].id).sort().join(",")].sort().join("|");cand.push({i,j,v,key})}}if(!cand.length)break;cand.sort((x,y)=>y.v-x.v||(x.key<y.key?-1:x.key>y.key?1:0));let {i,j}=cand[0],k=serial++;let g=groups.get(i).concat(groups.get(j));for(let u of ids)if(u!==i&&u!==j)cache.set(pkey(k,u),Math.min(cache.get(pkey(i,u)),cache.get(pkey(j,u))));groups.delete(i);groups.delete(j);groups.set(k,g)}
  const describe=(c,z)=>{check(eq(canonical(c),canonical(z.members)),"partition");let owner=new Map();for(let [i,g] of c.entries())for(let x of g){check(!owner.has(x),"duplicate node");owner.set(x,i)}check(owner.size===N,"coverage");check(z.clusters===c.length&&z.mixed===c.filter(g=>new Set(g.map(i=>data[i].group)).size>1).length&&z.maxSize===Math.max(...c.map(x=>x.length)),"graph summary");check(eq(count(touch,"G",r=>owner.get(r.i)===owner.get(r.j)),z.pairs),"graph pairs");partitions++;graphPairs+=touch.length};
  describe(cc,expected.connected);describe([...groups.values()],expected.complete);
 }
 return {images:N,pairs:idx.size,score_values:scores,label_values:labels,calibration_rows:fit,decision_summaries:aggregates,ranking_rows:ranks,ranking_summaries:rankSummaries,graph_partitions:partitions,graph_pair_checks:graphPairs,scope:"Stored feature replay; not independent model inference or album-intent validation."};
}
