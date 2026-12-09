// Post-result diagnostic, not holdout selection. Independent geometry audit and fixed corroboration.
function audit(z,featureBatches){
 const images=featureBatches.flatMap(x=>x.data),probes=[[40,32],[120,32],[40,96],[120,96]],project=(h,x,y)=>{const w=h[6]*x+h[7]*y+h[8];return [(h[0]*x+h[1]*y+h[2])/w,(h[3]*x+h[4]*y+h[5])/w]},dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),cell=(x,y)=>Math.min(3,Math.max(0,Math.floor(x/40)))+4*Math.min(3,Math.max(0,Math.floor(y/32)));
 const counts={pairCount:0,matchRows:0,similarityResiduals:0,projectiveResiduals:0,hammingChecks:0,inverseChecks:0},out=[];
 for(const pair of z.pairs){
 const a=images[pair.i],b=images[pair.j],truth=a.sequence===b.sequence?"positive":a.site!==b.site?"negative":"unknown";
 if(pair.truth!==truth||pair.adjacent!==(truth==="positive"&&pair.j===pair.i+1))throw Error("label");
 counts.pairCount++;
 for(const [k,arm] of Object.entries(pair.arms)){
 const seenI=new Set(),seenJ=new Set();for(const r of arm.rows){if(![r.x,r.y,r.u,r.v].every(Number.isFinite))throw Error("nonfinite");if(k==="orb"||k==="ratio"){let d=0;for(let t=0;t<32;t++)for(let bit=0;bit<8;bit++)d+=((a.keypoints[r.i].d[t]>>bit)&1)!==((b.keypoints[r.j].d[t]>>bit)&1)?1:0;if(d!==r.d||seenI.has(r.i)||seenJ.has(r.j))throw Error("Hamming/MNN");seenI.add(r.i);seenJ.add(r.j);counts.hammingChecks++}counts.matchRows++}
 const s=arm.similarity;let n=0,err=0,sc=new Set();
 if(s.m)for(const r of arm.rows){let [A,B,C,D]=s.m;let d=dist([A*r.x-B*r.y+C,B*r.x+A*r.y+D],[r.u,r.v]);if(d<=8){n++;err+=d;sc.add(cell(r.x,r.y))}counts.similarityResiduals++}
 if(n!==s.n||Math.abs(err-s.err)>1e-7||sc.size!==s.sourceCells||s.accept!==(n>=12&&sc.size>=4))throw Error("similarity recount");
 const p=arm.projective;let pn=0,pe=0,src=new Set(),dst=new Set();
 if(p.h){let product=Array.from({length:9},(_,i)=>[0,1,2].reduce((t,j)=>t+p.h[3*Math.floor(i/3)+j]*p.inv[3*j+i%3],0));if(product.some((v,i)=>Math.abs(v-(i%4===0?1:0))>1e-7))throw Error("inverse");counts.inverseChecks++;
 for(const r of arm.rows){let d=Math.max(dist(project(p.h,r.x,r.y),[r.u,r.v]),dist(project(p.inv,r.u,r.v),[r.x,r.y]));if(d<=4){pn++;pe+=d;src.add(cell(r.x,r.y));dst.add(cell(r.u,r.v))}counts.projectiveResiduals++}}
 if(pn!==p.n||Math.abs(pe-p.err)>1e-7||src.size!==p.sourceCells||dst.size!==p.targetCells||p.accept!==(pn>=12&&src.size>=4&&dst.size>=4))throw Error("projective recount");
 }
 const o=pair.arms.orb.projective,x=pair.arms.xfeat.projective,r=pair.arms.ratio;
 const delta=o.h&&x.h?Math.max(...probes.map(([u,v])=>dist(project(o.h,u,v),project(x.h,u,v)))):null;
 const support=o.accept&&x.accept&&delta!==null&&delta<=8;
 const strict=r.similarity.accept||r.projective.accept;
 out.push({i:pair.i,j:pair.j,truth,adjacent:pair.adjacent,delta,support,strict,union:strict||support,and:strict&&x.accept,naiveUnion:strict||x.accept});
 }
 const totals={};for(const k of ["support","strict","union","and","naiveUnion"])totals[k]=Object.fromEntries(["positive","negative","unknown"].map(t=>[t,out.filter(x=>x.truth===t&&x[k]).length]));
 return {counts,totals,pairs:out};
}
