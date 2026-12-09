// Pair evaluation against frozen multiview21 baseline; injected pinned helpers.
function evaluate(items,old,S,G,O,bytes){
 const kp=items.map(x=>{const u=bytes(x.desc),d=new DataView(u.buffer,u.byteOffset,u.byteLength);if(u.length!==x.keypoints.length*64*4||x.used!==77)throw Error("descriptor contract");return x.keypoints.map(([x,y,score],i)=>{const d0=Array.from({length:64},(_,j)=>d.getFloat32(4*(i*64+j),true));const n=Math.hypot(...d0);if(!Number.isFinite(n)||Math.abs(n-1)>1e-6)throw Error("descriptor norm");return {x,y,score,d:d0.map(v=>v/n)}})});
 const pairs=[];let matches=0,scoreChecks=0;
 for(const p of old.pairs){const i=p.i,j=p.j,truth=items[i].sequence===items[j].sequence?"positive":items[i].site!==items[j].site?"negative":"unknown";if(truth!==p.truth)throw Error("label");const arms={};for(const [key,threshold] of [["mnn",-Infinity],["cos82",.82]]){
 const rows=S(kp[i],kp[j],threshold),sim=O.consensus(rows),sc=G.cells(sim.m?rows.filter(r=>O.residual(sim.m,r)<=8):[],"x"),pr=G.projective(rows,810000+i*100+j);
 const seenI=new Set(),seenJ=new Set();for(const r of rows){let score=0;for(let k=0;k<64;k++)score+=kp[i][r.i].d[k]*kp[j][r.j].d[k];if(Math.abs(score-r.score)>1e-12||seenI.has(r.i)||seenJ.has(r.j)||score<=threshold)throw Error("match audit");seenI.add(r.i);seenJ.add(r.j);scoreChecks++}matches+=rows.length;
 if(pr.h){const inliers=rows.filter(r=>G.symError(pr,r)<=4);if(inliers.length!==pr.n||G.cells(inliers,"x")!==pr.sourceCells||G.cells(inliers,"u")!==pr.targetCells||pr.accept!==(pr.n>=12&&pr.sourceCells>=4&&pr.targetCells>=4))throw Error("geometry audit")}
 arms[key]={rows,similarity:{...sim,sourceCells:sc,accept:sim.n>=12&&sc>=4},projective:pr}
 }pairs.push({i,j,truth,arms,baseline:Object.fromEntries(Object.entries(p.arms).map(([k,v])=>[k,{similarity:v.similarity.accept,projective:v.projective.accept}]))})
 }
 const summary={};for(const key of ["mnn","cos82","orb","ratio","xfeat","raw"]){summary[key]={};for(const g of ["similarity","projective"])summary[key][g]=Object.fromEntries(["positive","negative","unknown"].map(t=>[t,pairs.filter(p=>p.truth===t&&(p.arms[key]?p.arms[key][g].accept:p.baseline[key][g])).length]))}
 return {pairs,summary,matches,scoreChecks}
}
