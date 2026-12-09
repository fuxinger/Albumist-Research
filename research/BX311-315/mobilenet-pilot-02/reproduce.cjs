#!/usr/bin/env node
'use strict';
// Offline replay, or fresh inference with pinned decoder and external model file.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');
const load=(p,names)=>vm.runInNewContext(read(p).toString()+'\n({'+names+'})');
const eq=(a,b,where)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+where)};
const saved=json(path.join(base,'results.json')),smoke=json(path.join(base,'smoke.json'));
const batches=saved.sources.map(s=>{let b=read(path.join(base,s.file));if(blob(b)!==s.blob)throw Error('feature blob '+s.file);let x=JSON.parse(b);if(x.errors.length||x.data.length!==s.count)throw Error('feature inventory');return x});
const data=batches.flatMap(x=>x.data),{verify}=load(path.join(base,'verify.js'),'verify');
const report={mode:'stored-feature replay',checks:verify(saved,data,smoke)};
const old=path.join(base,'../typed-affinity-01'),prior=[0,1,2,3].flatMap(i=>json(path.join(old,'features-'+i+'.json')).data);
let priorFields=0;for(let i=0;i<31;i++)for(let k of ['id','product','group','width','height','identity','orbit','visual']){eq(data[i][k],prior[i][k],'prior feature '+i+' '+k);priorFields++}
eq(priorFields,saved.prior_feature_fields_exact,'prior feature count');
const prev=json(path.join(old,'results.json')),pairs=saved.rows.filter(x=>x.j<31);
for(const r of pairs){const p=prev.rows.find(x=>x.i===r.i&&x.j===r.j);if(!p||p.full.dct!==r.scores.dct||p.full.visual!==r.scores.visual)throw Error('prior score regression')}
eq(pairs.length,saved.prior_pair_records_exact,'prior pairs');report.priorFields=priorFields;report.priorPairs=pairs.length;
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==5)throw Error('usage: node reproduce.cjs --fresh /path/to/decoder.js /path/to/model.tflite');
 const decoderPath=path.resolve(process.argv[3]),modelPath=path.resolve(process.argv[4]),modelBytes=read(modelPath);
 if(blob(read(decoderPath))!=='1982481806e5fe29bd38cb008297f35731ade20b'||blob(modelBytes)!==smoke.model.blob||sha(modelBytes)!==smoke.model.sha256)throw Error('dependency pin');
 const modelCode=path.join(base,'mobile.js'),extractCode=path.join(base,'extract.js'),baselineCode=path.join(old,'features.js'),cropCode=path.join(root,'research/datasets/experiments/crop-pilot-02/crop.js');
 for(const b of batches)for(const [key,p] of [['code_blob',modelCode],['extract_blob',extractCode],['baseline_blob',baselineCode],['crop_blob',cropCode]])if(b[key]!==blob(read(p)))throw Error('code pin '+p);
 const api=load(modelCode,'bytes,sha256,parse,resize,run'),baseline=load(baselineCode,'descriptor,visual,dct'),crop=load(cropCode,'grid,sym,feature'),{extractOne}=load(extractCode,'extractOne'),{evaluate}=load(path.join(base,'evaluate.js'),'evaluate'),model=api.parse(modelBytes),decoder=require(decoderPath);
 const mf=json(path.join(root,'research/datasets/abo/manifest.json')).files;
 const fresh=data.map(old=>{
  const rec=mf.find(x=>x.sha256===old.id);if(!rec)throw Error('manifest missing '+old.id);
  const p=path.resolve(root,rec.path);if(!p.startsWith(root+path.sep))throw Error('manifest path');const b=read(p);
  if(b.length!==rec.bytes||blob(b)!==rec.sha||sha(b)!==rec.sha256)throw Error('media pin '+old.id);
  const im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128}),x=extractOne(rec,im,model,api,baseline,crop);
  eq(x,old,'fresh '+old.id);return x;
 });
 const calc=evaluate(fresh,baseline);for(const k of ['inventory','arms','thresholds','fit','summary','ranking','rows'])eq(calc[k],saved[k],k);
 report.mode='fresh actual neural inference and independent score replay';report.fresh={decoded:fresh.length,exactRecords:fresh.length,pairs:calc.rows.length};
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh decoder.js model.tflite]');
console.log(JSON.stringify(report,null,2));
