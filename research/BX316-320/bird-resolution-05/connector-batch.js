// Pinned external challenge using existing model implementations.
async function runBatch(read,selection){
 const old="research/BX311-315/mobilenet-pilot-02/mobile.js",half="research/BX316-320/capacity-03/mobile-half.js",src="google-coral/test_data",rev="104342d2d3480b3e66203073dac24f4e2dbb4c41";
 const models=[];
 for(const [key,p,filename,hash,blob] of [["small",old,"mobilenet_v1_0.25_128_quant.tflite","cb273c23ee76374b05b9583177e28aa19744858a7679c56a250e83d0333da785","22b67d6a63753ad9907a4c8505632479ac439b94"],["half",half,"mobilenet_v1_0.5_160_quant.tflite","3cc6d2ca460abd2e0f699a6d0d2550c6b61c6e3b0e27a3616e384ea74cb86f43","9e1cfe5f512774a651ce19aab416789463b69665"]]){
  const c=await read(p),api=new Function(c.content+"\nreturn {bytes,sha256,parse,resize,run};")(),m=await read(filename,"base64",src,rev),b=api.bytes(m.content);if(m.sha!==blob||api.sha256(b)!==hash)throw Error("model pin");
  models.push({key,api,model:api.parse(b),code_blob:c.sha,model_blob:m.sha});
 }
 const d=await read("lib/decoder.js","utf-8","jpeg-js/jpeg-js","v0.4.4");if(d.sha!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder pin");
 const mod={exports:null};new Function("module","tools","ALL_TOOLS","globalThis","window","XMLHttpRequest","fetch","process","require","console",d.content)(mod,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined);

 const data=[],errors=[];
 function tiny(im){let out=new Uint8Array(32*32*3);for(let y=0;y<32;y++)for(let x=0;x<32;x++){let x0=x*im.width/32,x1=(x+1)*im.width/32,y0=y*im.height/32,y1=(y+1)*im.height/32;for(let k=0;k<3;k++){let sum=0,weight=0;for(let j=Math.floor(y0);j<Math.ceil(y1);j++)for(let i=Math.floor(x0);i<Math.ceil(x1);i++){if(i>=im.width||j>=im.height)continue;let w=(Math.min(x1,i+1)-Math.max(x0,i))*(Math.min(y1,j+1)-Math.max(y0,j));sum+=w*im.data[(j*im.width+i)*3+k];weight+=w}out[(y*32+x)*3+k]=Math.round(sum/weight)}}return {width:32,height:32,data:out}}
 function crop(im,box){let [x,y,w,h]=box,x0=Math.max(0,Math.floor(x)),y0=Math.max(0,Math.floor(y)),x1=Math.min(im.width,Math.ceil(x+w)),y1=Math.min(im.height,Math.ceil(y+h));if(x1<=x0||y1<=y0)throw Error("box");let a=new Uint8Array((x1-x0)*(y1-y0)*3),offset=0;for(let j=y0;j<y1;j++){let row=im.data.subarray((j*im.width+x0)*3,(j*im.width+x1)*3);a.set(row,offset);offset+=row.length}return {width:x1-x0,height:y1-y0,data:a}}
 for(const r of selection){try{
  const f=await read(r.path,"base64","tzler/birds","037aaf4f9d20a461397ef939d2bcca606c99e251"),a=models[0].api.bytes(f.content);
  const im=mod.exports(a,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});
  if(im.width<32||im.height<32||im.data.length!==im.width*im.height*3)throw Error("shape");
  const variants={full:im,tiny:tiny(im),crop:crop(im,r.box)},out={...r,blob:f.sha,sha256:models[0].api.sha256(a),bytes:a.length,dimensions:Object.fromEntries(Object.entries(variants).map(([k,v])=>[k,[v.width,v.height]])),outputs:{}};
  for(const {key,api,model} of models){out.outputs[key]={};for(let [k,v] of Object.entries(variants)){let input=api.resize(v),z=api.run(model,input);if(z.logits.length!==1001||z.logits.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("logits");out.outputs[key][k]={input_sha256:api.sha256(input),logits:z.logits}}}
  data.push(out);
 }catch(e){errors.push({path:r.path,error:String(e)})}}
 return {models:models.map(({key,code_blob,model_blob})=>({key,code_blob,model_blob})),decoder_blob:d.sha,data,errors};
}
