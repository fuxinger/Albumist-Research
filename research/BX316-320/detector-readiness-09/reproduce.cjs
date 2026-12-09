#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const read=p=>fs.readFileSync(path.resolve(__dirname,p)),json=b=>JSON.parse(b),blob=b=>crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');
const eq=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m)};
const [s,c,v,h,pr,eng]=['smoke.json','check.json','verify.js','../capacity-03/mobile-half.js','protocol.json','ssd-reference.js'].map(read);
const smoke=json(s),check=json(c),protocol=json(pr);
const api=vm.runInNewContext(h.toString()+'\n({bytes,sha256})'),verify=vm.runInNewContext(v.toString()+'\nverifySSD');
const result=verify(smoke,api);
for(const k of Object.keys(result))eq(result[k],check[k],k);
eq([blob(s),blob(pr),blob(eng),blob(h)],[check.smokeBlob,smoke.protocolBlob,smoke.codeBlob,smoke.helperBlob],'pins');
eq(smoke.protocolBlob,check.protocolBlob,'protocol pin');
eq(api.sha256(api.bytes(smoke.anchorBytes)),check.anchorSHA256,'anchor');
eq([smoke.modelBlob,smoke.imageBlob,smoke.modelSHA256,smoke.imageSHA256],[protocol.source.blob,protocol.smoke.blob,protocol.source.sha256,protocol.smoke.sha256],'source pins');
eq([smoke.status,smoke.success,smoke.operators],['completed',true,110],'success');
let rejected=0;
for(const bad of [{...smoke,candidateCount:6},{...smoke,boxSHA256:'0'.repeat(64)},{...smoke,detections:[]},{...smoke,trace:smoke.trace.map((x,i)=>i===0?{...x,index:2}:x)}]){
 try{verify(bad,api)}catch(e){rejected++}
}
eq(rejected,4,'negative controls');
console.log(JSON.stringify({result,rejected}));
