// Independently reconstruct scores from compact feature records; not a decoder rerun.
const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function vector(s){let a=[],v=0,k=0;for(const c of s){if(c==="=")break;let n=abc.indexOf(c);if(n<0)throw Error("base64");v=(v<<6)|n;k+=6;if(k>=8){k-=8;a.push((v>>k)&255)}}if(a.length!==128)throw Error("vector length");let x=[];for(let i=0;i<128;i+=2){let z=a[i]*256+a[i+1];x.push(z>=32768?z-65536:z)}return x}
function feature(r){if(!/^[01]{63}$/.test(r.p))throw Error("hash shape");let q=vector(r.q);return {bits:[parseInt(r.p.slice(0,31),2),parseInt(r.p.slice(31),2)],q,n:q.reduce((s,x)=>s+x*x,0)}}
function pop(x){x=x>>>0;let n=0;while(x){x=(x&(x-1))>>>0;n++}return n}
function compare(q,r){let h=(pop(q.bits[0]^r.bits[0])+pop(q.bits[1]^r.bits[1]))/63;let dot=q.q.reduce((s,v,i)=>s+v*r.q[i],0);let c=q.n*r.n?(1-Math.min(1,Math.max(-1,dot/Math.sqrt(q.n*r.n))))/2:1;return [h,c]}
function verify(result,features,rows){
 const d=new Map(features.map(x=>[x.id,{meta:x.meta,refs:x.refs.map(feature),qs:new Map(x.qs.map(q=>[q.name,feature(q)]))}]));
 if(d.size!==31||rows.length!==310)throw Error("inventory");
 let pair=0,values=0,windows=0;
 for(const r of rows){let q=d.get(r.id).qs.get(r.kind);let expected=[...d].filter(([id,v])=>d.get(r.id).meta.dataset==="abo"||v.meta.dataset==="natural").map(([id])=>id);if(JSON.stringify(r.scores.map(x=>x.id))!==JSON.stringify(expected))throw Error("gallery");
  for(const s of r.scores){let a=[1,1,1,1];for(const [i,v] of d.get(s.id).refs.entries()){let [h,c]=compare(q,v);if(i<8&&h<a[0])a[0]=h;if(h<a[1])a[1]=h;if(c<a[2])a[2]=c;let joint=h>c?h:c;if(joint<a[3])a[3]=joint;windows++}for(let i=0;i<4;i++){if(Math.abs(a[i]-s.d[i])>1e-12)throw Error("distance discrepancy");values++}pair++}
 }
 function stats(split,a,t,kind){let n=0,top1=0,pos=0,fp=0,neg=0,sameListingFP=0,sameListingN=0,sameGroupFP=0,sameGroupN=0;for(const r of rows){let m=d.get(r.id).meta;if(m.dataset!==(split==="dev"?"natural":"abo")||(kind&&r.kind!==kind))continue;n++;let target=r.scores.find(s=>s.id===r.id).d[a];pos+=target<=t;let best=true;for(const v of r.scores){let other=d.get(v.id).meta;if(v.id===r.id||(split==="abo"&&other.dataset!=="abo"))continue;let x=v.d[a];if(x<=target)best=false;neg++;let f=+(x<=t);fp+=f;if(m.dataset==="abo"&&other.dataset==="abo"){if(m.product&&m.product===other.product){sameListingN++;sameListingFP+=f}else if(m.group&&m.group===other.group){sameGroupN++;sameGroupFP+=f}}}top1+=best}return {queries:n,top1,pos,fp,neg,sameListingFP,sameListingN,sameGroupFP,sameGroupN}}
 let aggregates=0;const eq=(x,y)=>{if(JSON.stringify(x)!==JSON.stringify(y))throw Error("aggregate mismatch");aggregates++};
 for(const [i,a] of result.arms.entries()){let best=-1,accept=-1;for(const z of result.fit[a]){let x=stats("dev",i,z.threshold);eq({threshold:z.threshold,...x},z);if(x.fp*100<=x.neg&&x.pos>accept){accept=x.pos;best=z.threshold}}if(result.selected[a]!==best)throw Error("threshold");for(const [s,z] of Object.entries(result.summary[a])){eq(stats(s,i,.2),z.fixed);eq(stats(s,i,best),z.fitted);for(const [k,v] of Object.entries(z.variants))eq(stats(s,i,best,k),v)}}
 return {rows:rows.length,pair,values,windows,aggregates,thresholds:4};
}
