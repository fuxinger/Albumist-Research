#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
const blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const load=(p,n)=>vm.runInNewContext(read(p).toString()+'\n({'+n+'})');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),prev=path.join(base,'../overlap-seeded-01'),priorPath=path.join(prev,'results.json'),labelsPath=path.join(base,'class-labels.json');
if(blob(read(priorPath))!==saved.prior_blob||blob(read(labelsPath))!=='5cca8b9ea0e0db74cf48cf6584efad4520a39323')throw Error('label reference');
const prior=json(priorPath),labelFile=json(labelsPath),names=labelFile.labels;
if(labelFile.blob!==saved.labels_blob)throw Error('source label pin');
const batches=saved.sources.map(s=>{let b=read(path.join(base,s.file));if(blob(b)!==s.blob)throw Error('feature pin');let j=JSON.parse(b);if(j.errors.length||j.data.length!==s.count)throw Error('inventory');return j});
let data=batches.flatMap(x=>x.data),priorData=prior.sources.flatMap(s=>{const b=read(path.join(prev,s.file));if(blob(b)!==s.blob)throw Error('prior feature pin');return JSON.parse(b).data});
if(data.length!==35||priorData.length!==27)throw Error('inventory');
for(let i=0;i<27;i++){let {logits,...old}=data[i];eq(old,priorData[i],'prior '+i)}
const {verify}=load(path.join(base,'verify.js'),'verify'),{evaluate}=load(path.join(base,'evaluate.js'),'evaluate');
const report={mode:'stored feature replay',priorRecordsExact:27,checks:verify(saved,data,prior,names)};
const recalc=()=>{let z=evaluate(data,prior,names);for(let k of Object.keys(z))eq(z[k],saved[k],k)};
recalc();
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==5)throw Error('provide pinned decoder.js and model.tflite');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),mb=read(mp),mobile=path.join(root,'research/BX311-315/mobilenet-pilot-02'),smoke=json(path.join(mobile,'smoke.json')),mc=path.join(mobile,'mobile.js'),bc=path.join(root,'research/BX311-315/typed-affinity-01/features.js'),ec=path.join(base,'extract.js');
 if(blob(read(dp))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(mb)!==smoke.model.blob||sha(mb)!==smoke.model.sha256)throw Error('dependency pin');
 for(let b of batches)for(let [key,p] of [['code_blob',mc],['baseline_blob',bc],['extract_blob',ec]])if(b[key]!==blob(read(p)))throw Error('code pin');
 const api=load(mc,'bytes,sha256,parse,resize,run'),model=api.parse(mb),decoder=require(dp),{descriptor}=load(bc,'descriptor'),{extract}=load(ec,'extract'),mf=json(path.join(root,'research/datasets/libphash-cc0/manifest.json')).files;
 data=data.map(old=>{let r=mf.find(x=>x.sha256===old.id);if(!r)throw Error('manifest');let p=path.resolve(root,r.path);if(!p.startsWith(root+path.sep))throw Error('path');let b=read(p);if(b.length!==r.bytes||blob(b)!==r.sha||sha(b)!==r.sha256)throw Error('media pin');let im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128}),x=extract(r,im,api,model,descriptor);eq(x,old,old.id);return x});
 recalc();report.mode='fresh actual inference + stored-score replay';report.fresh=data.length;
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite]');
console.log(JSON.stringify(report,null,2));
