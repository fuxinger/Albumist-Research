#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const base=__dirname,root=path.resolve(base,'../../..'),read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p)),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');
const saved=json(path.join(base,'results.json')),data=[],prior={},s=read(path.join(base,'selection.json'));
if(blob(s)!==saved.selection_blob)throw Error('selection pin');const selection=JSON.parse(s);
for(let [k,p] of Object.entries(saved.priors)){const b=read(path.join(root,p.path));if(blob(b)!==p.blob)throw Error('prior pin');prior[k]=JSON.parse(b)}
for(let p of saved.sources){const b=read(path.join(base,p.file));if(blob(b)!==p.blob)throw Error('batch pin');let j=JSON.parse(b);if(j.errors.length||j.data.length!==p.count)throw Error('batch');data.push(...j.data)}
const load=(p,n)=>vm.runInNewContext(read(path.join(base,p)).toString()+'\n({'+n+'})'),{evaluate}=load('evaluate.js','evaluate'),{verify}=load('verify.js','verify'),calc=evaluate(data,selection,prior);
for(let k of Object.keys(calc))if(JSON.stringify(calc[k])!==JSON.stringify(saved[k]))throw Error('regression '+k);
console.log(JSON.stringify(verify(saved,data,selection,prior),null,2));
