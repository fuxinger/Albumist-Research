#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
const blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const load=(p,n)=>vm.runInNewContext(read(p).toString()+'\n({'+n+'})');
const eq=(a,b,k)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+k)};
const saved=json(path.join(base,'results.json')),prev=path.join(base,'../class-evidence-02'),old=path.join(base,'../overlap-seeded-01');
const prevPath=path.join(prev,'results.json'),ev=path.join(prev,'evaluate.js'),vf=path.join(prev,'verify.js');
if(blob(read(prevPath))!==saved.prior_results_blob||blob(read(ev))!==saved.evaluate_blob||blob(read(vf))!==saved.original_verify_blob)throw Error('prior pin');
const prior=json(prevPath),original=json(path.join(old,'results.json')),names=json(path.join(prev,'class-labels.json')).labels;
const batch=(dir,s)=>{let b=read(path.join(dir,s.file));if(blob(b)!==s.blob)throw Error('feature pin');let j=JSON.parse(b);if(j.data.length!==s.count)throw Error('count');return j};
const batches=saved.sources.map(s=>batch(base,s)),oldData=prior.sources.flatMap(s=>batch(prev,s).data);let data=batches.flatMap(x=>x.data);
if(data.length!==35||oldData.length!==35||data.some((x,i)=>x.id!==oldData[i].id||x.file!==oldData[i].file))throw Error('paired inventory');
const {evaluate}=load(ev,'evaluate'),{verify}=load(path.join(base,'verify.js'),'verify');
const check=(r,expected)=>{for(let k of Object.keys(r))eq(r[k],expected[k],k)};
check(evaluate(oldData,original,names),prior);
const report={mode:'stored feature replay',pairedImages:35,priorExact:true,checks:verify(saved,data,original,names)};
check(evaluate(data,original,names),saved);
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==5)throw Error('provide decoder.js and larger model.tflite');
 const dp=path.resolve(process.argv[3]),mp=path.resolve(process.argv[4]),mb=read(mp),mc=path.join(base,'mobile-half.js'),smoke=json(path.join(base,'smoke.json'));
 if(blob(read(dp))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(mb)!==smoke.model_blob||sha(mb)!==smoke.model_sha256)throw Error('dependency pin');
 for(let b of batches)if(b.code_blob!==blob(read(mc))||b.model_blob!==blob(mb)||b.decoder_blob!==blob(read(dp)))throw Error('code pin');
 const api=load(mc,'bytes,sha256,parse,resize,run'),model=api.parse(mb),decoder=require(dp),mf=json(path.join(root,'research/datasets/libphash-cc0/manifest.json')).files;
 data=data.map(old=>{let r=mf.find(x=>x.sha256===old.id);if(!r)throw Error('manifest');let p=path.resolve(root,r.path);if(!p.startsWith(root+path.sep))throw Error('path');let b=read(p);if(b.length!==r.bytes||sha(b)!==r.sha256||blob(b)!==r.sha)throw Error('media pin');let im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});if(im.width!==r.width||im.height!==r.height)throw Error('shape');const input=api.resize(im),z=api.run(model,input),x={id:r.sha256,file:r.file,embedding:z.embedding,embedding_scale:z.embeddingScale,embedding_zero:z.embeddingZero,logits:z.logits,input_sha256:api.sha256(input)};eq(x,old,old.id);return x});
 check(evaluate(data,original,names),saved);report.mode='fresh 35 larger-model inferences';report.fresh=data.length;
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite]');
console.log(JSON.stringify(report,null,2));
