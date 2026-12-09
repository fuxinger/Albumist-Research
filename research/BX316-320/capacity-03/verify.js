// Independent integer-vector and rank replay. Does not rerun model inference.
function verify(z,data,prior,names){
 const assert=(p,m)=>{if(!p)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),near=(a,b)=>Math.abs(a-b)<1e-12;
 const albums=["architecture","birds","scenery","wildlife"],arms=["embedding-pooled","embedding-album","class-pooled","class-album"];
 const cls={architecture:[438,484,498,501,664,699],birds:[],scenery:[971,973,974,975,976,977,978,979,980,981],wildlife:[]};
 for(let k=1;k<=398;k++){cls.wildlife.push(k);if(k>=8&&k<=25||k>=81&&k<=101||k>=128&&k<=147)cls.birds.push(k)}
 assert(eq(z.albums,albums)&&eq(z.arms,arms)&&eq(z.classes,cls),"task contract");
 assert(data.length===35&&new Set(data.map(x=>x.id)).size===35&&names.length===1001,"inventory");
 const tail=[
 ["Eurasian eagle-owl, Almaty 02.jpg",["birds","wildlife"]],
 ["Rosaflamingo (juvenil).jpg",["birds","wildlife"]],
 ["Rotfuchs (Mai 2025) 1.jpg",["wildlife"]],
 ["Male Phidippus putnami 01 cropped.jpg",["wildlife"]],
 ["Sciurus vulgaris Белка в ЦПКиО Санкт-Петербург 2026 02.jpg",["wildlife"]],
 ["Rivinletto Light Haukipudas Oulu 20140406.JPG",["architecture"]],
 ["Kullens fyr.jpg",["architecture"]],
 ["Beech and ferns in Gullmarsskogen.jpg",["scenery"]]];
 const labels=prior.labels.map(a=>a.filter(x=>albums.includes(x)).sort()).concat(tail.map(x=>x[1]));
 assert(data.slice(27).every((x,i)=>x.file===tail[i][0])&&eq(labels,z.labels),"label inventory");
 const seed={};for(let a of albums)seed[a]=data.slice(0,27).map((_,i)=>i).filter(i=>labels[i].includes(a));assert(eq(seed,z.seeds),"seed inventory");
 for(let i=0;i<35;i++){let x=data[i];assert(x.embedding.length===512&&x.logits.length===1001&&x.embedding.concat(x.logits).every(v=>Number.isInteger(v)&&v>=0&&v<=255),"tensor");let best=x.logits.map((q,k)=>({k,q,label:names[k]})).sort((a,b)=>b.q-a.q||a.k-b.k).slice(0,5);assert(eq({i,classes:best},z.top[i]),"top5")}
 const dot=(x,y)=>x.reduce((a,v,i)=>a+v*y[i],0),vectors=data.map(x=>x.embedding.map(v=>v-x.embedding_zero));let scores=0,ranks=0,cells=0;const seen=new Set();
 for(let r of z.cells){let i=r.i,a=r.album,key=i+":"+a;assert(i>=0&&i<35&&albums.includes(a)&&!seen.has(key),"cell");seen.add(key);assert(r.split===(i<27?"dev":"new")&&r.truth===labels[i].includes(a),"truth");
 let support=seed[a].filter(j=>j!==i);assert(eq(r.support.map(x=>x.j),support),"seed leakage");
 let values=[];for(let p of r.support){let x=vectors[i],y=vectors[p.j],v=dot(x,y)/Math.sqrt(dot(x,x)*dot(y,y));assert(near(p.cosine,Math.max(0,Math.min(1,v))),"cosine");values.push(v);scores++}
 assert(values.length?near(r.embedding,Math.min(1,Math.max(...values))):r.embedding===null,"max support");
 let log=data[i].logits,m=cls[a],best=log[m.reduce((k,j)=>log[j]>log[k]?j:k,m[0])],outside=log.filter((v,k)=>!m.includes(k)).sort((x,y)=>y-x);let rank=1;while(rank-1<outside.length&&outside[rank-1]>=best)rank++;
 assert(rank===r.classRank&&near(1/rank,r.classScore)&&eq(m.filter(k=>log[k]===best),r.bestClasses),"class rank");ranks++;cells++;
 }
 assert(cells===140&&z.cells.filter(r=>r.split==="new"&&r.truth).length===10,"cell inventory");
 const count=(rs,pred)=>{let p=rs.filter(r=>r.truth),n=rs.filter(r=>!r.truth),tp=p.filter(pred).length,fp=n.filter(pred).length;return {tp,fp,tn:n.length-fp,fn:p.length-tp}};
 let gridRows=0,decisions=0,summaries=0;
 for(let arm of arms){let kind=arm.startsWith("embedding")?"embedding":"classScore",scopes=arm.endsWith("pooled")?["all"]:albums,grid=kind==="embedding"?Array.from({length:20},(_,i)=>(i+1)/20):[1,2,3,5,10,20,50,100,200,500,1000].map(n=>1/n);
 for(let a of scopes){let d=z.cells.filter(r=>r.split==="dev"&&(a==="all"||r.album===a)&&r[kind]!==null),best=null;for(let [j,t] of grid.entries()){let c=count(d,r=>r[kind]>=t),row={t,...c};assert(eq(row,z.fit[arm][a][j]),"fit");if(c.fp*20<=c.fp+c.tn&&(!best||c.tp>best.tp||c.tp===best.tp&&t>best.t))best=row;gridRows++}assert(z.thresholds[arm][a]===(best?best.t:1.01),"threshold")}
 for(let mode of ["raw","bird-closure"]){let ds=z.details.find(d=>d.arm===arm&&d.mode===mode).queries,chosen=[];
 for(let i=27;i<35;i++){let set=new Set();for(let r of z.cells.filter(r=>r.i===i)){let t=z.thresholds[arm][arm.endsWith("pooled")?"all":r.album];if(r[kind]!==null&&r[kind]>=t)set.add(r.album)}if(mode==="bird-closure"&&set.has("birds"))set.add("wildlife");let selected=[...set].sort(),x={i,selected,truth:labels[i],exact:eq(selected,labels[i])};assert(eq(x,ds.find(d=>d.i===i)),"decision");chosen.push(x);decisions++}
 let test=z.cells.filter(r=>r.split==="new"),pred=r=>chosen.find(x=>x.i===r.i).selected.includes(r.album),multi=chosen.filter(x=>x.truth.length>1);
 let a={...count(test,pred),exact:chosen.filter(x=>x.exact).length,abstained:chosen.filter(x=>!x.selected.length).length,multiAllTrue:multi.filter(x=>x.truth.every(t=>x.selected.includes(t))).length,multiQueries:multi.length,perAlbum:Object.fromEntries(albums.map(a=>[a,count(test.filter(r=>r.album===a),pred)]))};
 assert(eq(a,z.summary[arm][mode]),"summary");summaries++;
 }}
 return {images:35,logit_range_values:35035,embedding_range_values:17920,cells,seed_cosines:scores,class_ranks:ranks,calibration_rows:gridRows,query_decisions:decisions,summary_records:summaries,scope:"Independent stored tensor and score replay, not independent official-model inference or user-intent truth"};
}
