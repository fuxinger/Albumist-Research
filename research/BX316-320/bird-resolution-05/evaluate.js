function evaluate(data,selection,prior){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),variants=["full","tiny","crop"],albums=["birds","wildlife"],models=["small","half"];
 if(data.length!==16||new Set(data.map(x=>x.sha256)).size!==16||!eq(data.map(({id,class:c,path,box})=>({id,class:c,path,box})),selection.selected))throw Error("selection");
 const cells=[],summary={},decisions=[],transitions={};
 for(let m of models){const p=prior[m];summary[m]={};transitions[m]={};
 for(let x of data){
  let [w,h]=x.dimensions.full,[bx,by,bw,bh]=x.box;if(w<32||h<32||!eq(x.dimensions.tiny,[32,32])||!eq(x.dimensions.crop,[Math.min(w,Math.ceil(bx+bw))-Math.max(0,Math.floor(bx)),Math.min(h,Math.ceil(by+bh))-Math.max(0,Math.floor(by))]))throw Error("dimensions");
  for(let v of variants){const q=x.outputs[m][v].logits;if(q.length!==1001||q.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("logits");
   for(let a of albums){let set=p.classes[a],best=Math.max(...set.map(k=>q[k])),rank=1+q.reduce((s,value,k)=>s+(!set.includes(k)&&value>=best?1:0),0);cells.push({model:m,id:x.id,variant:v,album:a,rank,score:1/rank});}
  }
 }
 for(let arm of ["class-pooled","class-album"])for(let closure of [false,true]){
  let key=arm+(closure?":closure":":raw"),d=[];
  for(let x of data)for(let v of variants){let rows=cells.filter(r=>r.model===m&&r.id===x.id&&r.variant===v),selected=rows.filter(r=>r.score>=p.thresholds[arm][arm==="class-pooled"?"all":r.album]).map(r=>r.album);if(closure&&selected.includes("birds")&&!selected.includes("wildlife"))selected.push("wildlife");d.push({id:x.id,variant:v,selected})}
  decisions.push({model:m,key,rows:d});
  summary[m][key]=Object.fromEntries(variants.map(v=>{let r=d.filter(x=>x.variant===v);return [v,{birds:r.filter(x=>x.selected.includes("birds")).length,wildlife:r.filter(x=>x.selected.includes("wildlife")).length,both:r.filter(x=>x.selected.length===2).length,abstained:r.filter(x=>x.selected.length===0).length}]}));
  transitions[m][key]={};
  for(let v of ["tiny","crop"])for(let a of albums){let rows=data.map(x=>({id:x.id,full:d.find(r=>r.id===x.id&&r.variant==="full").selected.includes(a),other:d.find(r=>r.id===x.id&&r.variant===v).selected.includes(a)}));transitions[m][key][v+":"+a]={retained:rows.filter(r=>r.full&&r.other).length,lost:rows.filter(r=>r.full&&!r.other).map(r=>r.id),gained:rows.filter(r=>!r.full&&r.other).map(r=>r.id),neither:rows.filter(r=>!r.full&&!r.other).length}}
 }
 }
 return {inventory:{images:16,actualInferences:96,positiveCells:192,negativeCells:0},cells,summary,transitions,decisions};
}
