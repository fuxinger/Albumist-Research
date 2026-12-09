// Additional fixed similarity-transform diagnostic; no fitting on the inspected three photos.
function geometryDiagnostic(e){
 const W=160,H=128,theta=12*Math.PI/180,scale=.9,A=scale*Math.cos(theta),B=scale*Math.sin(theta),cx=(W-1)/2,cy=(H-1)/2,tx=cx-A*cx+B*cy+4,ty=cy-B*cx-A*cy-3,truth=[A,B,tx,ty];
 function transform(a){const b=new Float32Array(W*H),d=A*A+B*B;for(let y=0;y<H;y++)for(let x=0;x<W;x++){let u=(A*(x-tx)+B*(y-ty))/d,v=(-B*(x-tx)+A*(y-ty))/d;u=Math.max(0,Math.min(W-1,u));v=Math.max(0,Math.min(H-1,v));let i=Math.floor(u),j=Math.floor(v),du=u-i,dv=v-j;let q=(1-dv)*((1-du)*a[j*W+i]+du*a[j*W+Math.min(W-1,i+1)])+dv*((1-du)*a[Math.min(H-1,j+1)*W+i]+du*a[Math.min(H-1,j+1)*W+Math.min(W-1,i+1)]);b[y*W+x]=.8*q+17}return b}
 const point=i=>[8*(i%20)+3.5,8*Math.floor(i/20)+3.5];
 function residual(m,r){const [x,y]=point(r.i),[u,v]=point(r.j);return Math.hypot(m[0]*x-m[1]*y+m[2]-u,m[1]*x+m[0]*y+m[3]-v)}
 function candidate(r,s){const [x,y]=point(r.i),[u,v]=point(r.j),[X,Y]=point(s.i),[U,V]=point(s.j),dx=X-x,dy=Y-y,du=U-u,dv=V-v,d=dx*dx+dy*dy;if(d<24*24)return null;const a=(dx*du+dy*dv)/d,b=(dx*dv-dy*du)/d,sc=Math.hypot(a,b);if(sc<.65||sc>1.35||Math.abs(Math.atan2(b,a))>30*Math.PI/180)return null;return [a,b,u-a*x+b*y,v-b*x-a*y]}
 function consensus(rows){let best=null;for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){const m=candidate(rows[i],rows[j]);if(!m)continue;let n=0,err=0;for(const r of rows){const d=residual(m,r);if(d<=8){n++;err+=d}}if(!best||n>best.n||n===best.n&&err<best.err)best={m,n,err}}return best??{m:null,n:0,err:0}}
 function summarize(rows,positive){const c=consensus(rows);let actual=positive?rows.filter(r=>residual(truth,r)<=8).length:null,verifiedTrue=positive&&c.m?rows.filter(r=>residual(c.m,r)<=8&&residual(truth,r)<=8).length:positive?0:null;return {matches:rows.length,actualWithin8:actual,consensus:c.n,verifiedTrue,model:c.m,meanResidual:c.n?c.err/c.n:null}}
 function fuse(d){return d.learned.map((x,i)=>[...x.map(v=>v/Math.sqrt(2)),...d.classical[i].map(v=>v/Math.sqrt(2))])}
 return {transform,summarize,fuse,truth,residual,consensus};
}
