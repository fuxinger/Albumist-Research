#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p)),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const saved=json(path.join(base,'results.json')),check=json(path.join(base,'check.json'));
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
if(blob(read(path.join(base,'results.json')))!==check.results_blob||blob(read(path.join(base,'verify.js')))!==check.verify_blob)throw Error('result pin');
const src=saved.source_pins.map(p=>{let b=read(path.join(root,p.path));if(blob(b)!==p.blob)throw Error('source pin '+p.path);return b});
const j=src.slice(0,11).map(JSON.parse),cub=j.slice(0,4).flatMap(x=>x.data),old=j.slice(4,8).flatMap(x=>x.data),proxy=j[8].data,oldProxy=j[9].data,prior=j[10];
const load=(s,n)=>vm.runInNewContext(s.toString()+'\n({'+n+'})'),{evaluate}=load(src[11],'evaluate'),{verify}=load(read(path.join(base,'verify.js')),'verify'),args=[cub,old,proxy,oldProxy,prior];
const calc=evaluate(...args);for(let k of Object.keys(calc))eq(calc[k],saved[k],k);const checks=verify(saved,...args);eq(checks,check.checks,'alternate replay');let fresh=0;
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==6)throw Error('usage: node reproduce.cjs --fresh /path/decoder.js /path/model.tflite /path/CUB-root (contains images/)');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),cr=path.resolve(process.argv[5]),mb=read(mp),code=read(path.join(base,'../capacity-03/mobile-half.js')),loc=read(path.join(base,'localize.js'));
 if(blob(read(dp))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(mb)!=='9e1cfe5f512774a651ce19aab416789463b69665'||sha(mb)!=='3cc6d2ca460abd2e0f699a6d0d2550c6b61c6e3b0e27a3616e384ea74cb86f43'||blob(code)!=='99f15dcfd68cc293420e9570121d2df83d0cdc80')throw Error('dependency pin');
 for(let b of [...j.slice(0,4),j[8]])if(b.code_blob!==blob(loc)||b.model_code_blob!==blob(code)||b.model_blob!==blob(mb)||b.decoder_blob!==blob(read(dp)))throw Error('batch pin');
 const selb=read(path.join(base,'../bird-resolution-05/selection.json')),mfb=read(path.join(root,'research/datasets/libphash-cc0/manifest.json'));if(j.slice(0,4).some(b=>b.selection_blob!==blob(selb))||j[8].manifest_blob!==blob(mfb))throw Error('manifest pin');
 const sel=JSON.parse(selb),mf=JSON.parse(mfb).files,api=load(code,'bytes,sha256,parse,resize,run'),{propose,crop,overlap}=load(loc,'propose,crop,overlap'),model=api.parse(mb),decode=require(dp);
 const run=(x,b)=>{
  if(sha(b)!==(x.sha256||x.id)||blob(b)!==x.source_blob)throw Error('media pin');
  const im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});eq([im.width,im.height],[x.width,x.height],'shape');
  const l=propose(im);for(let k of ['auto','center','windows'])eq(l[k],x[k],k);
  for(let k of ['auto','center']){let input=api.resize(crop(im,l[k])),z=api.run(model,input),out={input_sha256:api.sha256(input),logits:z.logits};if(x.oracle)out.geometry=overlap(l[k],x.oracle);eq(out,x.outputs[k],'fresh output');fresh++;}
 };
 for(let x of cub){let p=path.resolve(cr,sel.selected.find(s=>s.id===x.id).path);if(!p.startsWith(cr+path.sep))throw Error('path');run(x,read(p))}
 for(let x of proxy){let p=path.resolve(root,mf.find(r=>r.sha256===x.id).path);if(!p.startsWith(root+path.sep))throw Error('path');run(x,read(p))}
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite CUB-root]');
console.log(JSON.stringify({checks,fresh},null,2));
