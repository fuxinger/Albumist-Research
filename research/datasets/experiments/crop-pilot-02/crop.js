const N=32, C=Array.from({length:8},(_,k)=>Array.from({length:N},(_,x)=>Math.cos((2*x+1)*k*Math.PI/64)*(k?1:Math.SQRT1_2)));
const variants=[
 ["identity",1,1,0,0,0,false,false],["exposure",1,1,0,0,0,false,true],["mirror",1,1,0,0,0,true,false],["rot90",1,1,0,0,1,false,false],
 ["crop76",.76,.76,.5,.5,0,false,false],["off62",.62,.62,.21,.77,0,false,false],["off46",.46,.46,.83,.18,0,false,false],["cropRot",.76,.76,.5,.5,1,false,false],["cropExposure",.62,.62,.21,.77,0,false,true],["rectangle",.68,.89,.26,.73,0,false,false]];
function grid(im,w,h,ox,oy,ex=false){
 let g=new Array(N*N),d=im.data,W=im.width,H=im.height;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
 let sum=0;for(let a=0;a<4;a++)for(let b=0;b<4;b++){
 let u=(1-w)*ox+w*(x+(b+.5)/4)/N,v=(1-h)*oy+h*(y+(a+.5)/4)/N;
 let i=3*(Math.min(H-1,Math.floor(v*H))*W+Math.min(W-1,Math.floor(u*W)));
 let l=.299*d[i]+.587*d[i+1]+.114*d[i+2];sum+=ex?Math.min(255,1.35*l+12):l;
 }g[y*N+x]=sum/16;}return g;
}
function sym(g,r,f){let a=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++){let u=x,v=y;if(f)u=N-1-u;for(let k=0;k<r;k++)[u,v]=[v,N-1-u];a.push(g[v*N+u]);}return a;}
function feature(g){
 let t=Array.from({length:N},()=>new Array(8).fill(0));for(let y=0;y<N;y++)for(let u=0;u<8;u++){let z=0;for(let x=0;x<N;x++)z+=g[y*N+x]*C[u][x];t[y][u]=z;}
 let d=[];for(let v=0;v<8;v++)for(let u=0;u<8;u++){if(!u&&!v)continue;let z=0;for(let y=0;y<N;y++)z+=t[y][u]*C[v][y];d.push(z);}
 let m=[...d].sort((a,b)=>a-b)[31],p=d.map(v=>v>m?"1":"0").join("");
 let a=[];for(let y=0;y<8;y++)for(let x=0;x<8;x++){let s=0;for(let j=0;j<4;j++)for(let i=0;i<4;i++)s+=g[(4*y+j)*N+4*x+i];a.push(s/16);}
 let mean=a.reduce((a,b)=>a+b,0)/64;a=a.map(x=>x-mean);let norm=Math.sqrt(a.reduce((a,b)=>a+b*b,0));
 // Fixed int16 quantization for storage; correlation renormalized on reading.
 let q=a.map(x=>norm>1e-9?Math.round(10000*x/norm):0);
 return {p,q};
}
function extract(im,id,meta){
 let refs=[];for(let s of [1,.9,.7,.5])for(let oy of s===1?[0]:[0,.5,1])for(let ox of s===1?[0]:[0,.5,1]){
 let g=grid(im,s,s,ox,oy);for(let f of [false,true])for(let r=0;r<4;r++)refs.push(feature(sym(g,r,f)));
 }
 let qs=variants.map(([name,w,h,ox,oy,r,f,e])=>({name,...feature(sym(grid(im,w,h,ox,oy,e),r,f))}));
 return {id,meta,width:im.width,height:im.height,refs,qs};
}
function hamming(a,b){let d=0;for(let i=0;i<a.length;i++)d+=a[i]!==b[i];return d/a.length;}
function corr(a,b){let dot=0,aa=0,bb=0;for(let i=0;i<a.length;i++){dot+=a[i]*b[i];aa+=a[i]*a[i];bb+=b[i]*b[i];}return aa&&bb?(1-Math.max(-1,Math.min(1,dot/Math.sqrt(aa*bb))))/2:1;}
function distances(q,refs){let global=1,bank=1,ncc=1,combo=1;for(let i=0;i<refs.length;i++){let h=hamming(q.p,refs[i].p),n=corr(q.q,refs[i].q);if(i<8)global=Math.min(global,h);bank=Math.min(bank,h);ncc=Math.min(ncc,n);combo=Math.min(combo,Math.max(h,n));}return [global,bank,ncc,combo];}
