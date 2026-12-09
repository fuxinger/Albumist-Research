function evaluate(data,prior){
 const cats=["airplane","automobile","bird","cat","deer","dog","frog","horse","ship","truck"],ids=["0000","0137","0509","0911"],albums=["birds","wildlife"],animal=new Set(["bird","cat","deer","dog","frog","horse"]);
 const expected=ids.flatMap(i=>cats.map(c=>"test/"+c+"/"+i+".jpg"));
 if(data.length!==40||JSON.stringify(data.map(x=>x.path))!==JSON.stringify(expected)||new Set(data.map(x=>x.sha256)).size!==40)throw Error("inventory");
 let cells=[],details=[],summary={};
 for(let model of ["small","half"]){
  const p=prior[model],sets=p.classes,thresholds=p.thresholds;
  if(JSON.stringify(sets.birds)!==JSON.stringify(prior.small.classes.birds)||JSON.stringify(sets.wildlife)!==JSON.stringify(prior.small.classes.wildlife))throw Error("class mapping");
  for(let x of data){const category=x.path.split("/")[1],q=x.outputs[model].logits;
   if(x.width!==32||x.height!==32||q.length!==1001||q.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("shape");
   for(let a of albums){const set=sets[a],best=Math.max(...set.map(k=>q[k]));let rank=1+q.reduce((n,v,k)=>n+(!set.includes(k)&&v>=best?1:0),0);
    cells.push({model,path:x.path,category,album:a,truth:a==="birds"?category==="bird":animal.has(category),rank,score:1/rank});
   }
  }
  const own=cells.filter(x=>x.model===model);summary[model]={};
  for(let arm of ["class-pooled","class-album"]){for(let mode of ["raw","bird-closure"]){
   const accepted=r=>r.score>=thresholds[arm][arm==="class-pooled"?"all":r.album];
   const decisions=data.map(x=>{const rr=own.filter(r=>r.path===x.path),truth=rr.filter(r=>r.truth).map(r=>r.album),selected=rr.filter(accepted).map(r=>r.album);if(mode==="bird-closure"&&selected.includes("birds")&&!selected.includes("wildlife"))selected.push("wildlife");return {path:x.path,truth,selected,exact:JSON.stringify(truth)===JSON.stringify(selected)}});
   const pred=r=>decisions.find(d=>d.path===r.path).selected.includes(r.album);
   const counts=rr=>{let z={tp:0,fp:0,tn:0,fn:0};for(let r of rr)z[pred(r)?(r.truth?"tp":"fp"):(r.truth?"fn":"tn")]++;return z};
   summary[model][arm+":"+mode]={...counts(own),exact:decisions.filter(x=>x.exact).length,abstained:decisions.filter(x=>!x.selected.length).length,perAlbum:Object.fromEntries(albums.map(a=>[a,counts(own.filter(r=>r.album===a))])),perCategory:Object.fromEntries(cats.map(c=>[c,counts(own.filter(r=>r.category===c))]))};
   details.push({model,arm,mode,decisions});
  }}
 }
 return {inventory:{images:40,actualInferences:80,cellsPerModel:80,positivePerModel:28,negativePerModel:52},cells,details,summary};
}
