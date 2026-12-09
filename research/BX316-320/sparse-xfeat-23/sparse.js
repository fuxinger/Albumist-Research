// Sparse XFeat reconstruction using upstream CVPR 2024 algorithm and existing pinned ONNX CNN. Not official runtime parity.
function sparse(out,cap=320){
 const W=160,H=128,w=20,h=16,n=w*h,heat=new Float64Array(W*H);
 for(let i=0;i<n;i++){let m=-Infinity;for(let c=0;c<65;c++)m=Math.max(m,out.k.d[c*n+i]);let z=0;for(let c=0;c<65;c++)z+=Math.exp(out.k.d[c*n+i]-m);for(let c=0;c<64;c++){const x=8*(i%w)+c%8,y=8*Math.floor(i/w)+Math.floor(c/8);heat[y*W+x]=Math.exp(out.k.d[c*n+i]-m)/z}}
 const unit=a=>{const n=Math.hypot(...a);return n>1e-12?a.map(x=>x/n):a.map(()=>0)};
 const f=Array.from({length:n},(_,i)=>unit(Array.from({length:64},(_,c)=>out.f.d[c*n+i])));
 const at=(a,x,y)=>x>=0&&x<w&&y>=0&&y<h?a[y*w+x]:0;
 const coord=(x,size,coarse)=>x/(size-1)*coarse-.5;
 function cubic(x){x=Math.abs(x);const a=-.75;return x<=1?(a+2)*x*x*x-(a+3)*x*x+1:x<2?a*x*x*x-5*a*x*x+8*a*x-4*a:0}
 const points=[];
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const p=heat[y*W+x];if(p<=.05||(!x&&!y))continue;let keep=true;for(let v=Math.max(0,y-2);v<=Math.min(H-1,y+2);v++)for(let u=Math.max(0,x-2);u<=Math.min(W-1,x+2);u++)if(heat[v*W+u]>p)keep=false;if(!keep)continue;
 const cx=coord(x,W,w),cy=coord(y,H,h),ix=Math.floor(cx),iy=Math.floor(cy),dx=cx-ix,dy=cy-iy;
 const reliability=(1-dy)*((1-dx)*at(out.r.d,ix,iy)+dx*at(out.r.d,ix+1,iy))+dy*((1-dx)*at(out.r.d,ix,iy+1)+dx*at(out.r.d,ix+1,iy+1));if(reliability>0)points.push({x,y,score:p*reliability,cx,cy})}
 points.sort((a,b)=>b.score-a.score||a.y-b.y||a.x-b.x);
 return points.slice(0,cap).map(({x,y,score,cx,cy})=>{const d=new Array(64).fill(0);for(let v=Math.floor(cy)-1;v<=Math.floor(cy)+2;v++)for(let u=Math.floor(cx)-1;u<=Math.floor(cx)+2;u++){if(u<0||u>=w||v<0||v>=h)continue;const z=cubic(cx-u)*cubic(cy-v),a=f[v*w+u];for(let c=0;c<64;c++)d[c]+=z*a[c]}return {x,y,score,d:unit(d)}})
}
function sparseMatch(a,b,threshold){
 const best=(u,v)=>u.map(p=>{let j=-1,s=-Infinity;for(let k=0;k<v.length;k++){let q=0;for(let c=0;c<64;c++)q+=p.d[c]*v[k].d[c];if(q>s){s=q;j=k}}return {j,s}});
 const ab=best(a,b),ba=best(b,a);return ab.flatMap((q,i)=>q.j>=0&&ba[q.j].j===i&&q.s>threshold?[{i,j:q.j,x:a[i].x,y:a[i].y,u:b[q.j].x,v:b[q.j].y,score:q.s}]:[])
}
