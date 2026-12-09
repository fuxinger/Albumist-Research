#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p)),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),oldBase=path.join(base,'../coco-multilabel-07'),oldFiles=Array.from({length:4},(_,i)=>read(path.join(oldBase,'batch-'+i+'.json'))),old=oldFiles.flatMap(b=>JSON.parse(b).data);
const src=saved.pins.map(p=>{let b=read(path.join(root,p.path));if(blob(b)!==p.blob)throw Error('source pin '+p.path);return b});
const batches=src.slice(0,16).map(b=>JSON.parse(b)),data=batches.flatMap(b=>b.data),selection=JSON.parse(src[16]),prior=JSON.parse(src[17]),reference=JSON.parse(src[18]);
if(batches.some(b=>b.errors.length))throw Error('batch errors');
const load=(s,n)=>vm.runInNewContext(s.toString()+'\n({'+n+'})'),vf=read(path.join(base,'verify.js')),{verifyPart}=load(vf,'verifyPart'),{evaluate}=load(read(path.join(base,'evaluate.js')),'evaluate');
const calc=evaluate(selection,prior,reference,data);for(let k of Object.keys(calc))eq(calc[k],saved[k],k);
const checks=[];
for(let v of ['full','center','oracle']){
 const c=json(path.join(base,'check-'+v+'.json'));
 if(c.result_blob!==blob(read(path.join(base,'results.json')))||c.verify_blob!==blob(vf))throw Error('check pin');
 eq(c.source_blobs,[blob(src[16]),blob(src[17]),...oldFiles.map(blob)],'source blobs');
 let result=verifyPart(selection,prior,old,data.filter(x=>x.arm===v),saved,v);eq(result,c.check,'check '+v);checks.push(result);
}
let fresh=0;
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==6)throw Error('usage: node reproduce.cjs --fresh decoder.js model.tflite val2017');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),cr=path.resolve(process.argv[5]),mb=read(mp),mc=read(path.join(base,'mobile-full-fast.js')),lc=read(path.join(base,'../auto-crop-06/localize.js')),p=json(path.join(base,'protocol.json'));
 if(sha(mb)!==p.model.sha256||blob(mb)!==p.model.blob)throw Error('model pin');
 for(let b of batches)if(b.code_blob!==blob(mc)||b.decoder_blob!==blob(read(dp))||b.model_blob!==blob(mb)||b.selection_blob!==blob(src[16])||(b.localizer_blob&&b.localizer_blob!==blob(lc)))throw Error('dependency pin');
 const api=load(mc,'bytes,sha256,parse,resize,run'),loc=load(lc,'crop'),model=api.parse(mb),decode=require(dp);
 for(let x of data){let a=selection.selected.find(a=>a.id===x.id),f=path.resolve(cr,a.file_name);if(!f.startsWith(cr+path.sep))throw Error('path');let b=read(f);if(blob(b)!==x.source_blob||sha(b)!==x.sha256)throw Error('image pin');
 let im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});eq([im.width,im.height],[x.width,x.height],'shape');
 let input=api.resize(x.arm==='full'?im:loc.crop(im,x.rect)),z=api.run(model,input);eq(api.sha256(input),x.input_sha256,'input');eq(z.logits,x.logits,'fresh logits');fresh++;}
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite val2017]');
console.log(JSON.stringify({checks,fresh},null,2));
