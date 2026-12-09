// Pinned external challenge using existing model implementations.
async function runBatch(read,paths){
 const old="research/BX311-315/mobilenet-pilot-02/mobile.js",half="research/BX316-320/capacity-03/mobile-half.js",src="google-coral/test_data",rev="104342d2d3480b3e66203073dac24f4e2dbb4c41";
 const models=[];
 for(const [key,p,filename,hash,blob] of [["small",old,"mobilenet_v1_0.25_128_quant.tflite","cb273c23ee76374b05b9583177e28aa19744858a7679c56a250e83d0333da785","22b67d6a63753ad9907a4c8505632479ac439b94"],["half",half,"mobilenet_v1_0.5_160_quant.tflite","3cc6d2ca460abd2e0f699a6d0d2550c6b61c6e3b0e27a3616e384ea74cb86f43","9e1cfe5f512774a651ce19aab416789463b69665"]]){
  const c=await read(p),api=new Function(c.content+"\nreturn {bytes,sha256,parse,resize,run};")(),m=await read(filename,"base64",src,rev),b=api.bytes(m.content);if(m.sha!==blob||api.sha256(b)!==hash)throw Error("model pin");
  models.push({key,api,model:api.parse(b),code_blob:c.sha,model_blob:m.sha});
 }
 const d=await read("lib/decoder.js","utf-8","jpeg-js/jpeg-js","v0.4.4");if(d.sha!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder pin");
 const mod={exports:null};new Function("module","tools","ALL_TOOLS","globalThis","window","XMLHttpRequest","fetch","process","require","console",d.content)(mod,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined);
 const data=[],errors=[];
 for(const path of paths){try{
  const f=await read(path,"base64","YoongiKim/CIFAR-10-images","d7d05618061fe37d830fb0419063d113c575ccbc"),a=models[0].api.bytes(f.content);
  const im=mod.exports(a,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:1,maxMemoryUsageInMB:32});
  if(im.width!==32||im.height!==32||im.data.length!==3072)throw Error("shape");
  const out={path,blob:f.sha,sha256:models[0].api.sha256(a),bytes:a.length,width:im.width,height:im.height,outputs:{}};
  for(const {key,api,model} of models){const input=api.resize(im),z=api.run(model,input);if(z.logits.length!==1001||z.logits.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("logits");out.outputs[key]={input_sha256:api.sha256(input),logits:z.logits};}
  data.push(out);
 }catch(e){errors.push({path,error:String(e)})}}
 return {models:models.map(({key,code_blob,model_blob})=>({key,code_blob,model_blob})),decoder_blob:d.sha,data,errors};
}
