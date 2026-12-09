// XFeat upstream CNN reconstruction from the pinned ONNX initializers; small input, not ONNX runtime.
function xfeatEngine(api,graph){
 const {nt,zeros,nanoOp}=api,H=128,W=160,used=new Set();
 const get=k=>{let v=graph.tensors.get(k);if(!v)throw Error("missing "+k);used.add(k);return v};
 function conv(x,w,b,stride,pad){return nanoOp("Conv",[x,w,b],{strides:[stride,stride],pads:[pad,pad,pad,pad],group:[1],dilations:[1,1],kernel_shape:w.s.slice(2)})[0]}
 function raw(x,k,stride=1,pad=0){return conv(x,get(k+".weight"),get(k+".bias"),stride,pad)}
 function basic(x,k,stride=1,pad=1){const w=get(k+".layer.0.weight"),mean=get(k+".layer.1.running_mean"),variance=get(k+".layer.1.running_var"),z=conv(x,w,zeros([w.s[0]]),stride,pad),n=z.s[2]*z.s[3];for(let c=0;c<z.s[1];c++){if(!(variance.d[c]>=0))throw Error("variance");const inv=1/Math.sqrt(variance.d[c]+1e-5);for(let i=0;i<n;i++)z.d[c*n+i]=Math.max(0,(z.d[c*n+i]-mean.d[c])*inv)}return z}
 function add(a,b){return nanoOp("Add",[a,b],{})[0]}
 function up(x,h,w){return nanoOp("Resize",[x,undefined,undefined,nt([4],[1,x.s[1],h,w])],{mode:["linear"],coordinate_transformation_mode:["pytorch_half_pixel"]})[0]}
 function pool4(x){let o=zeros([1,1,H/4,W/4]);for(let y=0;y<H/4;y++)for(let z=0;z<W/4;z++){let s=0;for(let i=0;i<4;i++)for(let j=0;j<4;j++)s+=x.d[(4*y+i)*W+4*z+j];o.d[y*(W/4)+z]=s/16}return o}
 function unfold(x){let o=zeros([1,64,H/8,W/8]);for(let c=0;c<64;c++)for(let y=0;y<H/8;y++)for(let z=0;z<W/8;z++)o.d[(c*H/8+y)*W/8+z]=x.d[(8*y+(c>>3))*W+8*z+c%8];return o}
 function normalize(a){let mean=0,varr=0;for(const v of a)mean+=v;mean/=a.length;for(const v of a)varr+=(v-mean)**2;varr/=a.length;return nt([1,1,H,W],Float32Array.from(a,v=>(v-mean)/Math.sqrt(varr+1e-5)))}
 function input(im){const a=new Float32Array(H*W);for(let y=0;y<H;y++)for(let x=0;x<W;x++){let p=(Math.min(im.height-1,Math.floor((y+.5)*im.height/H))*im.width+Math.min(im.width-1,Math.floor((x+.5)*im.width/W)))*3;a[y*W+x]=(im.data[p]+im.data[p+1]+im.data[p+2])/3}return a}
 function perturb(a){const o=new Float32Array(H*W);for(let y=0;y<H;y++)for(let x=0;x<W;x++)o[y*W+x]=.8*a[Math.max(0,y-8)*W+Math.max(0,x-8)]+17;return o}
 function forward(a){used.clear();const x=normalize(a);
 let b=basic(x,"block1.0");b=basic(b,"block1.1",2);b=basic(b,"block1.2");b=basic(b,"block1.3",2);
 b=add(b,raw(pool4(x),"skip1.1"));b=basic(b,"block2.0");b=basic(b,"block2.1");
 let x3=basic(b,"block3.0",2);x3=basic(x3,"block3.1");x3=basic(x3,"block3.2",1,0);
 let x4=basic(x3,"block4.0",2);x4=basic(x4,"block4.1");x4=basic(x4,"block4.2");
 let x5=basic(x4,"block5.0",2);x5=basic(x5,"block5.1");x5=basic(x5,"block5.2");x5=basic(x5,"block5.3",1,0);
 let f=add(add(x3,up(x4,H/8,W/8)),up(x5,H/8,W/8));f=basic(f,"block_fusion.0");f=basic(f,"block_fusion.1");f=raw(f,"block_fusion.2");
 let r=basic(f,"heatmap_head.0",1,0);r=basic(r,"heatmap_head.1",1,0);r=raw(r,"heatmap_head.2");r=nanoOp("Sigmoid",[r],{})[0];
 let k=unfold(x);k=basic(k,"keypoint_head.0",1,0);k=basic(k,"keypoint_head.1",1,0);k=basic(k,"keypoint_head.2",1,0);k=raw(k,"keypoint_head.3");
 if(used.size!==graph.tensors.size||[f,k,r].some(t=>!t.d.every(Number.isFinite))||f.s.join()!=="1,64,16,20"||k.s.join()!=="1,65,16,20"||r.s.join()!=="1,1,16,20"||!r.d.every(v=>v>=0&&v<=1))throw Error("output contract");
 return {f,k,r,used:used.size}}
 function unit(a){const n=Math.sqrt(a.reduce((s,v)=>s+v*v,0));return n>1e-12?a.map(v=>v/n):a.map(()=>0)}
 function descriptors(a,out){const learned=[],classical=[];for(let y=0;y<H/8;y++)for(let x=0;x<W/8;x++){let i=y*W/8+x;learned.push(unit(Array.from({length:64},(_,c)=>out.f.d[c*H*W/64+i])));let raw=Array.from({length:64},(_,c)=>a[(8*y+(c>>3))*W+8*x+c%8]),avg=raw.reduce((s,v)=>s+v,0)/64;classical.push(unit(raw.map(v=>v-avg)))}return {learned,classical}}
 function match(a,b){const dot=(x,y)=>x.reduce((s,v,i)=>s+v*y[i],0);let ab=[],ba=[],sc=[];for(let i=0;i<a.length;i++){let best=-Infinity,idx=-1;for(let j=0;j<b.length;j++){let d=dot(a[i],b[j]);if(d>best){best=d;idx=j}}ab[i]=idx;sc[i]=best}for(let j=0;j<b.length;j++){let best=-Infinity,idx=-1;for(let i=0;i<a.length;i++){let d=dot(a[i],b[j]);if(d>best){best=d;idx=i}}ba[j]=idx}return ab.flatMap((j,i)=>ba[j]===i?[{i,j,score:sc[i],dx:j%20-i%20,dy:Math.floor(j/20)-Math.floor(i/20)}]:[])}
 function summarize(rows,positive){const votes={};for(const r of rows){const k=r.dx+","+r.dy;votes[k]=(votes[k]||0)+1}const max=Object.entries(votes).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]))[0]??[null,0];return {matches:rows.length,exact:positive?rows.filter(r=>r.dx===1&&r.dy===1).length:null,withinOne:positive?rows.filter(r=>Math.abs(r.dx-1)<=1&&Math.abs(r.dy-1)<=1).length:null,mode:max[0],modeVotes:max[1]}}
 return {input,perturb,forward,descriptors,match,summarize,normalize,unfold,pool4};
}
