function relative(p){
 const rows=[],fit={},selected={},summary={};
 const count=(rs,f)=>{let z={tp:0,fp:0,tn:0,fn:0};for(let r of rs){let b=f(r);z[b?(r.truth?"tp":"fp"):(r.truth?"fn":"tn")]++}return z};
 for(let arm of p.arms){
 let rs=[];for(let i=0;i<27;i++){let cells=p.cells.filter(x=>x.i===i&&x.scores[arm]!==null),best=Math.max(...cells.map(x=>x.scores[arm]));for(let c of cells)rs.push({arm,i,album:c.album,truth:c.truth,gap:best-c.scores[arm]})}
 let dev=rs.filter(x=>x.i<19),test=rs.filter(x=>x.i>=19);
 fit[arm]=[-1,0,.025,.05,.075,.1,.15,.2,.3].map(gap=>({gap,...count(dev,x=>x.gap<=gap)}));
 selected[arm]=fit[arm].filter(x=>x.fp*20<=x.fp+x.tn).sort((x,y)=>y.tp-x.tp||x.gap-y.gap)[0].gap;
 let t=selected[arm],queries=[];for(let i=19;i<27;i++){let pred=test.filter(x=>x.i===i&&x.gap<=t).map(x=>x.album).sort(),truth=p.labels[i];queries.push({i,pred,truth,exact:JSON.stringify(pred)===JSON.stringify(truth)})}
 summary[arm]={...count(test,x=>x.gap<=t),exact:queries.filter(x=>x.exact).length,coverage:queries.filter(x=>x.pred.length).length,queries};rows.push(...rs)
 }return {rows,fit,selected,summary};
}
