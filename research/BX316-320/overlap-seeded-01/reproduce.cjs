#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
const blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const load=(p,n)=>vm.runInNewContext(read(p).toString()+'\n({'+n+'})');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),rel=json(path.join(base,'relative-results.json'));
const batches=saved.sources.map(s=>{let b=read(path.join(base,s.file));if(blob(b)!==s.blob)throw Error('feature pin');let j=JSON.parse(b);if(j.errors.length||j.data.length!==s.count)throw Error('inventory');return j});
let data=batches.flatMap(x=>x.data);
const {verify}=load(path.join(base,'verify.js'),'verify'),{evaluate}=load(path.join(base,'evaluate.js'),'evaluate'),{relative}=load(path.join(base,'relative.js'),'relative');
const bc=path.join(root,'research/BX311-315/typed-affinity-01/features.js'),fns=load(bc,'visual,descriptor');
const report={mode:'stored-feature replay',checks:verify(saved,data)};
const recalc=()=>{let z=evaluate(data,fns.visual);for(let k of Object.keys(z))eq(z[k],saved[k],k);let r=relative(z);for(let k of Object.keys(r))eq(r[k],rel[k],'relative '+k)};
recalc();
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==5)throw Error('provide pinned decoder.js and model.tflite');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),mb=read(mp),prev=path.join(root,'research/BX311-315/mobilenet-pilot-02'),smoke=json(path.join(prev,'smoke.json')),mc=path.join(prev,'mobile.js');
 if(blob(read(dp))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(mb)!==smoke.model.blob||sha(mb)!==smoke.model.sha256)throw Error('dependency pin');
 for(let b of batches)if(b.code_blob!==blob(read(mc))||b.baseline_blob!==blob(read(bc)))throw Error('code pin');
 const api=load(mc,'bytes,sha256,parse,resize,run'),model=api.parse(mb),decoder=require(dp),mf=json(path.join(root,'research/datasets/libphash-cc0/manifest.json')).files;
 data=data.map(old=>{let r=mf.find(x=>x.sha256===old.id);if(!r)throw Error('manifest');let p=path.resolve(root,r.path);if(!p.startsWith(root+path.sep))throw Error('path');let b=read(p);if(b.length!==r.bytes||blob(b)!==r.sha||sha(b)!==r.sha256)throw Error('media pin');let im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});if(im.width!==r.width||im.height!==r.height)throw Error('dimensions');let input=api.resize(im),z=api.run(model,input,false,false);let x={id:r.sha256,file:r.file,subject:r.subject,family:r.family??null,width:im.width,height:im.height,visual:fns.descriptor(im),input_sha256:api.sha256(input),embedding:z.embedding,embedding_scale:z.embeddingScale,embedding_zero:z.embeddingZero};eq(x,old,old.id);return x});
 recalc();report.mode='fresh actual neural inference + replay';report.fresh=data.length;
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite]');
console.log(JSON.stringify(report,null,2));
