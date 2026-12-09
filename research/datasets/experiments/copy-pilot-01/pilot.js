// Actual pixel-derived copy-retrieval pilot. No neural inference.
function pixels(image, transform) {
  const N=32,g=[];
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){
    let sum=0;
    for(let sy=0;sy<4;sy++)for(let sx=0;sx<4;sx++){
      let u=(x+(sx+.5)/4)/N,v=(y+(sy+.5)/4)/N;
      if(transform==="crop") {u=.12+.76*u;v=.12+.76*v;}
      if(transform==="mirror") u=1-u;
      if(transform==="rot90") [u,v]=[v,1-u];
      if(transform==="rot180") [u,v]=[1-u,1-v];
      if(transform==="lowres"){u=(Math.floor(u*64)+.5)/64;v=(Math.floor(v*64)+.5)/64;}
      const i=3*(Math.min(image.height-1,Math.floor(v*image.height))*image.width+Math.min(image.width-1,Math.floor(u*image.width)));
      let l=.299*image.data[i]+.587*image.data[i+1]+.114*image.data[i+2];
      if(transform==="exposure")l=Math.min(255,1.35*l+12);
      sum+=l;
    }
    g.push(sum/16);
  }
  return g;
}
function median(a){a=[...a].sort((x,y)=>x-y);let k=a.length>>1;return a.length%2?a[k]:(a[k-1]+a[k])/2;}
function phash(g){
  const coeff=[];
  for(let v=0;v<8;v++)for(let u=0;u<8;u++){
    if(!u&&!v)continue;
    let s=0;for(let y=0;y<32;y++)for(let x=0;x<32;x++)s+=g[y*32+x]*Math.cos((2*x+1)*u*Math.PI/64)*Math.cos((2*y+1)*v*Math.PI/64);
    coeff.push(s*(u?1:Math.SQRT1_2)*(v?1:Math.SQRT1_2));
  }
  const m=median(coeff);return coeff.map(x=>x>m?"1":"0").join("");
}
function sym(g,r,f){
  let a=[];for(let y=0;y<32;y++)for(let x=0;x<32;x++){let u=x,v=y;if(f)u=31-u;for(let k=0;k<r;k++)[u,v]=[v,31-u];a.push(g[v*32+u]);}return a;
}
function features(g,ref=false){
  let a=[],d=[];
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
    let s=0;for(let j=0;j<4;j++)for(let i=0;i<4;i++)s+=g[(4*y+j)*32+4*x+i];a.push(s/16);
    let u=Math.floor((x+.5)*32/9),w=Math.floor((x+1.5)*32/9),v=4*y+2;d.push(g[v*32+u]>g[v*32+w]?"1":"0");
  }
  const avg=a.reduce((s,x)=>s+x,0)/a.length;
  const p=phash(g);return {a:a.map(x=>x>avg?"1":"0").join(""),d:d.join(""),p,orbit:ref?Array.from({length:8},(_,i)=>i===0?p:phash(sym(g,i%4,i>=4))):null};
}
function dist(a,b){let n=0;for(let i=0;i<a.length;i++)n+=a[i]!==b[i];return n/a.length;}
function scores(q,r){return {a:dist(q.a,r.a),d:dist(q.d,r.d),p:dist(q.p,r.p),orbit:Math.min(...r.orbit.map(h=>dist(q.p,h)))}}
const variants=["identity","exposure","crop","mirror","rot90","rot180","lowres"];
function processImage(image,id){let refs=features(pixels(image,"identity"),true);return {id,width:image.width,height:image.height,refs,queries:variants.map(kind=>({kind,features:features(pixels(image,kind))}))};}
function evaluate(data){
  let rows=[];
  for(const item of data)for(const q of item.queries)for(const arm of ["a","d","p","orbit"]){
    const candidates=data.map(r=>({id:r.id,score:scores(q.features,r.refs)[arm]}));
    const pos=candidates.find(c=>c.id===item.id).score,neg=candidates.filter(c=>c.id!==item.id),best=Math.min(...neg.map(c=>c.score)),threshold=.20;
    rows.push({id:item.id,kind:q.kind,arm,pos,bestNegative:best,rank:1+neg.filter(c=>c.score<pos).length,tie:neg.filter(c=>c.score===pos).length,strictTop1:pos<best,trueAccept:pos<=threshold,falseAccepts:neg.filter(c=>c.score<=threshold).length,negativeCount:neg.length});
  }
  return rows;
}
