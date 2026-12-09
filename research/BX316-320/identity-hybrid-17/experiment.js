// Real image feature replay + constructed group revision; never uses label/id as model feature.
function experiment(source){
 const rows=source.rows,groups=[[0,1,2,3],[4,5,6,7],[8,9,10,11],[12,13,14,15],[16,17,18,19,20],[21,22,23,24,25],[26,27,28,29,30],[31,32,33,34,35],[36,37,38,39,40],[41,42,43,44,45],[46,47,48,49,50]];
 const split={dev:[0,1,2,3],val:[4,5,6],test:[7,8,9,10]};
 const M=Array.from({length:51},()=>Array(51));for(const r of rows){M[r.i][r.j]=M[r.j][r.i]=r.scores}
 for(let i=0;i<51;i++)M[i][i]={dct:1,visual:1,mobile:1};
 for(const r of rows)if(r.truth.G!==groups.some(g=>g.includes(r.i)&&g.includes(r.j)))throw Error("family mapping");
 function rng(seed){let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}}
 function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
 const regimes=["clean","partial","changed_ids","alias","combined","disjoint_views"];
 function make(sp,seed,reg){const r=rng(seed),fs=shuffle(split[sp],r),prior=fs.slice(0,2),cur=shuffle(fs.slice(0,3),r);
 function obs(f,side){let g=groups[f],order=shuffle(g,r),n=reg==="partial"||reg==="combined"?2:Math.min(3,g.length);if(reg==="disjoint_views"){order=side===0?g.slice(0,2):g.slice(2);n=2}let pics=order.slice(0,n);let ids=pics.map(i=>String(i));if((reg==="changed_ids"||reg==="combined")&&side===1)ids=ids.map((v,i)=>r()<.75?"new"+seed+"-"+f+"-"+i:v);if(reg==="alias"||reg==="combined")ids=ids.map(v=>r()<.6?"alias"+Math.floor(r()*2):v);return {pics,ids:[...new Set(ids)]}}
 return {sp,seed,reg,old:prior.map(f=>obs(f,0)),now:cur.map(f=>obs(f,1)),truth:cur.map(f=>prior.indexOf(f))}}
 function features(c,i,j){const a=c.now[i],b=c.old[j],A=new Set(a.ids),B=new Set(b.ids),U=new Set([...A,...B]);const w=x=>1/c.old.filter(z=>z.ids.includes(x)).length;let inter=[...A].filter(x=>B.has(x)),jacc=inter.length/U.size,weighted=inter.reduce((s,x)=>s+w(x),0)/[...U].reduce((s,x)=>s+(c.old.some(z=>z.ids.includes(x))?w(x):1),0);
 const sim=k=>{let x=a.pics.map(p=>Math.max(...b.pics.map(q=>M[p][q][k]))),y=b.pics.map(q=>Math.max(...a.pics.map(p=>M[p][q][k])));return (x.reduce((s,v)=>s+v,0)/x.length+y.reduce((s,v)=>s+v,0)/y.length)/2};
 return [jacc,weighted,inter.length/Math.min(A.size,B.size),sim("dct"),sim("visual"),sim("mobile")]}
 const cases={};for(const [sp,base] of Object.entries({dev:710000,val:720000,test:730000})){cases[sp]=regimes.flatMap((reg,k)=>Array.from({length:120},(_,i)=>make(sp,base+k*1000+i,reg)))}
 for(const cs of Object.values(cases))for(const c of cs)c.x=c.now.map((_,i)=>c.old.map((_,j)=>features(c,i,j)));
 const sigmoid=z=>1/(1+Math.exp(-Math.max(-40,Math.min(40,z))));
 function train(cols){let w=Array(cols.length+1).fill(0),data=cases.dev.flatMap(c=>c.x.flatMap((row,i)=>row.map((x,j)=>({x:[1,...cols.map(k=>x[k])],y:Number(c.truth[i]===j)}))));for(let ep=0;ep<500;ep++){let g=w.map(()=>0);for(const {x,y} of data){let d=sigmoid(x.reduce((s,v,k)=>s+v*w[k],0))-y;for(let k=0;k<w.length;k++)g[k]+=d*x[k]}w=w.map((v,k)=>v-.8*(g[k]/data.length+(k?0.002*v:0)))}return {cols,w}}
 const ml=train([0,1,2,3,4,5]),classical=train([0,1,2,3,4]),neural=train([5]);const models={hybrid:ml,learned_classical:classical,learned_neural:neural};
 const score=(a,x)=>a==="jaccard"?x[0]:a==="weighted"?x[1]:a==="visual"?x[4]:a==="mobile"?x[5]:a==="equal_fusion"?(x[1]+x[4]+x[5])/3:sigmoid(models[a].w[0]+models[a].cols.reduce((s,k,i)=>s+x[k]*models[a].w[i+1],0));
 // Enumerate all partial injective mappings (3 current, 2 history), allowing abstention.
 const assignments=[];for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let c=-1;c<2;c++){let z=[a,b,c].filter(x=>x>=0);if(new Set(z).size===z.length)assignments.push([a,b,c])}
 function decide(mat,t,margin){let ranked=assignments.filter(a=>a.every((j,i)=>j<0||mat[i][j]>=t)).map(a=>({a,s:a.reduce((s,j,i)=>s+(j<0?0:mat[i][j]-t+1e-10),0)})).sort((a,b)=>b.s-a.s);let best=ranked[0];return best.a.map((j,i)=>{if(j<0)return -1;let alt=ranked.find(a=>a.a[i]!==j);return best.s-(alt?.s??0)>margin+1e-9?j:-1})}
 const arms=["jaccard","weighted","visual","mobile","equal_fusion","learned_classical","learned_neural","hybrid"];
 function metrics(cs,a,t,m){let correct=0,wrong=0,miss=0;for(const c of cs){let pred=decide(c.x.map(row=>row.map(x=>score(a,x))),t,m);for(let i=0;i<3;i++){if(pred[i]>=0){if(pred[i]===c.truth[i])correct++;else wrong++}if(c.truth[i]>=0&&pred[i]!==c.truth[i])miss++}}return {correct,wrong,miss,accepted:correct+wrong,error:correct+wrong?wrong/(correct+wrong):null,recall:correct/(2*cs.length)}}
 const selected={},calibration={},summary={},decisions={};for(const a of arms){let grid=[];for(let k=0;k<=20;k++)for(const m of [0,.025,.05,.1,.2]){let t=k/20;grid.push({t,m,...metrics(cases.val,a,t,m)})}calibration[a]=grid;let feasible=grid.filter(x=>x.accepted&&x.error<=.01);let pick=feasible.sort((x,y)=>y.correct-x.correct||x.wrong-y.wrong||y.t-x.t||y.m-x.m)[0];selected[a]=pick??{t:1,m:1,correct:0,wrong:0,accepted:0,error:null,recall:0};summary[a]={};for(const sp of ["val","test"]){let {t,m}=selected[a];summary[a][sp]={all:metrics(cases[sp],a,t,m),regimes:Object.fromEntries(regimes.map(r=>[r,metrics(cases[sp].filter(c=>c.reg===r),a,t,m)]))}}decisions[a]=cases.test.map(c=>decide(c.x.map(row=>row.map(x=>score(a,x))),selected[a].t,selected[a].m))}
 const fixed={};for(const a of arms){const {t,m}=selected[a];fixed[a]=cases.test.map(c=>c.x.map(row=>row.map(x=>score(a,x))))}
 return {sourceRows:rows.length,groups,split,regimes,caseCounts:Object.fromEntries(Object.entries(cases).map(([k,v])=>[k,v.length])),assignmentCount:assignments.length,models,selected,summary,calibration,testCases:cases.test.map(({x,...c})=>c),decisions,testScores:fixed}
}
