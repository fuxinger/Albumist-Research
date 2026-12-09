"use strict";
function local(im){
 const {width:w,height:h,data:p}=im;
 if(w!==256||h!==256||p.length!==3*w*h)throw Error("shape");
 const q=Array(2048).fill(0),g=Array(128).fill(0),y=new Float64Array(w*h);
 for(let i=0;i<w*h;i++){
  const x=i%w,j=Math.floor(i/w),r=p[3*i],a=p[3*i+1],b=p[3*i+2];
  q[(Math.floor(j/128)*2+Math.floor(x/128))*512+(r>>5)*64+(a>>5)*8+(b>>5)]++;
  y[i]=.299*r+.587*a+.114*b;
 }
 for(let j=1;j<h-1;j++)for(let x=1;x<w-1;x++){
  const i=j*w+x,dx=y[i+1]-y[i-1],dy=y[i+w]-y[i-w],mag=Math.hypot(dx,dy);
  let angle=Math.atan2(dy,dx);if(angle<0)angle+=Math.PI;if(angle>=Math.PI)angle-=Math.PI;
  const b=Math.min(7,Math.floor(angle*8/Math.PI));
  g[(Math.floor(j/64)*4+Math.floor(x/64))*8+b]+=mag;
 }
 const sum=g.reduce((a,b)=>a+b,0);
 return {quadrant:q.map(x=>Math.sqrt(x/(w*h))),gradient:g.map(x=>sum?Math.sqrt(x/sum):0)};
}
const dot=(a,b)=>Math.max(0,Math.min(1,a.reduce((s,x,i)=>s+x*b[i],0)));
const arms=["hist","dh","hybrid","quadrant","gradient","quadrantGradient","globalGradient"];
function evaluate(items,baseline){
 if(items.length!==16||new Set(items.map(x=>x.leaf)).size!==8)throw Error("cardinality");
 const f=items.map(x=>({old:baseline.feature(x.image),...local(x.image)})),pairs=[];
 for(let i=0;i<f.length;i++)for(let j=i+1;j<f.length;j++){
  const a=f[i],b=f[j],x=items[i],y=items[j],s=baseline.scores(a.old,b.old);
  const quadrant=dot(a.quadrant,b.quadrant),gradient=dot(a.gradient,b.gradient);
  pairs.push({i,j,relation:x.leaf===y.leaf?"same-leaf":x.class===y.class?"different-leaf-same-class":"cross-class",...s,quadrant,gradient,quadrantGradient:(quadrant+gradient)/2,globalGradient:(s.hist+gradient)/2});
 }
 const metrics={};
 for(const k of arms){
  function auc(ps){const pos=ps.filter(x=>x.relation==="same-leaf"),neg=ps.filter(x=>x.relation==="different-leaf-same-class");let wins=0,ties=0;for(const a of pos)for(const b of neg){wins+=Number(a[k]>b[k]);ties+=Number(a[k]===b[k]);}return {auc:(wins+.5*ties)/(pos.length*neg.length),wins,ties,comparisons:pos.length*neg.length};}
  let localTop=0,globalTop=0;const successes=new Map();
  for(let i=0;i<items.length;i++){
   const ps=pairs.filter(x=>x.i===i||x.j===i),p=ps.find(x=>x.relation==="same-leaf")[k];
   const ok=p>Math.max(...ps.filter(x=>x.relation==="different-leaf-same-class").map(x=>x[k]));
   localTop+=Number(ok);globalTop+=Number(p>Math.max(...ps.filter(x=>x.relation!=="same-leaf").map(x=>x[k])));
   successes.set(items[i].leaf,(successes.get(items[i].leaf)||0)+Number(ok));
  }
  metrics[k]={...auc(pairs),localTop,globalTop,leafSuccess:[...successes.values()].filter(x=>x===2).length,byClass:Object.fromEntries([...new Set(items.map(x=>x.class))].map(c=>[c,auc(pairs.filter(x=>items[x.i].class===c&&items[x.j].class===c))]))};
 }
 return {pairs,metrics};
}
// Portable SHA-256 for connector execution, independent standard known-answer test required.
function sha256(bytes){
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],n=bytes.length,L=Math.ceil((n+9)/64)*64,b=new Uint8Array(L);b.set(bytes);b[n]=128;const v=new DataView(b.buffer);v.setUint32(L-8,Math.floor(n/536870912));v.setUint32(L-4,n*8);
 const w=new Uint32Array(64),R=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let off=0;off<L;off+=64){
  for(let i=0;i<16;i++)w[i]=v.getUint32(off+4*i);
  for(let i=16;i<64;i++){const a=w[i-15],z=w[i-2];w[i]=w[i-16]+(R(a,7)^R(a,18)^(a>>>3))+w[i-7]+(R(z,17)^R(z,19)^(z>>>10));}
  let [a,c,d,e,f,g,h,j]=H;
  for(let i=0;i<64;i++){const t1=(j+(R(f,6)^R(f,11)^R(f,25))+((f&g)^(~f&h))+K[i]+w[i])|0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&c)^(a&d)^(c&d)))|0;j=h;h=g;g=f;f=(e+t1)|0;e=d;d=c;c=a;a=(t1+t2)|0;}
  [a,c,d,e,f,g,h,j].forEach((x,i)=>H[i]=(H[i]+x)>>>0);
 }
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
function decode64(s){
 s=s.replace(/\s/g,"");if(!/^[A-Za-z0-9+/]*={0,2}$/.test(s)||s.length%4)throw Error("base64");
 const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=new Uint8Array(s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0));let j=0;
 for(let i=0;i<s.length;i+=4){const x=(a.indexOf(s[i])<<18)|(a.indexOf(s[i+1])<<12)|(Math.max(0,a.indexOf(s[i+2]))<<6)|Math.max(0,a.indexOf(s[i+3]));out[j++]=x>>>16;if(j<out.length)out[j++]=x>>>8;if(j<out.length)out[j++]=x;}
 return out;
}
module.exports={evaluate,sha256,decode64};
