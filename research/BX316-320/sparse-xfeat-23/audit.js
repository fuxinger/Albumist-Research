// Independent retrospective evidence verifier: recompute complete reciprocal NN matrix and geometry arithmetic.
function audit(result,items,bytes){
 const D=items.map(z=>{const b=bytes(z.desc),v=new DataView(b.buffer,b.byteOffset,b.byteLength);if(z.keypoints.length!==320||b.length!==320*64*4)throw Error("inventory");return z.keypoints.map((p,i)=>{const x=Array.from({length:64},(_,j)=>v.getFloat32((i*64+j)*4,true));const n=Math.sqrt(x.reduce((s,v)=>s+v*v,0));if(Math.abs(n-1)>1e-6)throw Error("norm");return x.map(v=>v/n)})});
 let rows=0,residuals=0,cosine=0,reciprocity=0;const keys=new Set();const project=(H,x,y)=>{const q=H[6]*x+H[7]*y+H[8];return [(H[0]*x+H[1]*y+H[2])/q,(H[3]*x+H[4]*y+H[5])/q]};const cell=(x,y)=>Math.min(3,Math.max(0,Math.floor(x/40)))+4*Math.min(3,Math.max(0,Math.floor(y/32)));const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 const totals=Object.fromEntries(["mnn","cos82"].map(k=>[k,{similarity:{positive:0,negative:0,unknown:0},projective:{positive:0,negative:0,unknown:0}}]));
 for(const p of result.pairs){const i=p.i,j=p.j,k=i+":"+j;if(i>=j||i<0||j>=items.length||keys.has(k))throw Error("pair inventory");keys.add(k);const truth=items[i].sequence===items[j].sequence?"positive":items[i].site!==items[j].site?"negative":"unknown";if(p.truth!==truth)throw Error("truth mismatch");
 const matrix=D[i].map(x=>D[j].map(y=>x.reduce((s,v,c)=>s+v*y[c],0)));const max=a=>a.reduce((k,v,i)=>v>a[k]?i:k,0),ab=matrix.map(max),ba=D[j].map((_,j)=>max(matrix.map(x=>x[j])));const exp=ab.flatMap((j,i)=>ba[j]===i?[[i,j]]:[]);
 for(const key of ["mnn","cos82"]){const arm=p.arms[key],expected=exp.filter(([u,v])=>key==="mnn"||matrix[u][v]>.82);if(JSON.stringify(expected)!==JSON.stringify(arm.rows.map(x=>[x.i,x.j])))throw Error("MNN completeness");reciprocity+=expected.length;
 let sn=0,pn=0,se=0,pe=0;const sc=new Set(),pc=new Set(),tc=new Set();for(const r of arm.rows){const u=items[i].keypoints[r.i],v=items[j].keypoints[r.j];if(r.x!==u[0]||r.y!==u[1]||r.u!==v[0]||r.v!==v[1]||Math.abs(matrix[r.i][r.j]-r.score)>1e-12)throw Error("correspondence");cosine++;rows++;
 const s=arm.similarity;if(s.m){const [A,B,C,D]=s.m,d=dist([A*r.x-B*r.y+C,B*r.x+A*r.y+D],[r.u,r.v]);if(d<=8){sn++;se+=d;sc.add(cell(r.x,r.y))}residuals++}
 const g=arm.projective;if(g.h){const d=Math.max(dist(project(g.h,r.x,r.y),[r.u,r.v]),dist(project(g.inv,r.u,r.v),[r.x,r.y]));if(d<=4){pn++;pe+=d;pc.add(cell(r.x,r.y));tc.add(cell(r.u,r.v))}residuals++}}
 const s=arm.similarity,g=arm.projective;if(s.n!==sn||Math.abs(s.err-se)>1e-7||s.sourceCells!==sc.size||s.accept!==(sn>=12&&sc.size>=4))throw Error("similarity");if(g.n!==pn||Math.abs(g.err-pe)>1e-7||g.sourceCells!==pc.size||g.targetCells!==tc.size||g.accept!==(pn>=12&&pc.size>=4&&tc.size>=4))throw Error("projective");
 if(s.accept)totals[key].similarity[truth]++;if(g.accept)totals[key].projective[truth]++;
 }}
 if(keys.size!==36||rows!==result.matches||JSON.stringify(totals.mnn)!==JSON.stringify(result.summary.mnn)||JSON.stringify(totals.cos82)!==JSON.stringify(result.summary.cos82))throw Error("aggregate");
 return {pairs:keys.size,rows,residuals,cosine,reciprocity,totals}
}
