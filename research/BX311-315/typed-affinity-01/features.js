// Frozen coarse visual descriptor and title score. No learned model.
function descriptor(im){
 const N=64,p=new Float64Array(N*N*3),fg=new Uint8Array(N*N),lum=new Float64Array(N*N),rgb=new Array(64).fill(0),grad=new Array(8).fill(0),occ=new Array(16).fill(0);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const i=y*N+x;for(let a=0;a<4;a++)for(let b=0;b<4;b++){let j=3*(Math.min(im.height-1,Math.floor((y+(a+.5)/4)*im.height/N))*im.width+Math.min(im.width-1,Math.floor((x+(b+.5)/4)*im.width/N)));for(let k=0;k<3;k++)p[3*i+k]+=im.data[j+k]/16}
  let [r,g,b]=p.slice(3*i,3*i+3);lum[i]=.299*r+.587*g+.114*b;
  if(Math.min(r,g,b)<240){fg[i]=1;rgb[Math.min(3,Math.floor(r/64))*16+Math.min(3,Math.floor(g/64))*4+Math.min(3,Math.floor(b/64))]++;occ[Math.floor(y/16)*4+Math.floor(x/16)]++}
 }
 for(let y=1;y<N-1;y++)for(let x=1;x<N-1;x++){const i=y*N+x;if(!fg[i])continue;let dx=lum[i+1]-lum[i-1],dy=lum[i+N]-lum[i-N],mag=Math.hypot(dx,dy);let ang=(Math.atan2(dy,dx)+Math.PI)%Math.PI;grad[Math.min(7,Math.floor(ang*8/Math.PI))]+=mag}
 const norm=a=>{let n=a.reduce((x,y)=>x+y,0);return a.map(v=>n?v/n:0)};
 return {rgb:norm(rgb),grad:norm(grad),occ:occ.map(x=>x/256)};
}
function intersection(a,b){return a.reduce((s,v,i)=>s+Math.min(v,b[i]),0)}
function visual(a,b){return .5*intersection(a.rgb,b.rgb)+.25*intersection(a.grad,b.grad)+.25*(1-a.occ.reduce((s,v,i)=>s+Math.abs(v-b.occ[i]),0)/16)}
function textParts(s){const t=s.normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();return [new Set(t?t.split(" "):[]),new Set(Array.from({length:Math.max(0,t.length-2)},(_,i)=>t.slice(i,i+3)))]}
function jacc(a,b){let n=0;for(let v of a)if(b.has(v))n++;return a.size+b.size-n?n/(a.size+b.size-n):0}
function title(a,b){let x=textParts(a),y=textParts(b);return .5*jacc(x[0],y[0])+.5*jacc(x[1],y[1])}
function dct(a,b){const h=(x,y)=>x.split("").reduce((s,v,i)=>s+(v!==y[i]),0)/63;return 1-Math.min(...a.orbit.map(x=>h(x,b.identity)),...b.orbit.map(x=>h(x,a.identity)))}
