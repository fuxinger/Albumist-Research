// Narrow approximate tensor-real reference for the exact pinned SSD MobileNetV2 checkpoint.
// No official TFLite integer-kernel or custom postprocess parity is claimed.
function parseSSD(a){
 const check=(v,s)=>{if(!v)throw Error(s)},d=new DataView(a.buffer,a.byteOffset,a.byteLength),u=p=>d.getUint32(p,true),i=p=>d.getInt32(p,true),h=p=>d.getUint16(p,true);
 check(a.length===6220797&&String.fromCharCode(...a.slice(4,8))==="TFL3","header");
 const field=(p,n)=>{if(!p)return 0;let v=p-i(p),q=v+4+n*2;return q<v+h(v)&&h(q)?p+h(q):0},ptr=p=>p?p+u(p):0,vec=(p,n)=>{let q=ptr(field(p,n));return q?{n:u(q),p:q+4}:{n:0,p:0}},tables=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>ptr(v.p+4*k))},ints=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>i(v.p+4*k))},floats=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>d.getFloat32(v.p+4*k,true))},longs=(p,n)=>{let v=vec(p,n);return Array.from({length:v.n},(_,k)=>Number(d.getBigInt64(v.p+8*k,true)))},scalar=(p,n,def=0,kind="i")=>{let q=field(p,n);return q?(kind==="b"?d.getUint8(q):i(q)):def},str=(p,n)=>{let q=ptr(field(p,n));return q?String.fromCharCode(...a.slice(q+4,q+4+u(q))):""};
 const m=u(0),graphs=tables(m,2);check(scalar(m,0)===3&&graphs.length===1,"schema");const sg=graphs[0],buffers=tables(m,4).map(p=>{let v=vec(p,0);return a.slice(v.p,v.p+v.n)}),size=s=>s.reduce((a,b)=>a*b,1);
 const ts=tables(sg,0).map(p=>{let q=ptr(field(p,4)),t={shape:ints(p,0),type:scalar(p,1,0,"b"),buf:scalar(p,2),sc:floats(q,2),z:longs(q,3)},b=buffers[t.buf],n=size(t.shape);check([0,2,3].includes(t.type),"type");
 if(b.length){check(b.length===n*(t.type===3?1:4),"constant length");if(t.type===3)t.data=b;else{let v=new DataView(b.buffer,b.byteOffset,b.byteLength);t.data=t.type===0?Float32Array.from({length:n},(_,k)=>v.getFloat32(k*4,true)):Int32Array.from({length:n},(_,k)=>v.getInt32(k*4,true));}}
 if(t.type===3||t.sc.length)check(t.sc.length===1&&t.z.length===1&&t.sc[0]>0&&Number.isFinite(t.sc[0]),"quant");
 return t;});
 const codes=tables(m,1).map(p=>({type:scalar(p,3,scalar(p,0,0,"b")),custom:str(p,1)}));
 const ops=tables(sg,3).map(p=>{let c=codes[scalar(p,0)],type=c.type,o=ptr(field(p,4));return {type,custom:c.custom,in:ints(p,1),out:ints(p,2),padding:scalar(o,0,0,"b"),sx:scalar(o,1),sy:scalar(o,2),act:scalar(o,type===3?3:type===4?4:type===2?1:0,0,"b"),depth:scalar(o,3,1),dx:scalar(o,type===4?5:4,1),dy:scalar(o,type===4?6:5,1),axis:scalar(o,0)};});
 check(ts.length===263&&ops.length===111&&JSON.stringify(ints(sg,1))==="[0]"&&JSON.stringify(ints(sg,2))==="[259,260,261,262]"&&JSON.stringify(ts[0].shape)==="[1,300,300,3]"&&ops[110].custom==="TFLite_Detection_PostProcess"&&JSON.stringify(ops[110].in)==="[251,258,1]","inventory");
 return {ts,ops};
}
function decodeBMP(a){const d=new DataView(a.buffer,a.byteOffset,a.byteLength),w=d.getInt32(18,true),h=d.getInt32(22,true),off=d.getUint32(10,true),stride=Math.ceil(w*3/4)*4;if(a[0]!==66||a[1]!==77||w<1||h<1||d.getUint16(26,true)!==1||d.getUint16(28,true)!==24||d.getUint32(30,true)!==0||off+stride*h!==a.length)throw Error("BMP");const data=new Uint8Array(w*h*3);for(let y=0;y<h;y++)for(let x=0;x<w;x++){let p=off+(h-1-y)*stride+x*3,q=(y*w+x)*3;data[q]=a[p+2];data[q+1]=a[p+1];data[q+2]=a[p];}return {width:w,height:h,data};}
function resizeSSD(im){let a=new Uint8Array(300*300*3);if(im.data.length!==im.width*im.height*3)throw Error("RGB");for(let y=0;y<300;y++)for(let x=0;x<300;x++){let fy=Math.max(0,Math.min(im.height-1,(y+.5)*im.height/300-.5)),fx=Math.max(0,Math.min(im.width-1,(x+.5)*im.width/300-.5)),y0=Math.floor(fy),x0=Math.floor(fx),y1=Math.min(im.height-1,y0+1),x1=Math.min(im.width-1,x0+1),v=fy-y0,w=fx-x0;for(let c=0;c<3;c++)a[(y*300+x)*3+c]=Math.round((1-v)*((1-w)*im.data[(y0*im.width+x0)*3+c]+w*im.data[(y0*im.width+x1)*3+c])+v*((1-w)*im.data[(y1*im.width+x0)*3+c]+w*im.data[(y1*im.width+x1)*3+c]));}return a;}
function runSSD(model,input,sha256){
 const {ts,ops}=model,values=new Map([[0,input]]),trace=[],check=(v,s)=>{if(!v)throw Error(s)},size=t=>t.shape.reduce((a,b)=>a*b,1),qreal=(x,t)=>(x-t.z[0])*t.sc[0],quant=(v,t,act=0)=>Math.max(act===3?Math.max(0,t.z[0]):0,Math.min(act===3?Math.min(255,Math.round(6/t.sc[0]+t.z[0])):255,Math.round(v/t.sc[0]+t.z[0]))),get=k=>values.get(k)??ts[k].data;
 for(let idx=0;idx<110;idx++){
  let op=ops[idx],a=ts[op.in[0]],o=ts[op.out[0]],x=get(op.in[0]),y=o.type===0?new Float32Array(size(o)):new Uint8Array(size(o));check(x&&x.length===size(a)&&a.type===3&&[0,3].includes(o.type),"input "+idx);
  if(op.type===3||op.type===4){
   const w=ts[op.in[1]],bias=ts[op.in[2]],depth=op.type===4,[b,ih,iw,ic]=a.shape,[ob,oh,ow,oc]=o.shape,[wc,kh,kw,wi]=w.shape;
   check(b===1&&ob===1&&o.type===3&&w.type===3&&bias.type===2&&w.data&&bias.data&&bias.data.length===oc&&op.dx===1&&op.dy===1&&[0,3].includes(op.act)&&[0,1].includes(op.padding)&&op.sx>=1&&op.sy>=1&&(depth?(wc===1&&wi===ic&&oc===ic&&op.depth===1):(wc===oc&&wi===ic)),"conv "+idx);
   let py=op.padding===0?Math.floor(Math.max(0,(oh-1)*op.sy+kh-ih)/2):0,px=op.padding===0?Math.floor(Math.max(0,(ow-1)*op.sx+kw-iw)/2):0;
   check(oh===(op.padding===0?Math.ceil(ih/op.sy):Math.floor((ih-kh)/op.sy)+1)&&ow===(op.padding===0?Math.ceil(iw/op.sx):Math.floor((iw-kw)/op.sx)+1),"conv size "+idx);
   let az=a.z[0],wz=w.z[0],factor=a.sc[0]*w.sc[0],bs=bias.sc[0];check(Math.abs(bs-factor)<=factor*1e-6&&bias.z[0]===0,"bias quant "+idx);
   let ww=Int16Array.from(w.data,v=>v-wz),xx=Int16Array.from(x,v=>v-az),lo=op.act===3?Math.max(0,o.z[0]):0,hi=op.act===3?Math.min(255,Math.round(6/o.sc[0]+o.z[0])):255,os=o.sc[0],oz=o.z[0],bv=bias.data;
   if(!depth&&kh===1&&kw===1&&op.sx===1&&op.sy===1&&px===0&&py===0){
    for(let p=0;p<oh*ow;p++){let s=p*ic,t=p*oc;for(let c=0;c<oc;c++){let q=c*ic,acc=0,k=0;for(;k+7<ic;k+=8)acc+=xx[s+k]*ww[q+k]+xx[s+k+1]*ww[q+k+1]+xx[s+k+2]*ww[q+k+2]+xx[s+k+3]*ww[q+k+3]+xx[s+k+4]*ww[q+k+4]+xx[s+k+5]*ww[q+k+5]+xx[s+k+6]*ww[q+k+6]+xx[s+k+7]*ww[q+k+7];for(;k<ic;k++)acc+=xx[s+k]*ww[q+k];y[t+c]=Math.max(lo,Math.min(hi,Math.round((acc*factor+bv[c]*bs)/os+oz)));}}
   }else{
    for(let v=0;v<oh;v++)for(let u=0;u<ow;u++)for(let c=0;c<oc;c++){let acc=0;for(let j=0;j<kh;j++){let iy=v*op.sy+j-py;if(iy<0||iy>=ih)continue;for(let l=0;l<kw;l++){let ix=u*op.sx+l-px;if(ix<0||ix>=iw)continue;let p=(iy*iw+ix)*ic;if(depth)acc+=xx[p+c]*ww[(j*kw+l)*oc+c];else{let q=((c*kh+j)*kw+l)*ic;for(let k=0;k<ic;k++)acc+=xx[p+k]*ww[q+k];}}}y[(v*ow+u)*oc+c]=Math.max(lo,Math.min(hi,Math.round((acc*factor+bv[c]*bs)/os+oz)));}
   }
  }else if(op.type===0){let b=ts[op.in[1]],z=get(op.in[1]);check(op.act===0&&b.type===3&&z.length===x.length&&y.length===x.length&&JSON.stringify(a.shape)===JSON.stringify(b.shape)&&JSON.stringify(a.shape)===JSON.stringify(o.shape),"add");for(let k=0;k<y.length;k++)y[k]=quant(qreal(x[k],a)+qreal(z[k],b),o);}
  else if(op.type===22){check(y.length===x.length&&a.sc[0]===o.sc[0]&&a.z[0]===o.z[0],"reshape");y.set(x);}
  else if(op.type===114){check(y.length===x.length,"requant");for(let k=0;k<y.length;k++)y[k]=quant(qreal(x[k],a),o);}
  else if(op.type===2){check(op.axis===1&&op.act===0&&o.shape[0]===1,"concat");let p=0;for(let j of op.in){let t=ts[j],z=get(j);check(t.shape[0]===1&&t.shape.slice(2).join()===o.shape.slice(2).join()&&t.sc[0]===o.sc[0]&&t.z[0]===o.z[0],"concat quant");y.set(z,p);p+=z.length;}check(p===y.length,"concat size");}
  else if(op.type===14){check(y.length===x.length,"logistic");for(let k=0;k<y.length;k++)y[k]=quant(1/(1+Math.exp(-qreal(x[k],a))),o);}
  else if(op.type===6){check(o.type===0&&y.length===x.length,"dequant");for(let k=0;k<y.length;k++)y[k]=qreal(x[k],a);}
  else throw Error("unsupported "+op.type);
  values.set(op.out[0],y);trace.push({index:idx,type:op.type,length:y.length,sha256:sha256(new Uint8Array(y.buffer,y.byteOffset,y.byteLength))});
 }
 let rawBoxes=values.get(250),rawScores=values.get(257),boxes=values.get(251),scores=values.get(258),anchors=ts[1].data;check(rawBoxes.length===1917*4&&rawScores.length===1917*91&&anchors.length===1917*4,"head");
 return {rawBoxes,rawScores,boxes,scores,anchors,boxQuant:[ts[250].sc[0],ts[250].z[0]],scoreQuant:[ts[257].sc[0],ts[257].z[0]],trace};
}
function postSSD(z){let cand=[];for(let i=0;i<1917;i++){let c=1;for(let j=2;j<91;j++)if(z.scores[i*91+j]>z.scores[i*91+c])c=j;let score=z.scores[i*91+c];if(score<.5)continue;let p=i*4,[ay,ax,ah,aw]=z.anchors.slice(p,p+4),cy=z.boxes[p]/10*ah+ay,cx=z.boxes[p+1]/10*aw+ax,h=Math.exp(z.boxes[p+2]/5)*ah,w=Math.exp(z.boxes[p+3]/5)*aw,box=[cy-h/2,cx-w/2,cy+h/2,cx+w/2];if(box.some(x=>!Number.isFinite(x))||!(h>0&&w>0))throw Error("box");cand.push({anchor:i,category:c,score,box});}cand.sort((a,b)=>b.score-a.score||a.anchor-b.anchor);let kept=[],area=b=>(b[2]-b[0])*(b[3]-b[1]);for(let v of cand){if(kept.some(k=>{let a=v.box,b=k.box,n=Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));return n/(area(a)+area(b)-n)>.6;}))continue;kept.push(v);if(kept.length===20)break;}return {candidateCount:cand.length,detections:kept};}
function b64SSD(a){const s="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let r="";for(let i=0;i<a.length;i+=3){let x=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);r+=s[(x>>>18)&63]+s[(x>>>12)&63]+(i+1<a.length?s[(x>>>6)&63]:"=")+(i+2<a.length?s[x&63]:"=");}return r;}
