"use strict";
// Extracted from the actually executed connector procedure; standalone wrapper not separately run.
// read(repo,path,ref,encoding) returns {sha,content}; protocol is external-protocol.json.
async function runExternal(read,repo,head,protocol,key) {
 const d=await read("jpeg-js/jpeg-js","lib/decoder.js","v0.4.4","utf-8");
 if(d.sha!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder");
 const mod={exports:null};new Function("module","tools","ALL_TOOLS","globalThis","window","XMLHttpRequest","fetch","process","require","console",d.content)(mod,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined);
 const p=protocol.models.find(x=>x.key===key),cf=await read(repo,p.code,head,"utf-8");
 if(cf.sha!==p.codeBlob)throw Error("code");
 const api=new Function(cf.content+"\nreturn {bytes,sha256,parse,resize,run};")();
 const mf=await read(p.repository,p.path,p.ref,"base64"),mb=api.bytes(mf.content);
 if(mf.sha!==p.blob||api.sha256(mb)!==p.sha256)throw Error("model");
 const model=api.parse(mb),rows=[];
 for(const x of protocol.rows){
  const f=await read(protocol.source,x.path,protocol.sourceCommit,"base64"),b=api.bytes(f.content);
  if(f.sha!==x.blob||b.length!==x.bytes)throw Error("photo pin");
  const im=mod.exports(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128}),input=api.resize(im),start=Date.now(),z=api.run(model,input);
  rows.push({...x,sha256:api.sha256(b),width:im.width,height:im.height,inputSha256:api.sha256(input),logits:Array.from(z.logits),ms:Date.now()-start});
 }
 return {head,model:p,decoderBlob:d.sha,rows};
}
module.exports={runExternal};
