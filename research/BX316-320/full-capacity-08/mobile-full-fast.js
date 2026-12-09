// Execution-only optimization after timeout; no model, crop, thresholds or test selection changed. Original blob 8cf1306f4dd8be538c1fd070c12186e99b7fe1cc.
// Adapted from capacity-03/mobile-half.js blob 99f15dcfd68cc293420e9570121d2df83d0cdc80; fixed full model input/average-pool/embedding dimensions only.
// Narrow interpreter of the exact pinned quantized MobileNetV1 graph.
// Real weights, approximate requantization (not TFLite's bit-exact fixed-point kernel).
const BASE64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function bytes(s){s=s.replace(/\s/g,"");if(s.length%4)throw Error("base64 length");let a=new Uint8Array(s.length*3/4-(s.endsWith("==")?2:s.endsWith("=")?1:0)),j=0;for(let i=0;i<s.length;i+=4){let x=BASE64.indexOf(s[i])<<18|BASE64.indexOf(s[i+1])<<12|Math.max(0,BASE64.indexOf(s[i+2]))<<6|Math.max(0,BASE64.indexOf(s[i+3]));a[j++]=x>>16;if(j<a.length)a[j++]=x>>8;if(j<a.length)a[j++]=x}return a}
function sha256(a){let p=[],q=[];for(let i=2;p.length<64;i++)if(p.every(x=>i%x)){p.push(i);q.push(Math.floor((Math.cbrt(i)%1)*4294967296)>>>0)}let H=p.slice(0,8).map(x=>Math.floor((Math.sqrt(x)%1)*4294967296)>>>0),m=Math.ceil((a.length+9)/64)*64,b=new Uint8Array(m);b.set(a);b[a.length]=128;let dv=new DataView(b.buffer);dv.setUint32(m-4,a.length*8);let w=new Uint32Array(64),r=(x,k)=>x>>>k|x<<32-k;for(let i=0;i<m;i+=64){for(let j=0;j<16;j++)w[j]=dv.getUint32(i+j*4);for(let j=16;j<64;j++){let x=w[j-15],y=w[j-2];w[j]=(w[j-16]+(r(x,7)^r(x,18)^x>>>3)+w[j-7]+(r(y,17)^r(y,19)^y>>>10))>>>0}let [a,b,c,d,e,f,g,h]=H;for(let j=0;j<64;j++){let t=(h+(r(e,6)^r(e,11)^r(e,25))+((e&f)^(~e&g))+q[j]+w[j])>>>0,u=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t)>>>0;d=c;c=b;b=a;a=(t+u)>>>0}H=H.map((x,i)=>(x+[a,b,c,d,e,f,g,h][i])>>>0)}return H.map(x=>x.toString(16).padStart(8,"0")).join("")}
function parse(a){
 const require=(b,s)=>{if(!b)throw Error(s)},d=new DataView(a.buffer,a.byteOffset,a.byteLength),u=p=>d.getUint32(p,true),i=p=>d.getInt32(p,true),h=p=>d.getUint16(p,true);
 require(a.length===4304686&&String.fromCharCode(...a.slice(4,8))==="TFL3","model header");
 const field=(p,n)=>{if(!p)return 0;let v=p-i(p),q=v+4+n*2;return q<v+h(v)&&h(q)?p+h(q):0},ptr=p=>p?p+u(p):0,vec=(p,n)=>{let q=ptr(field(p,n));return q?{n:u(q),p:q+4}:{n:0,p:0}},tables=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>ptr(v.p+4*k))},ints=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>i(v.p+4*k))},floats=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>d.getFloat32(v.p+4*k,true))},longs=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>Number(d.getBigInt64(v.p+8*k,true)))},scalar=(p,n,def=0,kind="i")=>{let q=field(p,n);return q?(kind==="b"?d.getUint8(q):i(q)):def};
 const m=u(0),graphs=tables(m,2);require(scalar(m,0)===3&&graphs.length===1,"schema");
 const sg=graphs[0],buffers=tables(m,4).map(p=>{let v=vec(p,0);return a.slice(v.p,v.p+v.n)}),ts=tables(sg,0).map(p=>{let q=ptr(field(p,4)),t={shape:ints(p,0),type:scalar(p,1,0,"b"),buf:scalar(p,2),sc:floats(q,2),z:longs(q,3)};let b=buffers[t.buf],size=t.shape.reduce((x,y)=>x*y,1);
 if(b.length){require(b.length===size*(t.type===3?1:4),"constant length");t.data=t.type===3?b:Int32Array.from({length:size},(_,k)=>new DataView(b.buffer,b.byteOffset,b.byteLength).getInt32(k*4,true))}
 if(t.type===3||t.sc.length)require(t.sc.length===1&&t.z.length===1&&t.sc[0]>0&&Number.isFinite(t.sc[0]),"per tensor quant");
 return t});
 const codes=tables(m,1).map(p=>scalar(p,3,scalar(p,0,0,"b"))),ops=tables(sg,3).map(p=>{let type=codes[scalar(p,0)],o=ptr(field(p,4));return {type,in:ints(p,1),out:ints(p,2),padding:scalar(o,0,0,"b"),sx:scalar(o,1),sy:scalar(o,2),act:scalar(o,type===3?3:type===4?4:5,0,"b"),depth:scalar(o,3,1),fw:scalar(o,3),fh:scalar(o,4),dx:scalar(o,type===4?5:4,1),dy:scalar(o,type===4?6:5,1)}});
 require(JSON.stringify(ints(sg,1))==="[0]"&&JSON.stringify(ints(sg,2))==="[88]"&&ops.length===31&&JSON.stringify(ts[0].shape)==="[1,224,224,3]"&&ts[0].type===3,"graph inventory");
 require(ops[27].type===1&&ops[27].out[0]===84&&ops[28].out[0]===86&&ops[29].type===22&&ops[30].type===25,"head");
 return {ts,ops};
}
function resize(im){
 if(im.data.length!==im.width*im.height*3)throw Error("RGB image");
 let a=new Uint8Array(224*224*3);
 for(let y=0;y<224;y++)for(let x=0;x<224;x++){
  let fy=Math.max(0,Math.min(im.height-1,(y+.5)*im.height/224-.5)),fx=Math.max(0,Math.min(im.width-1,(x+.5)*im.width/224-.5)),y0=Math.floor(fy),x0=Math.floor(fx),y1=Math.min(im.height-1,y0+1),x1=Math.min(im.width-1,x0+1),v=fy-y0,w=fx-x0;
  for(let c=0;c<3;c++)a[(y*224+x)*3+c]=Math.round((1-v)*((1-w)*im.data[(y0*im.width+x0)*3+c]+w*im.data[(y0*im.width+x1)*3+c])+v*((1-w)*im.data[(y1*im.width+x0)*3+c]+w*im.data[(y1*im.width+x1)*3+c]));
 }return a;
}
function run(model,input,reference=false,trace=false){
 const {ts,ops}=model,values=new Map([[0,input]]),tr=[];
 const clamp=(v,o,act)=>Math.max(act===3?Math.max(0,o.z[0]):0,Math.min(act===3?Math.min(255,Math.round(6/o.sc[0]+o.z[0])):255,Math.round(v/o.sc[0]+o.z[0])));
 for(const [index,op] of ops.entries()){
  if(index>=29)break; // logits already complete; reshape and softmax do not alter ranking.
  const a=ts[op.in[0]],x=values.get(op.in[0]),o=ts[op.out[0]],[b,ih,iw,ic]=a.shape,[ob,oh,ow,oc]=o.shape,y=new Uint8Array(oh*ow*oc);
  if(!x||b!==1||ob!==1||x.length!==ih*iw*ic||a.type!==3||o.type!==3||![0,3].includes(op.act)||![0,1].includes(op.padding)||op.sx<1||op.sy<1)throw Error("activation/shape "+index);
  if(op.type===3||op.type===4){
   const w=ts[op.in[1]],bias=ts[op.in[2]],depth=op.type===4,[wc,kh,kw,wi]=w.shape;
   if(w.type!==3||bias.type!==2||!w.data||!bias.data||bias.data.length!==oc||op.dx!==1||op.dy!==1||(depth?(wc!==1||wi!==ic||oc!==ic||op.depth!==1):(wc!==oc||wi!==ic)))throw Error("conv shape "+index);
   let py=op.padding===0?Math.floor(Math.max(0,(oh-1)*op.sy+kh-ih)/2):0,px=op.padding===0?Math.floor(Math.max(0,(ow-1)*op.sx+kw-iw)/2):0;
   if(oh!==(op.padding===0?Math.ceil(ih/op.sy):Math.floor((ih-kh)/op.sy)+1)||ow!==(op.padding===0?Math.ceil(iw/op.sx):Math.floor((iw-kw)/op.sx)+1))throw Error("conv size");
   let az=a.z[0],wz=w.z[0],factor=a.sc[0]*w.sc[0],bz=bias.z[0],bs=bias.sc[0];
   if(Math.abs(bs-factor)>factor*1e-6||bz!==0)throw Error("bias quant");
   if(reference){
    // Alternate order, independently dequantize every operand and add bias in real units.
    for(let c=0;c<oc;c++)for(let v=0;v<oh;v++)for(let u=0;u<ow;u++){
     let s=(bias.data[c]-bz)*bs;
     for(let k=0;k<(depth?1:ic);k++)for(let j=0;j<kh;j++)for(let l=0;l<kw;l++){
      let iy=v*op.sy+j-py,ix=u*op.sx+l-px;if(iy<0||iy>=ih||ix<0||ix>=iw)continue;
      let ci=depth?c:k,wi=depth?(j*kw+l)*oc+c:((c*kh+j)*kw+l)*ic+k;
      s+=(x[(iy*iw+ix)*ic+ci]-az)*a.sc[0]*(w.data[wi]-wz)*w.sc[0];
     }y[(v*ow+u)*oc+c]=clamp(s,o,op.act);
    }
   }else if(!depth&&kh===1&&kw===1&&op.sx===1&&op.sy===1&&px===0&&py===0&&ih===oh&&iw===ow){
    // Exact integer dot product; precenter bytes once and unroll four terms.
    const xx=Int16Array.from(x,v=>v-az),ww=Int16Array.from(w.data,v=>v-wz);
    for(let p=0;p<oh*ow;p++)for(let c=0;c<oc;c++){
     let acc=0,i=p*ic,j=c*ic,k=0;
     for(;k+3<ic;k+=4)acc+=xx[i+k]*ww[j+k]+xx[i+k+1]*ww[j+k+1]+xx[i+k+2]*ww[j+k+2]+xx[i+k+3]*ww[j+k+3];
     for(;k<ic;k++)acc+=xx[i+k]*ww[j+k];
     y[p*oc+c]=clamp(acc*factor+(bias.data[c]-bz)*bs,o,op.act);
    }
   }else{
    for(let v=0;v<oh;v++)for(let u=0;u<ow;u++)for(let c=0;c<oc;c++){
     let acc=0;
     for(let j=0;j<kh;j++){let iy=v*op.sy+j-py;if(iy<0||iy>=ih)continue;for(let l=0;l<kw;l++){let ix=u*op.sx+l-px;if(ix<0||ix>=iw)continue;let p=(iy*iw+ix)*ic;
      if(depth)acc+=(x[p+c]-az)*(w.data[(j*kw+l)*oc+c]-wz);
      else{let q=((c*kh+j)*kw+l)*ic;for(let k=0;k<ic;k++)acc+=(x[p+k]-az)*(w.data[q+k]-wz);}
     }}y[(v*ow+u)*oc+c]=clamp(acc*factor+(bias.data[c]-bz)*bs,o,op.act);
    }
   }
  }else if(op.type===1){
   if(op.padding!==1||ic!==oc||op.fh!==7||op.fw!==7||ih!==7||iw!==7||oh!==1||ow!==1||op.act!==0)throw Error("pool config");
   for(let c=0;c<oc;c++){let s=0;for(let p=0;p<49;p++)s+=reference?(x[p*ic+c]-a.z[0])*a.sc[0]:x[p*ic+c]-a.z[0];y[c]=clamp((reference?s:s*a.sc[0])/49,o,0)}
  }else throw Error("unsupported op "+op.type);
  values.set(op.out[0],y);if(trace)tr.push(y);
 }
 const emb=values.get(84),logits=values.get(86);if(emb?.length!==1024||logits?.length!==1001)throw Error("output inventory");
 const embedding=Array.from(emb,v=>(v-ts[84].z[0])*ts[84].sc[0]),norm=Math.sqrt(embedding.reduce((s,v)=>s+v*v,0));if(!(norm>0))throw Error("zero embedding");
 return {embedding:Array.from(emb),logits:Array.from(logits),embeddingScale:ts[84].sc[0],embeddingZero:ts[84].z[0],norm,trace:tr};
}
