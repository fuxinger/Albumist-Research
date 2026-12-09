#!/usr/bin/env node
'use strict';
// Offline independent replay; prior neural features locked, new features optionally regenerated.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
const blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const load=(p,n)=>vm.runInNewContext(read(p).toString()+'\n({'+n+'})');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),prevDir=path.join(base,'../mobilenet-pilot-02'),prior=json(path.join(prevDir,'results.json'));
const batches=saved.sources.map(s=>{const b=read(path.join(root,s.path));if(blob(b)!==s.blob)throw Error('feature pin '+s.path);let j=JSON.parse(b);if(j.errors.length||j.data.length!==s.count)throw Error('feature count');return j});
let data=batches.flatMap(x=>x.data);const {verify}=load(path.join(base,'verify.js'),'verify'),{evaluate}=load(path.join(base,'evaluate.js'),'evaluate'),bc=path.join(base,'../typed-affinity-01/features.js'),fns=load(bc,'descriptor,visual,dct');
const report={mode:'stored feature replay',checks:verify(saved,data)};
const recalc=()=>{let z=evaluate(data,fns,prior);for(let k of Object.keys(z))eq(z[k],saved[k],k)};
recalc();
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==5)throw Error('provide pinned decoder.js and model.tflite');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),mb=read(mp),smoke=json(path.join(prevDir,'smoke.json'));
 if(blob(read(dp))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(mb)!==smoke.model.blob||sha(mb)!==smoke.model.sha256)throw Error('dependency pin');
 const mc=path.join(prevDir,'mobile.js'),ec=path.join(prevDir,'extract.js'),cc=path.join(root,'research/datasets/experiments/crop-pilot-02/crop.js'),batch=batches.at(-1);
 for(let [k,p] of [['code_blob',mc],['extract_blob',ec],['baseline_blob',bc],['crop_blob',cc]])if(blob(read(p))!==batch[k])throw Error('code pin '+p);
 const api=load(mc,'bytes,sha256,parse,resize,run'),model=api.parse(mb),decoder=require(dp),crop=load(cc,'grid,sym,feature'),{extractOne}=load(ec,'extractOne'),mf=json(path.join(root,'research/datasets/abo/manifest.json')).files;
 const fresh=data.slice(41).map(old=>{const r=mf.find(x=>x.sha256===old.id);if(!r)throw Error('manifest');let p=path.resolve(root,r.path);if(!p.startsWith(root+path.sep))throw Error('path');const b=read(p);if(b.length!==r.bytes||sha(b)!==r.sha256||blob(b)!==r.sha)throw Error('image pin');const im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128}),x=extractOne(r,im,model,api,fns,crop);eq(x,old,old.id);return x});
 data=data.slice(0,41).concat(fresh);recalc();report.mode='fresh 10 new images + stored 41 prior images';report.fresh=fresh.length;
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite]');
console.log(JSON.stringify(report,null,2));
