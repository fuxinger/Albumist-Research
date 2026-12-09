function route(prior,data,title){
 const groups=["g005","g010","g011"].map(g=>data.filter(x=>x.group===g));
 if(groups.some(x=>x.length!==5))throw Error("group inventory");
 const swapped=new Map(groups.map((g,i)=>[g[0].id,groups[(i+1)%3][0].title]));
 const rows=[],summary={};
 const counts=(rs,kind,pred)=>{let z={tp:0,fp:0,tn:0,fn:0};for(const r of rs){const p=pred(r),t=r.truth[kind];z[p?(t?"tp":"fp"):(t?"fn":"tn")]++}return z};
 for(const mode of ["original","missing","individual_corruption"]){
  const rs=[];
  for(const r of prior.rows.filter(x=>x.split==="challenge")){
   let a=data[r.i],b=data[r.j],v=r.full.visual,t=mode==="missing"?null:mode==="original"?r.full.title:title(swapped.get(a.id)??a.title,swapped.get(b.id)??b.title);
   let f=t===null?v:(t+v)/2,dec={};
   for(const k of ["L","G"]){
    let vp=v>=prior.thresholds.visual[k],tp=t!==null&&t>=prior.thresholds.title[k];
    dec[k]={visual:vp,title:tp,fusion:f>=prior.thresholds[t===null?"visual":"fusion"][k],level:vp&&tp?2:vp||tp?1:0};
   }
   const raw=JSON.parse(JSON.stringify(dec));
   for(const arm of ["visual","title","fusion"])dec.G[arm]=dec.G[arm]||dec.L[arm];
   dec.G.level=Math.max(dec.G.level,dec.L.level);
   rs.push({mode,i:r.i,j:r.j,truth:r.truth,visual:v,title:t,fusion:f,raw,dec});
  }
  rows.push(...rs);summary[mode]={};
  for(const k of ["L","G"]){
   let x={};
   for(const arm of ["title","fusion","visual"])x[arm]=counts(rs,k,r=>r.dec[k][arm]);
   x.corroborated=counts(rs,k,r=>r.dec[k].level===2);
   x.anySupport=counts(rs,k,r=>r.dec[k].level>=1);
   x.singleSource={correct:rs.filter(r=>r.truth[k]&&r.dec[k].level===1).length,incorrect:rs.filter(r=>!r.truth[k]&&r.dec[k].level===1).length};
   x.closureAddedFalse={title:rs.filter(r=>!r.truth[k]&&r.dec[k].title&&!r.raw[k].title).length,fusion:rs.filter(r=>!r.truth[k]&&r.dec[k].fusion&&!r.raw[k].fusion).length,corroborated:rs.filter(r=>!r.truth[k]&&r.dec[k].level===2&&r.raw[k].level!==2).length,anySupport:rs.filter(r=>!r.truth[k]&&r.dec[k].level>=1&&r.raw[k].level===0).length};
   summary[mode][k]=x;
  }
 }
 return {scope:"Exploratory reused challenge; no independent holdout, no authorization or actual merge",swapped:[...swapped.keys()],rows,summary};
}
