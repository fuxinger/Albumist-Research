function verify(result,data,prior){
 const eq=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m)};
 const albums=["birds","wildlife"],animal=["bird","cat","deer","dog","frog","horse"],cats=["airplane","automobile","bird","cat","deer","dog","frog","horse","ship","truck"],ids=["0000","0137","0509","0911"];
 eq(data.map(x=>x.path),ids.flatMap(i=>cats.map(c=>"test/"+c+"/"+i+".jpg")),"paths");if(new Set(data.map(x=>x.sha256)).size!==40)throw Error("distinct source hashes");
 let ranks=0,decisions=0,summaryRecords=0;
 const counts=(rr)=>{let z={tp:0,fp:0,tn:0,fn:0};for(let r of rr){if(r.pred)z[r.truth?"tp":"fp"]++;else z[r.truth?"fn":"tn"]++}return z};
 for(const model of ["small","half"]){
  let rr=[];
  for(const d of data){let q=d.outputs[model].logits,category=d.path.split("/")[1];if(q.length!==1001||q.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("logits");
   for(let album of albums){let set=new Set(prior[model].classes[album]),sorted=q.map((v,k)=>({v,k})).sort((a,b)=>b.v-a.v||Number(set.has(a.k))-Number(set.has(b.k)));let rank=sorted.findIndex(x=>set.has(x.k))+1;
    const row={model,path:d.path,category,album,truth:album==="birds"?category==="bird":animal.includes(category),rank,score:1/rank};
    eq(row,result.cells.find(x=>x.model===model&&x.path===d.path&&x.album===album),"rank");rr.push(row);ranks++;
   }
  }
  for(let arm of ["class-pooled","class-album"])for(let mode of ["raw","bird-closure"]){
   let cells=[],ds=[];for(const d of data){let rows=rr.filter(r=>r.path===d.path).map(r=>({...r,pred:r.score>=prior[model].thresholds[arm][arm==="class-pooled"?"all":r.album]}));if(mode==="bird-closure"&&rows[0].pred)rows[1].pred=true;cells.push(...rows);let truth=rows.filter(r=>r.truth).map(r=>r.album),selected=rows.filter(r=>r.pred).map(r=>r.album);ds.push({path:d.path,truth,selected,exact:JSON.stringify(truth)===JSON.stringify(selected)});decisions++}
   eq(ds,result.details.find(r=>r.model===model&&r.arm===arm&&r.mode===mode).decisions,"decisions");
   let s={...counts(cells),exact:ds.filter(x=>x.exact).length,abstained:ds.filter(x=>!x.selected.length).length,perAlbum:Object.fromEntries(albums.map(a=>[a,counts(cells.filter(r=>r.album===a))])),perCategory:Object.fromEntries(cats.map(c=>[c,counts(cells.filter(r=>r.category===c))]))};
   eq(s,result.summary[model][arm+":"+mode],"summary");summaryRecords++;
  }
 }
 if(result.cells.length!==160||result.details.length!==8)throw Error("inventory");
 return {images:40,logit_values_range_checked:80080,class_rank_checks:ranks,query_decisions:decisions,summary_records:summaryRecords,scope:"Independent stored-output replay; not a second pixel inference"};
}
