// Actual jsfeat FAST + oriented BRIEF (ORB descriptor); own fixed multiscale wrapper.
function orbStudy(cv,geo){
 const W=160,H=128;
 function resize(a,w,h){
  const out=new cv.matrix_t(w,h,cv.U8_t|cv.C1_t);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   let u=Math.max(0,Math.min(W-1,(x+.5)*W/w-.5)),v=Math.max(0,Math.min(H-1,(y+.5)*H/h-.5)),i=Math.floor(u),j=Math.floor(v),dx=u-i,dy=v-j;
   out.data[y*w+x]=Math.round(Math.max(0,Math.min(255,(1-dy)*((1-dx)*a[j*W+i]+dx*a[j*W+Math.min(i+1,W-1)])+dy*((1-dx)*a[Math.min(j+1,H-1)*W+i]+dx*a[Math.min(j+1,H-1)*W+Math.min(i+1,W-1)]))));
  }return out;
 }
 function extract(a){
  const pts=[];cv.fast_corners.set_threshold(15);
  for(const scale of [1,.8,.64]){
   const w=Math.round(W*scale),h=Math.round(H*scale),im=resize(a,w,h);
   const smooth=new cv.matrix_t(w,h,cv.U8_t|cv.C1_t);cv.imgproc.gaussian_blur(im,smooth,5,1.2);
   const corners=Array.from({length:w*h},()=>new cv.keypoint_t());
   let n=cv.fast_corners.detect(im,corners,20);
   let keep=corners.slice(0,n).sort((a,b)=>b.score-a.score||a.y-b.y||a.x-b.x).slice(0,106);
   for(const k of keep){let mx=0,my=0;for(let v=-15;v<=15;v++)for(let u=-15;u<=15;u++)if(u*u+v*v<=225){const z=im.data[(k.y+v)*w+k.x+u];mx+=u*z;my+=v*z}k.angle=Math.atan2(my,mx)}
   const d=new cv.matrix_t(32,Math.max(1,keep.length),cv.U8_t|cv.C1_t);cv.orb.describe(smooth,keep,keep.length,d);
   for(let i=0;i<keep.length;i++){const k=keep[i];pts.push({x:(k.x+.5)*W/w-.5,y:(k.y+.5)*H/h-.5,scale,score:k.score,angle:k.angle,d:Array.from(d.data.slice(i*32,i*32+32))})}
  }return pts;
 }
 const pop=Array.from({length:256},(_,i)=>{let n=0;for(;i;i&=i-1)n++;return n});
 function distance(a,b){let n=0;for(let k=0;k<32;k++)n+=pop[a[k]^b[k]];return n}
 function matches(a,b,ratio){
  function nearest(x,y){return x.map(p=>{let first=257,second=257,j=-1;for(let k=0;k<y.length;k++){let d=distance(p.d,y[k].d);if(d<first){second=first;first=d;j=k}else if(d<second)second=d}return {j,first,second}})}
  let ab=nearest(a,b),ba=nearest(b,a);
  return ab.flatMap((v,i)=>v.j>=0&&ba[v.j].j===i&&(!ratio||v.first<.8*v.second&&ba[v.j].first<.8*ba[v.j].second)?[{x:a[i].x,y:a[i].y,u:b[v.j].x,v:b[v.j].y,d:v.first,i,j:v.j}]:[]);
 }
 const residual=(m,r)=>Math.hypot(m[0]*r.x-m[1]*r.y+m[2]-r.u,m[1]*r.x+m[0]*r.y+m[3]-r.v);
 function consensus(rows){
  let best={m:null,n:0,err:0};
  for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
   let r=rows[i],s=rows[j],dx=s.x-r.x,dy=s.y-r.y,du=s.u-r.u,dv=s.v-r.v,d=dx*dx+dy*dy;if(d<576)continue;
   let a=(dx*du+dy*dv)/d,b=(dx*dv-dy*du)/d,sc=Math.hypot(a,b);if(sc<.65||sc>1.35||Math.abs(Math.atan2(b,a))>Math.PI/6)continue;
   const m=[a,b,r.u-a*r.x+b*r.y,r.v-b*r.x-a*r.y];let n=0,err=0;
   for(const q of rows){let z=residual(m,q);if(z<=8){n++;err+=z}}
   if(n>best.n||n===best.n&&err<best.err)best={m,n,err};
  }return best;
 }
 function summary(rows,pos){let c=consensus(rows);return {matches:rows.length,actualWithin8:pos?rows.filter(r=>residual(geo.truth,r)<=8).length:null,consensus:c.n,verifiedTrue:pos?c.m?rows.filter(r=>residual(c.m,r)<=8&&residual(geo.truth,r)<=8).length:0:null,model:c.m,meanResidual:c.n?c.err/c.n:null}}
 return {extract,matches,summary,residual,consensus,distance};
}
