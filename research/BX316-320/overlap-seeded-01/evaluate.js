function evaluate(data,visual){
 const albums=["architecture","birds","hiking-series","scenery","wildlife","winter"],arms=["mobile-max","mobile-top2","visual-max","visual-top2"];
 if(data.length!==27||new Set(data.map(x=>x.id)).size!==27)throw Error("inventory");
 const fresh={
 "Weiblicher Gänsesäger mit Küken.jpg":["birds","wildlife"],
 "Mute swan foraging grass (4).jpg":["birds","wildlife"],
 "Mute swan drinking (4).jpg":["birds","wildlife"],
 "Cygnus cygnus Oulu 20170417 02.jpg":["birds","wildlife"],
 "Taubenturm-mit-Schnee.jpg":["architecture","winter"],
 "Schulberg in Tübingen mit Schnee 2018.jpg":["scenery","winter"],
 "El Coco, Coche Island.JPG":["scenery"],
 "Stångehuvud red granite cliffs 12.jpg":["scenery"]};
 const labels=data.map((x,i)=>{if(i>=19){if(!fresh[x.file])throw Error("new image inventory");return fresh[x.file].slice().sort()}let a=[];if(x.subject==="architecture")a.push("architecture");if(x.file.startsWith("Perisoreus "))a.push("birds");if(x.family)a.push("hiking-series");if(["nature","landscapes"].includes(x.subject))a.push("scenery");if(x.subject==="animals")a.push("wildlife");if(x.file==="Mt Hiei Winter.JPG")a.push("winter");return a.sort()});
 const vec=data.map(x=>x.embedding.map(v=>(v-x.embedding_zero)*x.embedding_scale));
 function cosine(x,y){let ab=0,aa=0,bb=0;for(let k=0;k<x.length;k++){ab+=x[k]*y[k];aa+=x[k]**2;bb+=y[k]**2}if(!(aa>0&&bb>0))throw Error("norm");return Math.min(1,Math.max(0,ab/Math.sqrt(aa*bb)))}
 const seeds=Object.fromEntries(albums.map(a=>[a,labels.slice(0,19).flatMap((ls,i)=>ls.includes(a)?[i]:[])]));
 const cells=[];
 for(let i=0;i<27;i++)for(let album of albums){let ids=seeds[album].filter(j=>j!==i),support=ids.map(j=>({j,mobile:cosine(vec[i],vec[j]),visual:visual(data[i].visual,data[j].visual)}));let scores={};for(let a of arms){let [kind,agg]=a.split("-"),s=support.map(x=>x[kind]).sort((a,b)=>b-a);scores[a]=s.length?(agg==="max"?s[0]:s.slice(0,2).reduce((s,x)=>s+x,0)/Math.min(2,s.length)):null}cells.push({i,album,split:i<19?"dev":"new",truth:labels[i].includes(album),support,scores})}
 const count=(rows,pred)=>{let z={tp:0,fp:0,tn:0,fn:0};for(let r of rows){let p=pred(r);z[p?(r.truth?"tp":"fp"):(r.truth?"fn":"tn")]++}return z};
 const fit={},thresholds={};
 for(let a of arms){let dev=cells.filter(r=>r.split==="dev"&&r.scores[a]!==null),grid=Array.from({length:20},(_,i)=>(i+1)/20).map(t=>({t,...count(dev,r=>r.scores[a]>=t)}));fit[a]=grid;thresholds[a]=grid.filter(x=>x.fp*20<=x.fp+x.tn).sort((x,y)=>y.tp-x.tp||y.t-x.t)[0]?.t??1.01}
 const test=cells.filter(r=>r.split==="new"),details=[],summary={};
 for(let a of [...arms,"oracle"]){summary[a]={};for(let mode of ["multi","single","forced"]){let ds=[];for(let i=19;i<27;i++){let rr=test.filter(r=>r.i===i).map(r=>({album:r.album,s:a==="oracle"?Number(r.truth):r.scores[a]})).sort((x,y)=>y.s-x.s||(x.album<y.album?-1:1)),t=a==="oracle"?.5:thresholds[a],eligible=rr.filter(r=>r.s>=t);let selected=(mode==="multi"?eligible:mode==="single"?eligible.slice(0,1):rr.slice(0,1)).map(r=>r.album).sort();ds.push({i,selected,truth:labels[i],exact:JSON.stringify(selected)===JSON.stringify(labels[i]),allTrue:labels[i].every(x=>selected.includes(x))})}let pred=r=>ds.find(x=>x.i===r.i).selected.includes(r.album),multi=ds.filter(x=>x.truth.length>1);summary[a][mode]={...count(test,pred),exact:ds.filter(x=>x.exact).length,allTrue:ds.filter(x=>x.allTrue).length,multiQueries:multi.length,multiAllTrue:multi.filter(x=>x.allTrue).length,abstained:ds.filter(x=>!x.selected.length).length,perAlbum:Object.fromEntries(albums.map(x=>[x,count(test.filter(r=>r.album===x),pred)]))};details.push({arm:a,mode,queries:ds})}}
 return {inventory:{images:27,dev:19,new:8,albums:6,devCells:114,unscoredDev:cells.filter(x=>x.split==="dev"&&!x.support.length).length,testCells:48},albums,arms,labels,seeds,thresholds,fit,summary,details,cells};
}
