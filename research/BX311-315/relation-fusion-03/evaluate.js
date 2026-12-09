function evaluate(data,fns,prior){
 const arms=["dct","visual","mobile","mean","typed"],types=["L","G"],split=i=>i<16?"dev":i<41?"inspected":"new";
 if(data.length!==51||new Set(data.map(x=>x.id)).size!==51||data.slice(41).some(x=>!["g014","g015"].includes(x.group)))throw Error("inventory");
 const vectors=data.map(x=>x.embedding.map(v=>(v-x.embedding_zero)*x.embedding_scale));
 function cosine(a,b){let aa=0,bb=0,ab=0;for(let i=0;i<a.length;i++){aa+=a[i]*a[i];bb+=b[i]*b[i];ab+=a[i]*b[i]}if(!(aa>0&&bb>0))throw Error("norm");return Math.min(1,Math.max(0,ab/Math.sqrt(aa*bb)))}
 const rows=[],matrix=Array.from({length:51},()=>Array(51));let priorExact=0;
 for(let i=0;i<51;i++)for(let j=i+1;j<51;j++){let a=data[i],b=data[j],v=fns.visual(a.visual,b.visual),m=cosine(vectors[i],vectors[j]),d=fns.dct(a,b);let r={i,j,truth:{L:a.product===b.product,G:a.group===b.group,V:a.group===b.group&&a.product!==b.product},scores:{dct:d,visual:v,mobile:m,mean:(m+v)/2}};if(j<41){let p=prior.rows.find(x=>x.i===i&&x.j===j);if(!p||p.scores.dct!==d||p.scores.visual!==v||p.scores.mobile!==m)throw Error("prior regression");priorExact++}rows.push(r);matrix[i][j]=matrix[j][i]=r}
 const count=(rr,k,pred)=>{let tp=0,fp=0,tn=0,fn=0;for(let r of rr){let p=pred(r),t=r.truth[k];if(p&&t)tp++;else if(p)fp++;else if(t)fn++;else tn++}return {tp,fp,tn,fn}};
 const dev=rows.filter(r=>r.j<16),fit={},thresholds={},weights={};
 const grid=(k,fn)=>Array.from({length:20},(_,i)=>(i+1)/20).map(t=>({t,...count(dev,k,r=>fn(r)>=t)}));
 const choose=(cand,k)=>cand.filter(x=>x.fp*20<=x.fp+x.tn).sort((x,y)=>y.tp-x.tp||y.t-x.t)[0]??{t:1.01,...count(dev,k,()=>false)};
 for(let a of arms.slice(0,4)){fit[a]={};thresholds[a]={};for(let k of types){let c=grid(k,r=>r.scores[a]);fit[a][k]=c;thresholds[a][k]=choose(c,k).t;if(a!=="mean"&&thresholds[a][k]!==prior.thresholds[a][k])throw Error("threshold regression")}}
 fit.typed={};thresholds.typed={};
 for(let k of types){let candidates=[0,.25,.5,.75,1].map(w=>{let c=grid(k,r=>w*r.scores.mobile+(1-w)*r.scores.visual);let best=choose(c,k);return {w,grid:c,best}});let z=candidates.slice().sort((a,b)=>b.best.tp-a.best.tp||a.best.fp-b.best.fp||Math.abs(a.w-.5)-Math.abs(b.w-.5)||a.w-b.w)[0];fit.typed[k]=candidates;weights[k]=z.w;thresholds.typed[k]=z.best.t}
 for(let r of rows)for(let k of types)r.scores["typed"+k]=weights[k]*r.scores.mobile+(1-weights[k])*r.scores.visual;
 const score=(r,a,k)=>r.scores[a==="typed"?"typed"+(k==="V"?"G":k):a];
 const summary={},ranking={};
 for(let s of ["inspected","new"]){let ids=data.map((_,i)=>i).filter(i=>split(i)===s);let rr=ids.flatMap(i=>data.map((_,j)=>j).filter(j=>j!==i).map(j=>matrix[i][j]));summary[s]={};ranking[s]={};
 for(let a of arms){summary[s][a]={};ranking[s][a]={};for(let k of types)summary[s][a][k]=count(rr,k,r=>score(r,a,k)>=thresholds[a][k]);
 for(let k of ["L","G","V"]){let details=[];for(let i of ids){let gallery=data.map((_,j)=>j).filter(j=>j!==i).map(j=>({j,r:matrix[i][j]})).filter(x=>k!=="V"||!x.r.truth.L);let n=gallery.filter(x=>x.r.truth[k]).length;gallery.sort((x,y)=>score(y.r,a,k)-score(x.r,a,k)||Number(x.r.truth[k])-Number(y.r.truth[k]));let best=score(gallery[0].r,a,k),top1=gallery.filter(x=>score(x.r,a,k)===best).every(x=>x.r.truth[k]),hits=0,ap=0;for(let j=0;j<gallery.length;j++)if(gallery[j].r.truth[k])ap+=++hits/(j+1);details.push({i,n,top1,ap:n?ap/n:null})}let valid=details.filter(x=>x.n);ranking[s][a][k]={queries:ids.length,noPositive:ids.length-valid.length,top1:valid.filter(x=>x.top1).length,map:valid.length?valid.reduce((t,x)=>t+x.ap,0)/valid.length:null,details}}
 }}
 const graph={},touch=rows.filter(r=>r.j>=41);
 for(let a of arms){let cutoff=thresholds[a].G,edge=r=>score(r,a,"G")>=cutoff;
 let comps=Array.from({length:51},(_,i)=>[i]);for(let r of rows.filter(edge)){let x=comps.findIndex(c=>c.includes(r.i)),y=comps.findIndex(c=>c.includes(r.j));if(x!==y){comps[x]=comps[x].concat(comps[y]).sort((a,b)=>a-b);comps.splice(y,1)}}
 let complete=Array.from({length:51},(_,i)=>[i]);
 while(true){let best=null;for(let i=0;i<complete.length;i++)for(let j=i+1;j<complete.length;j++){let x=complete[i],y=complete[j],v=Math.min(...x.flatMap(p=>y.map(q=>score(matrix[p][q],a,"G"))));if(v<cutoff)continue;let key=[x.map(p=>data[p].id).sort().join(","),y.map(p=>data[p].id).sort().join(",")].sort().join("|");if(!best||v>best.v||v===best.v&&key<best.key)best={i,j,v,key}}if(!best)break;complete[best.i]=complete[best.i].concat(complete[best.j]).sort((a,b)=>a-b);complete.splice(best.j,1)}
 const describe=c=>({clusters:c.length,mixed:c.filter(g=>new Set(g.map(i=>data[i].group)).size>1).length,maxSize:Math.max(...c.map(x=>x.length)),pairs:count(touch,"G",r=>c.some(g=>g.includes(r.i)&&g.includes(r.j))),members:c});
 graph[a]={edge:count(touch,"G",edge),connected:describe(comps),complete:describe(complete)};
 }
 return {inventory:{images:51,dev:16,inspected:25,new:10,pairs:rows.length,newTouchPairs:touch.length,priorExact},arms,fit,thresholds,weights,summary,ranking,graph,rows};
}
