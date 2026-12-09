#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p)),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),check=json(path.join(base,'check.json'));
if(blob(read(path.join(base,'results.json')))!==check.results_blob||blob(read(path.join(base,'verify.js')))!==check.verify_blob)throw Error('result pin');
const src=saved.pins.map(p=>{let b=read(path.join(root,p.path));if(blob(b)!==p.blob)throw Error('source pin '+p.path);return b});
const p=JSON.parse(src[0]),batches=src.slice(1,5).map(x=>JSON.parse(x)),data=batches.flatMap(x=>x.data),prior=JSON.parse(src[6]);if(batches.some(x=>x.errors.length||x.protocol_blob!==blob(src[0])))throw Error('batch');
const load=(s,n)=>vm.runInNewContext(s.toString()+'\n({'+n+'})'),{evaluate}=load(src[5],'evaluate'),{verify}=load(read(path.join(base,'verify.js')),'verify');
const calc=evaluate(p,data,prior);for(let k of Object.keys(calc))eq(calc[k],saved[k],k);
const checks=verify(p,data,prior,saved);eq(checks,check.checks,'alternate checks');
const dd=json(path.join(base,'dedup.json')),hashes=dd.pins.map(z=>{let b=read(path.join(root,z.path));if(blob(b)!==z.blob)throw Error('dedup pin');return JSON.parse(b)}),old=hashes.slice(0,11).flatMap((x,i)=>(i<3?x.files:x.data).map(z=>z.sha256)),now=hashes.slice(11).flatMap(x=>x.data.map(z=>z.sha256));eq([old.length,new Set(old).size,now.length,new Set(now).size,now.filter(x=>old.includes(x))],[dd.prior,dd.priorDistinct,dd.new,dd.newDistinct,dd.collisions],'dedup');
let fresh=0;
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==6)throw Error('usage: node reproduce.cjs --fresh decoder.js model.tflite /path/to/val2017');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),cr=path.resolve(process.argv[5]),mb=read(mp),mc=read(path.join(base,'../capacity-03/mobile-half.js')),lc=read(path.join(base,'../auto-crop-06/localize.js')),ic=read(path.join(base,'infer.js'));
 if(sha(mb)!=='3cc6d2ca460abd2e0f699a6d0d2550c6b61c6e3b0e27a3616e384ea74cb86f43')throw Error('model hash');
 for(let b of batches)if(b.model_blob!==blob(mb)||b.model_code_blob!==blob(mc)||b.localizer_blob!==blob(lc)||b.infer_blob!==blob(ic)||b.decoder_blob!==blob(read(dp)))throw Error('dependency pin');
 const api=load(mc,'bytes,sha256,parse,resize,run'),loc=load(lc,'propose,crop,overlap'),{runOne}=load(ic,'runOne'),model=api.parse(mb),decode=require(dp);
 for(let i=0;i<data.length;i++){let x=data[i],a=p.selected[i],file=path.resolve(cr,a.file_name);if(!file.startsWith(cr+path.sep))throw Error('path');let b=read(file);if(blob(b)!==x.source_blob||sha(b)!==x.sha256||b.length!==x.bytes)throw Error('media pin');let im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});let z=runOne(a,im,api,model,loc);for(let k of Object.keys(z))eq(z[k],x[k],'fresh '+x.id+' '+k);fresh+=Object.keys(z.outputs).length;}
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite val2017]');
console.log(JSON.stringify({checks,dedup:dd.collisions.length,fresh},null,2));
