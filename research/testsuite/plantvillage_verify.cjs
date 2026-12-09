#!/usr/bin/env node
"use strict";
// Verify original PlantVillage RGB bytes, license metadata, physical leaf groups,
// and frozen pilot on the same twelve inputs. No product-quality claim.
const PREFIX="research/datasets/git2000/plantvillage/";
const SOURCE="spMohanty/PlantVillage-Dataset", PIN="7f7ecc7e1eaca78107e3affe7cb5abd9427e139a";
const LICENSE="CC BY-SA 3.0", DECODER="1982481806e5fe29bd38cb008297f35731ade20b";
function inventory(batches, priorHashes=[]) {
 const hashes=new Set(priorHashes), paths=new Set(), records=[];
 for(const m of batches) {
  if(m.source!==SOURCE||m.ref!==PIN||m.license!==LICENSE||!m.author||!/^[a-f0-9]{40}$/.test(m.mapBlob)||!/^[a-f0-9]{40}$/.test(m.sourceTree)||!Array.isArray(m.records)||!m.records.length)throw Error("manifest provenance");
  for(const r of m.records) {
   if(typeof r.class!=="string"||!r.class||/[\\/]/.test(r.class)||r.class.includes("..")||typeof r.leaf!=="string"||!r.leaf.startsWith(r.class+":")||!/^\d+$/.test(r.leaf.slice(r.class.length+1)))throw Error("leaf identity");
   const prefix="raw/color/"+r.class+"/";
   if(typeof r.sourcePath!=="string"||!r.sourcePath.startsWith(prefix))throw Error("source path");
   const name=r.sourcePath.slice(prefix.length);
   if(!name||/[\\/]/.test(name)||name.includes("..")||! /\.jpe?g$/i.test(name)||r.path!==PREFIX+"photos/"+r.class+"/"+name)throw Error("destination path");
   if(!/^[a-f0-9]{40}$/.test(r.sourceBlob)||!/^[a-f0-9]{64}$/.test(r.sha256)||!Number.isSafeInteger(r.bytes)||r.bytes<=0||paths.has(r.path)||hashes.has(r.sha256))throw Error("duplicate or invalid record");
   paths.add(r.path);hashes.add(r.sha256);records.push(r);
  }
 }
 if(!records.length)throw Error("empty corpus");
 return records;
}
function verifyPhoto(r,b,sha256,blob,decode) {
 if(b.length!==r.bytes||sha256(b)!==r.sha256||blob(b)!==r.sourceBlob)throw Error("photo bytes "+r.path);
 const im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxMemoryUsageInMB:128});
 if(im.width!==256||im.height!==256||im.data.length!==3*256*256)throw Error("unexpected original RGB shape "+r.path);
 return im;
}
function comparePilot(got,expected){
 if(got.pairs.length!==expected.pairs.length||got.pairs.length!==66)throw Error("pair cardinality");
 for(let i=0;i<got.pairs.length;i++){
  const a=got.pairs[i],b=expected.pairs[i];
  for(const k of ["i","j","relation"])if(a[k]!==b[k])throw Error("pair label");
  for(const k of ["hist","dh","hybrid"])if(!Number.isFinite(a[k])||Math.abs(a[k]-b[k])>1e-12)throw Error("pair score");
 }
 for(const k of Object.keys(expected.metrics))for(const m of Object.keys(expected.metrics[k])){
  if(!Number.isFinite(got.metrics[k]?.[m])||Math.abs(got.metrics[k][m]-expected.metrics[k][m])>1e-12)throw Error("metric "+k+" "+m);
 }
 return 66;
}
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
 const root=path.resolve(__dirname,"../.."),dir=path.join(root,PREFIX),old=path.join(root,"research/datasets/git2000");
 const [decoderPath,out]=process.argv.slice(2);if(!decoderPath||!out)throw Error("usage: plantvillage_verify.cjs PINNED_DECODER OUTPUT_JSON");
 const sha256=b=>crypto.createHash("sha256").update(b).digest("hex"),blob=b=>crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");
 const d=fs.readFileSync(decoderPath);if(blob(d)!==DECODER)throw Error("decoder pin");const dm={exports:{}};new Function("module","exports",d.toString("utf8"))(dm,dm.exports);
 const read=p=>JSON.parse(fs.readFileSync(p,"utf8"));
 let prior=[];for(const f of fs.readdirSync(old).filter(x=>/^batch-[0-9]+\.json$/.test(x)))prior.push(...read(path.join(old,f)).items.map(x=>x.sha256));
 if(fs.existsSync(path.join(old,"bulk-manifest.json")))prior.push(...read(path.join(old,"bulk-manifest.json")).map(x=>x.sha256));
 const batches=fs.readdirSync(dir).filter(x=>/^batch-.*\.json$/.test(x)).sort().map(x=>read(path.join(dir,x)));
 const records=inventory(batches,prior), expected=read(path.join(dir,"identity-evidence.json")), cache=new Map(), required=new Set(expected.readback.map(x=>x.path));
 const actual=[];function walk(p){for(const x of fs.readdirSync(p,{withFileTypes:true})){const q=path.join(p,x.name);if(x.isSymbolicLink())throw Error("symlink");if(x.isDirectory())walk(q);else if(x.isFile())actual.push(path.relative(root,q).split(path.sep).join("/"));else throw Error("not regular file");}}
 walk(path.join(dir,"photos"));if(JSON.stringify(actual.sort())!==JSON.stringify(records.map(r=>r.path).sort()))throw Error("unregistered or missing files");
 let controls=0;for(const r of records){const b=fs.readFileSync(path.join(root,r.path)),im=verifyPhoto(r,b,sha256,blob,dm.exports);if(required.has(r.path))cache.set(r.path,{leaf:r.leaf,class:r.class,image:im});if(!controls){try{verifyPhoto({...r,sha256:"0".repeat(64)},b,sha256,blob,dm.exports)}catch(e){controls++}}}
 try{inventory([...batches,batches[0]],prior)}catch(e){controls++}
 if(controls!==2||cache.size!==12)throw Error("negative controls or missing pilot");
 const pilot=require(path.join(dir,"identity_pilot.cjs")),got=pilot.evaluate(expected.readback.map(r=>cache.get(r.path)));
 const pairChecks=comparePilot(got,expected);
 const result={count:records.length,bytes:records.reduce((s,r)=>s+r.bytes,0),leafGroups:new Set(records.map(r=>r.leaf)).size,negativeControls:controls,pairChecks,metrics:got.metrics,scope:"physical bytes, license metadata, strict RGB decode, fixed pilot replay; not scientific or product acceptance"};
 fs.writeFileSync(out,JSON.stringify(result,null,2)+"\n");console.log(JSON.stringify(result));
}
module.exports={inventory,verifyPhoto,comparePilot};
