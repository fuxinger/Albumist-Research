#!/usr/bin/env node
// Local checkout reproduction. Stored-feature replay is distinct from actual fresh JPEG inference.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..');
const bytes=p=>fs.readFileSync(p),json=p=>JSON.parse(bytes(p)),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');
const load=(p,names)=>vm.runInNewContext(bytes(p).toString()+'\n({'+names+'})');
const equal=(a,b,where)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('regression '+where)};
const saved=json(path.join(base,'results.json')),routing=json(path.join(base,'routing-results.json'));
const batches=saved.sources.map(s=>{let b=bytes(path.join(base,s.file));if(blob(b)!==s.blob)throw Error('feature blob '+s.file);let j=JSON.parse(b);if(j.errors.length||j.data.length!==s.count)throw Error('feature inventory');return j});
const data=batches.flatMap(j=>j.data);
const {verify}=load(path.join(base,'verify.js'),'verify'),{checkRouting}=load(path.join(base,'verify-routing.js'),'checkRouting');
const report={mode:'stored-feature replay',primary:verify(saved,data),routing:checkRouting(saved,routing,data)};
const oldDir=path.join(root,'research/datasets/experiments/crop-pilot-02');
const old=[0,1].flatMap(i=>json(path.join(oldDir,'features-abo-'+i+'.json')).data);
let hashes=0;for(const x of data.slice(0,16)){const p=old.find(y=>y.id===x.id);if(!p)throw Error('prior image missing');for(let i=0;i<8;i++){equal(p.refs[i].p,x.orbit[i],'prior D4 '+x.id);hashes++}}
equal(hashes,saved.prior_hashes_exact,'prior hash count');report.priorHashes=hashes;
if(process.argv[2]==='--fresh'){
 if(process.argv.length!==4)throw Error('provide exact jpeg-js decoder path');
 const decPath=path.resolve(process.argv[3]);if(blob(bytes(decPath))!=='1982481806e5fe29bd38cb008297f35731ade20b')throw Error('decoder blob');
 const decoder=require(decPath),featurePath=path.join(base,'features.js'),cropPath=path.join(oldDir,'crop.js');
 for(const b of batches)if(b.descriptor_blob!==blob(bytes(featurePath))||b.dct_blob!==blob(bytes(cropPath)))throw Error('descriptor code pin');
 const fns=load(featurePath,'descriptor,visual,title,dct'),{grid,sym,feature}=load(cropPath,'grid,sym,feature');
 const {evaluate}=load(path.join(base,'evaluate.js'),'evaluate'),{route}=load(path.join(base,'routing.js'),'route');
 const mf=json(path.join(root,'research/datasets/abo/manifest.json')).files;
 const fresh=data.map(old=>{
  const rec=mf.find(x=>x.sha256===old.id);if(!rec)throw Error('manifest missing '+old.id);
  const p=path.resolve(root,rec.path);if(!p.startsWith(root+path.sep))throw Error('manifest path');const b=bytes(p);
  if(b.length!==rec.bytes||blob(b)!==rec.sha||sha(b)!==rec.sha256)throw Error('media hash '+old.id);
  const im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});
  if(im.data.length!==3*im.width*im.height)throw Error('decode shape');const g=grid(im,1,1,0,0),orbit=[];
  for(const flip of [false,true])for(let r=0;r<4;r++)orbit.push(feature(sym(g,r,flip)).p);
  const x={id:rec.sha256,product:rec.product,group:rec.group,title:rec.title,width:im.width,height:im.height,identity:orbit[0],orbit,visual:fns.descriptor(im)};
  equal(x,old,'pixel feature '+old.id);return x;
 });
 const calc=evaluate(fresh,fns);for(const k of ['inventory','arms','thresholds','fit','summary','ranking','rows'])equal(calc[k],saved[k],k);
 const rt=route(saved,fresh,fns.title);for(const k of ['scope','swapped','rows','summary'])equal(rt[k],routing[k],'routing '+k);
 report.mode='fresh JPEG regression and independent stored-feature replay';report.fresh={decoded:fresh.length,exactFeatureRecords:fresh.length,pairs:calc.rows.length,routingRows:rt.rows.length};
}else if(process.argv.length!==2)throw Error('usage: node reproduce.cjs [--fresh /path/to/jpeg-js/decoder.js]');
console.log(JSON.stringify(report,null,2));
