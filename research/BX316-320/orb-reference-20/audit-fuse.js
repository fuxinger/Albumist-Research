function auditAndFuse(o,x){
 const truth=o.truth,probe=[[40,32],[120,32],[40,96],[120,96]],apply=(m,u,v)=>[m[0]*u-m[1]*v+m[2],m[1]*u+m[0]*v+m[3]],err=(m,r)=>{const p=apply(m,r.x,r.y);return Math.hypot(p[0]-r.u,p[1]-r.v)};
 const d=(a,b)=>Math.max(...probe.map(([u,v])=>{let p=apply(a,u,v),q=apply(b,u,v);return Math.hypot(p[0]-q[0],p[1]-q[1])}));
 const rowsX=rows=>rows.map(r=>({x:8*(r.i%20)+3.5,y:8*Math.floor(r.i/20)+3.5,u:8*(r.j%20)+3.5,v:8*Math.floor(r.j/20)+3.5}));
 const evalOne=(rows,summary,pos)=>{const m=summary.model,inside=m?rows.filter(r=>err(m,r)<=8):[],cells=new Set(inside.map(r=>Math.min(3,Math.floor(r.x/40))+4*Math.min(3,Math.floor(r.y/32))));const correct=pos?inside.filter(r=>err(truth,r)<=8).length:null;const actual=pos?rows.filter(r=>err(truth,r)<=8).length:null;if(rows.length!==summary.matches||inside.length!==summary.consensus||pos&&(correct!==summary.verifiedTrue||actual!==summary.actualWithin8))throw Error("recount mismatch");return {inliers:inside.length,cells:cells.size,correct,actual,wrong:pos?inside.length-correct:null,accept:inside.length>=12&&cells.size>=4,probeError:pos&&m?d(m,truth):null,m}}
 const out=[];let checks=0,distanceChecks=0;
 function ham(a,b){let z=0;for(let i=0;i<32;i++)for(let bit=0;bit<8;bit++)if(((a[i]>>bit)&1)!==((b[i]>>bit)&1))z++;return z}
 for(const pair of o.pairs){
  const pos=pair.pos,xx=pos?x.items[pair.i]:x.negatives.find(y=>y.i===pair.i&&y.j===pair.j);
  const xarm=xx.matches.learned,xa=evalOne(rowsX(xarm.rows),xarm.summary,pos);checks+=xarm.rows.length;
  const a=o.images[pair.i].orig,b=o.images[pair.j].trans,arms={};
  for(const [k,v] of Object.entries(pair.arms)){
   const oa=evalOne(v.rows,v.summary,pos);checks+=v.rows.length;
   for(const r of v.rows){if(ham(a[r.i].d,b[r.j].d)!==r.d)throw Error("hamming recount");distanceChecks++}
   const delta=oa.m&&xa.m?d(oa.m,xa.m):null;
   arms[k]={orb:oa,xfeat:xa,agreement:delta,accept:oa.accept&&xa.accept&&delta!==null&&delta<=8};
  }
  out.push({i:pair.i,j:pair.j,pos,arms});
 }
 return {checks,distanceChecks,pairs:out};
}
