// Independent verifier for typed evidence routing, based on frozen scores.
function checkRouting(prior,r,data){
 const check=(v,m)=>{if(!v)throw Error(m)},near=(a,b)=>typeof a==="number"&&typeof b==="number"&&Math.abs(a-b)<1e-12;
 const groups=["g005","g010","g011"].map(g=>data.filter(x=>x.group===g));
 const altered=groups.map(g=>g[0].id);check(JSON.stringify(altered)===JSON.stringify(r.swapped),"changed IDs");
 const swap=Object.fromEntries(altered.map((x,i)=>[x,groups[(i+1)%3][0].title]));
 function strings(s){let t=s.normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();return [t.split(" ").filter(Boolean),Array.from({length:Math.max(0,t.length-2)},(_,i)=>t.substring(i,i+3))].map(a=>[...new Set(a)])}
 function similarity(a,b){let p=strings(a),q=strings(b);let z=0;for(let i=0;i<2;i++){let common=p[i].filter(x=>q[i].includes(x)).length,union=p[i].length+q[i].length-common;z+=union?common/union/2:0}return z}
 let n=0,values=0,decisions=0,aggregates=0;const seen=new Set(),pmap=new Map(prior.rows.filter(x=>x.split==="challenge").map(x=>[x.i+":"+x.j,x]));
 for(const x of r.rows){
  const k=x.i+":"+x.j,p=pmap.get(k);check(p&&!seen.has(x.mode+k)&&["original","missing","individual_corruption"].includes(x.mode),"row");seen.add(x.mode+k);
  check(JSON.stringify(x.truth)===JSON.stringify(p.truth),"label");
  const a=data[x.i],b=data[x.j];let t=x.mode==="missing"?null:x.mode==="original"?p.full.title:similarity(swap[a.id]??a.title,swap[b.id]??b.title);
  check(t===null?x.title===null:near(t,x.title),"title");check(near(p.full.visual,x.visual),"visual");check(near(t===null?x.visual:(t+x.visual)/2,x.fusion),"fusion");values+=3;
  for(const kind of ["L","G"]){
   const raw=x.raw[kind],final=x.dec[kind],v=x.visual>=prior.thresholds.visual[kind],tt=t!==null&&t>=prior.thresholds.title[kind],f=x.fusion>=prior.thresholds[t===null?"visual":"fusion"][kind];
   check(raw.visual===v&&raw.title===tt&&raw.fusion===f&&raw.level===Number(v)+Number(tt),"raw");
   for(const arm of ["visual","title","fusion"])check(final[arm]===(raw[arm]||(kind==="G"&&x.raw.L[arm])),"closure "+arm);
   check(final.level===(kind==="G"?Math.max(raw.level,x.raw.L.level):raw.level),"level closure");
   if(t===null)check(final.level<2,"missing corroboration");
   decisions+=8;
  }n++;
 }
 check(n===315,"count");
 for(const mode of ["original","missing","individual_corruption"])for(const kind of ["L","G"]){
  const rows=r.rows.filter(x=>x.mode===mode),s=r.summary[mode][kind];
  for(const [arm,pred] of [["title",x=>x.dec[kind].title],["fusion",x=>x.dec[kind].fusion],["visual",x=>x.dec[kind].visual],["corroborated",x=>x.dec[kind].level===2],["anySupport",x=>x.dec[kind].level>=1]]){
   const pos=rows.filter(x=>x.truth[kind]),neg=rows.filter(x=>!x.truth[kind]);let tp=pos.filter(pred).length,fp=neg.filter(pred).length;check(JSON.stringify({tp,fp,tn:neg.length-fp,fn:pos.length-tp})===JSON.stringify(s[arm]),"aggregate");aggregates++;
  }
  check(s.singleSource.correct===rows.filter(x=>x.truth[kind]&&x.dec[kind].level===1).length&&s.singleSource.incorrect===rows.filter(x=>!x.truth[kind]&&x.dec[kind].level===1).length,"suggestions");aggregates++;
  for(const [arm,pred] of [["title",x=>x.title],["fusion",x=>x.fusion],["corroborated",x=>x.level===2],["anySupport",x=>x.level>=1]]){check(s.closureAddedFalse[arm]===rows.filter(x=>!x.truth[kind]&&pred(x.dec[kind])&&!pred(x.raw[kind])).length,"closure statistic");aggregates++}
 }
 return {rows:n,score_values:values,decision_fields:decisions,aggregate_records:aggregates,scope:"Independent stored-score/decision replay; not independent new images."};
}
