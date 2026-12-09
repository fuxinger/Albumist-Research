#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p)),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');
const saved=json(path.join(base,'results.json')),prior={},data=[];
for(const [k,p] of Object.entries(saved.priors)){let b=read(path.join(root,p.path));if(blob(b)!==p.blob)throw Error('prior pin');prior[k]=JSON.parse(b)}
for(const s of saved.sources){let b=read(path.join(base,s.file));if(blob(b)!==s.blob)throw Error('batch pin');let j=JSON.parse(b);if(j.errors.length||j.data.length!==s.count)throw Error('batch inventory');data.push(...j.data)}
const load=(p,n)=>vm.runInNewContext(read(path.join(base,p)).toString()+'\n({'+n+'})');
const {verify}=load('verify.js','verify'),{evaluate}=load('evaluate.js','evaluate');let computed=evaluate(data,prior);
for(let k of Object.keys(computed))if(JSON.stringify(computed[k])!==JSON.stringify(saved[k]))throw Error('regression '+k);
console.log(JSON.stringify(verify(saved,data,prior),null,2));
