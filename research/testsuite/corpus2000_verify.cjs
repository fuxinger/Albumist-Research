#!/usr/bin/env node
"use strict";
// Offline physical corpus integrity; never equate decoding with legal or scientific admission.
function verifyInventory(items) {
  const unique=new Set(),paths=new Set();
  for(const r of items){
    if(!/^[0-9a-f]{64}$/.test(r.sha256)||!Number.isSafeInteger(r.bytes)||r.bytes<=0||!Number.isSafeInteger(r.width)||r.width<=0||!Number.isSafeInteger(r.height)||r.height<=0||!r.author||!(r.source_page||r.page)||!r.license)throw Error("invalid item metadata");
    if(r.destination!=="research/datasets/git2000/photos/"+r.sha256+".jpg"||unique.has(r.sha256)||paths.has(r.destination))throw Error("duplicate or invalid destination");
    unique.add(r.sha256);paths.add(r.destination);
  }
  return {count:unique.size,bytes:items.reduce((s,r)=>s+r.bytes,0),target:2000};
}
function verifyPhoto(r,b,sha256,decode) {
  if(b.length!==r.bytes||sha256(b)!==r.sha256)throw Error("byte integrity: "+r.destination);
  const im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxMemoryUsageInMB:128});
  if(im.width!==r.width||im.height!==r.height||im.data.length!==3*im.width*im.height)throw Error("decode dimensions: "+r.destination);
  return {sha256:r.sha256,width:im.width,height:im.height,bytes:b.length};
}
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),root=path.resolve(__dirname,"../.."),dir=path.join(root,"research/datasets/git2000");const decoderPath=process.argv[2],out=process.argv[3];if(!decoderPath||!out)throw Error("usage: corpus2000_verify.cjs PINNED_DECODER OUTPUT_JSON");const d=fs.readFileSync(decoderPath);const blob=b=>crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");if(blob(d)!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder pin");const m={exports:{}};new Function("module","exports",d.toString("utf8"))(m,m.exports);const sha=b=>crypto.createHash("sha256").update(b).digest("hex");let items=[];for(const f of fs.readdirSync(dir).filter(x=>/^batch-[0-9]+\.json$/.test(x)).sort())items.push(...JSON.parse(fs.readFileSync(path.join(dir,f),"utf8")).items);const bulk=path.join(dir,"bulk-manifest.json");if(fs.existsSync(bulk))items.push(...JSON.parse(fs.readFileSync(bulk,"utf8")));const inventory=verifyInventory(items),expected=items.map(x=>path.basename(x.destination)).sort(),actual=fs.readdirSync(path.join(dir,"photos")).sort();if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error("unregistered or missing photo files");let controls=0;for(const [i,r] of items.entries()){const b=fs.readFileSync(path.join(root,r.destination));if(r.blob&&blob(b)!==r.blob)throw Error("photo blob mismatch");verifyPhoto(r,b,sha,m.exports);if(i===0){try{verifyPhoto({...r,sha256:"0".repeat(64)},b,sha,m.exports)}catch(e){controls++}}}if(items.length){try{verifyInventory([...items,items[0]])}catch(e){controls++}if(controls!==2)throw Error("negative controls failed");}const result={...inventory,negativeControls:controls,scope:"actual bytes and strict decode only; rights, privacy, family, scientific admission pending"};fs.writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify(result));}
module.exports={verifyInventory,verifyPhoto};
