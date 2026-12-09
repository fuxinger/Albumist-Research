#!/usr/bin/env node
// Local checkout: replay recorded scores (not decoding); --fresh regenerates all image features.
// No network, no installation, no product writes.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const root=path.resolve(__dirname,'../../../..'),base=__dirname;
const read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
function gitBlob(b){return crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex')}
const prior=json(path.join(base,'results.json')),series=json(path.join(base,'series-results.json'));
const verifySource=read(path.join(base,'verify.js')).toString(),verifySeriesSource=read(path.join(base,'verify-series.js')).toString();
const {verify,verifySeries}=vm.runInNewContext(verifySource+'\n'+verifySeriesSource+'\n({verify,verifySeries})');
let batches=[];
for(const f of prior.feature_sources){const b=read(path.join(base,f.file));if(gitBlob(b)!==f.sha)throw Error('feature blob mismatch '+f.file);batches.push(JSON.parse(b).data)}
const seriesBatch=json(path.join(base,'features-series.json')).data;
const initial=batches.flat(),all=initial.concat(seriesBatch),rows=prior.row_files.flatMap(f=>json(path.join(base,f)));
const output={mode:'stored-score replay',initial:verify(prior,initial,rows),series:verifySeries(prior,series,all)};
if(process.argv[2]==='--fresh'){
 if(!process.argv[3])throw Error('Pass exact jpeg-js decoder path');
 const dp=path.resolve(process.argv[3]),db=read(dp);if(gitBlob(db)!=='1982481806e5fe29bd38cb008297f35731ade20b')throw Error('decoder pin mismatch');
 const decoder=require(dp);
 const {extract,distances}=vm.runInNewContext(read(path.join(base,'crop.js')).toString()+'\n({extract,distances})');
 const {unpack,evaluate}=vm.runInNewContext(read(path.join(base,'evaluate.js')).toString()+'\n({unpack,evaluate})');
 const {seriesEvaluate}=vm.runInNewContext(read(path.join(base,'evaluate-series.js')).toString()+'\n({seriesEvaluate})');
 const records=['libphash-cc0','abo'].flatMap(k=>json(path.join(root,'research/datasets',k,'manifest.json')).files);
 const equality=(a,b,name)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('fresh mismatch '+name)};
 const compact=x=>{const b=Buffer.alloc(x.q.length*2);x.q.forEach((n,i)=>b.writeInt16BE(n,i*2));return {...x,q:b.toString('base64')}};
 const fresh=all.map(old=>{let r=records.find(x=>x.sha256===old.id);if(!r)throw Error('missing source');const b=read(path.join(root,r.path));if(b.length!==r.bytes||gitBlob(b)!==r.sha||crypto.createHash('sha256').update(b).digest('hex')!==r.sha256)throw Error('source byte mismatch');
  const im=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});if(im.data.length!==3*im.width*im.height)throw Error('decode shape');const z=extract(im,old.id,old.meta);const packed={...z,refs:z.refs.map(compact),qs:z.qs.map(compact)};equality(packed,old,old.id);return z;});
 const prev=json(path.join(base,'../copy-pilot-01/results.json')),calc=evaluate(fresh.slice(0,31),distances,prev),cs=seriesEvaluate(fresh,prior,distances);
 // Score ties can differ across runtime versions; require exact equality and report failures.
 equality(calc.rows,rows,'initial score rows');for(const k of ['arms','metadata','fit','selected','summary','prior_hash_checks'])equality(calc[k],prior[k],k);
 equality(cs.rows,series.rows,'series rows');equality(cs.summary,series.summary,'series summary');
 output.mode='fresh pixel rerun and stored-score replay';output.fresh={decoded:fresh.length,exactFeatures:fresh.length,queryRows:calc.rows.length+cs.rows.length};
}else if(process.argv.length>2)throw Error('usage: node reproduce.cjs [--fresh /path/to/jpeg-js/decoder.js]');
console.log(JSON.stringify(output,null,2));
