function evaluate(data,prior,names){
 const albums=["architecture","birds","scenery","wildlife"],arms=["embedding-pooled","embedding-album","class-pooled","class-album"];
 const range=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
 const classes={architecture:[438,484,498,501,664,699],birds:[...range(8,25),...range(81,101),...range(128,147)],scenery:[971,973,974,975,976,977,978,979,980,981],wildlife:range(1,398)};
 const fresh={"Eurasian eagle-owl, Almaty 02.jpg":["birds","wildlife"],"Rosaflamingo (juvenil).jpg":["birds","wildlife"],"Rotfuchs (Mai 2025) 1.jpg":["wildlife"],"Male Phidippus putnami 01 cropped.jpg":["wildlife"],"Sciurus vulgaris Белка в ЦПКиО Санкт-Петербург 2026 02.jpg":["wildlife"],"Rivinletto Light Haukipudas Oulu 20140406.JPG":["architecture"],"Kullens fyr.jpg":["architecture"],"Beech and ferns in Gullmarsskogen.jpg":["scenery"]};
 if(data.length!==35||new Set(data.map(x=>x.id)).size!==35||prior.labels.length!==27||names.length!==1001||data.slice(27).some(x=>!fresh[x.file]))throw Error("inventory");
 const labels=data.map((x,i)=>(i<27?prior.labels[i].filter(k=>albums.includes(k)):fresh[x.file]).slice().sort());
 const seeds=Object.fromEntries(albums.map(a=>[a,labels.slice(0,27).flatMap((ls,i)=>ls.includes(a)?[i]:[])]));
 const vectors=data.map(x=>x.embedding.map(v=>(v-x.embedding_zero)*x.embedding_scale));
 function cosine(a,b){let ab=0,aa=0,bb=0;for(let i=0;i<a.length;i++){ab+=a[i]*b[i];aa+=a[i]*a[i];bb+=b[i]*b[i]}if(!(aa>0&&bb>0))throw Error("norm");return Math.min(1,Math.max(0,ab/Math.sqrt(aa*bb)))}
 let cells=[],top=[];
 for(let i=0;i<data.length;i++){let x=data[i],log=x.logits;if(log.length!==1001||log.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("logit");
 top.push({i,classes:log.map((q,k)=>({k,q,label:names[k]})).sort((a,b)=>b.q-a.q||a.k-b.k).slice(0,5)});
 for(let album of albums){let ids=seeds[album].filter(j=>j!==i),support=ids.map(j=>({j,cosine:cosine(vectors[i],vectors[j])}));let s=classes[album],best=Math.max(...s.map(k=>log[k])),rank=1+log.reduce((n,q,k)=>n+(!s.includes(k)&&q>=best?1:0),0);
 cells.push({i,album,split:i<27?"dev":"new",truth:labels[i].includes(album),support,embedding:support.length?Math.max(...support.map(x=>x.cosine)):null,classRank:rank,classScore:1/rank,bestClasses:s.filter(k=>log[k]===best)});
 }}
 const counts=(rr,pred)=>{let z={tp:0,fp:0,tn:0,fn:0};for(let r of rr)z[pred(r)?(r.truth?"tp":"fp"):(r.truth?"fn":"tn")]++;return z};
 const fit={},thresholds={};
 for(let arm of arms){let kind=arm.startsWith("embedding")?"embedding":"classScore",scopes=arm.endsWith("pooled")?["all"]:albums;fit[arm]={};thresholds[arm]={};
 let grid=kind==="embedding"?Array.from({length:20},(_,i)=>(i+1)/20):[1,2,3,5,10,20,50,100,200,500,1000].map(x=>1/x);
 for(let scope of scopes){let d=cells.filter(r=>r.split==="dev"&&(scope==="all"||r.album===scope)&&r[kind]!==null),rows=grid.map(t=>({t,...counts(d,r=>r[kind]>=t)}));
 let best=rows.filter(x=>x.fp*20<=x.fp+x.tn).sort((a,b)=>b.tp-a.tp||b.t-a.t)[0];fit[arm][scope]=rows;thresholds[arm][scope]=best?.t??1.01}}
 const test=cells.filter(r=>r.split==="new"),summary={},details=[];
 for(let arm of arms){let kind=arm.startsWith("embedding")?"embedding":"classScore",scope=r=>arm.endsWith("pooled")?"all":r.album;
 const raw=r=>r[kind]!==null&&r[kind]>=thresholds[arm][scope(r)];
 for(let mode of ["raw","bird-closure"]){const ds=[];for(let i=27;i<35;i++){let selected=test.filter(r=>r.i===i&&raw(r)).map(r=>r.album).sort();if(mode==="bird-closure"&&selected.includes("birds")&&!selected.includes("wildlife"))selected.push("wildlife");selected.sort();ds.push({i,selected,truth:labels[i],exact:JSON.stringify(selected)===JSON.stringify(labels[i])})}
 const pred=r=>ds.find(x=>x.i===r.i).selected.includes(r.album);
 const multi=ds.filter(x=>x.truth.length>1);
 const z={...counts(test,pred),exact:ds.filter(x=>x.exact).length,abstained:ds.filter(x=>!x.selected.length).length,multiAllTrue:multi.filter(x=>x.truth.every(t=>x.selected.includes(t))).length,multiQueries:multi.length,perAlbum:Object.fromEntries(albums.map(a=>[a,counts(test.filter(r=>r.album===a),pred)]))};
 (summary[arm]??={})[mode]=z;details.push({arm,mode,queries:ds});
 }}
 return {inventory:{images:35,dev:27,new:8,albums:4,devCells:108,testCells:32},albums,arms,classes,labels,seeds,thresholds,fit,summary,details,cells,top};
}
