// Frozen 2026-12-09 before pixel evaluation. Retrospective diagnostic on the exact
// 16 CUB files of bird-resolution-05, no calibration on those known positives.
// Hypothesis: class-agnostic edge-energy window improves localization over
// equal-area center crop, and may recover frozen classifier membership.
// No new holdout or rights clearance. Box used only in evaluation, never propose.
// Compare full, center, automatic and oracle; report IoU, coverage, IoU>=.5,
// paired membership transitions, and all failures. No selection or tuning.
// Optional negative proxy: all 8 previously inspected class-evidence-02 challenge
// photos, same frozen thresholds; if unavailable mark negative evaluation blocked.
// 40x40 nearest pixel samples, horizontal+vertical absolute luminance gradient,
// 24x24 window, starts 0,4,8,12,16; ties closest center then row-major.
// Exact integer luminance (77R+150G+29B), no labels, no image metadata.
function propose(im){
 const {width:w,height:h,data}=im,N=40,K=24,g=[];
 if(data.length!==3*w*h)throw Error('RGB shape');
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  let i=3*(Math.min(h-1,Math.floor((y+.5)*h/N))*w+Math.min(w-1,Math.floor((x+.5)*w/N)));
  g.push(77*data[i]+150*data[i+1]+29*data[i+2]);
 }
 const e=g.map((v,i)=>(i%N<N-1?Math.abs(v-g[i+1]):0)+(i<N*(N-1)?Math.abs(v-g[i+N]):0));
 const windows=[];
 for(let y=0;y<=16;y+=4)for(let x=0;x<=16;x+=4){
  let s=0;for(let j=y;j<y+K;j++)for(let i=x;i<x+K;i++)s+=e[j*N+i];
  windows.push({x,y,s});
 }
 windows.sort((a,b)=>b.s-a.s||((a.x-8)**2+(a.y-8)**2)-((b.x-8)**2+(b.y-8)**2)||a.y-b.y||a.x-b.x);
 const rect=(x,y)=>[Math.floor(x*w/N),Math.floor(y*h/N),Math.ceil((x+K)*w/N),Math.ceil((y+K)*h/N)];
 return {auto:rect(windows[0].x,windows[0].y),center:rect(8,8),windows};
}
function crop(im,r){
 const [x,y,X,Y]=r,w=X-x,h=Y-y,d=new Uint8Array(w*h*3);
 for(let j=0;j<h;j++)d.set(im.data.subarray(3*((y+j)*im.width+x),3*((y+j)*im.width+X)),j*w*3);
 return {width:w,height:h,data:d};
}
function overlap(r,b){
 const a=(r[2]-r[0])*(r[3]-r[1]),c=(b[2]-b[0])*(b[3]-b[1]);
 const i=Math.max(0,Math.min(r[2],b[2])-Math.max(r[0],b[0]))*Math.max(0,Math.min(r[3],b[3])-Math.max(r[1],b[1]));
 return {intersection:i,iou:i/(a+c-i),coverage:i/c};
}
