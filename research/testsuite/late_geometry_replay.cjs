#!/usr/bin/env node
"use strict";
// Pinned retrospective evidence replay; never claim model inference.
function geometryReplay(mode, read) {
  const prefix="research/BX316-320/",j=p=>JSON.parse(read(prefix+p));
  const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
  const check=(value,expected)=>{for(const k of Object.keys(value))if(!same(value[k],expected[k]))throw Error("frozen result mismatch: "+k);};
  function reject(f){let rejected=false;try{f()}catch(e){rejected=true}if(!rejected)throw Error("corrupt evidence accepted");}
  if(mode==="multiview"){
    const p="multiview-21/",audit=new Function(read(prefix+p+"audit.js")+";return audit")();
    const z=j(p+"results.json"),b=[0,1,2].map(i=>j(p+"features-"+i+".json")),e=j(p+"audit-results.json");
    const a=audit(z,b);check(a,e);
    if(a.counts.pairCount!==36||a.counts.matchRows!==8637)throw Error("inventory mismatch");
    const wrong=JSON.parse(JSON.stringify(z));wrong.pairs[0].truth="invalid";
    reject(()=>audit(wrong,b));
    const missing={...z,pairs:z.pairs.slice(1)};reject(()=>check(audit(missing,b),e));
    return {mode,counts:a.counts,totals:a.totals,negativeControls:2,scope:"saved evidence replay, no inference"};
  }else if(mode==="orb-xfeat"){
    const p="orb-reference-20/",audit=new Function(read(prefix+p+"audit-fuse.js")+";return auditAndFuse")();
    const o=j(p+"results.json"),x=j("xfeat-local-19/geometry-results.json"),e=j(p+"fusion-results.json"),a=audit(o,x);check(a,e);
    if(a.checks!==1959||a.distanceChecks!==1189)throw Error("inventory mismatch");
    const wrong=JSON.parse(JSON.stringify(o));let altered=false;for(const pair of wrong.pairs){for(const arm of Object.values(pair.arms)){if(arm.rows.length){arm.rows[0].d+=1;altered=true;break}}if(altered)break}if(!altered)throw Error("negative fixture unavailable");
    reject(()=>audit(wrong,x));
    reject(()=>check(audit({...o,pairs:o.pairs.slice(1)},x),e));
    return {mode,checks:a.checks,distanceChecks:a.distanceChecks,pairs:a.pairs.length,negativeControls:2,scope:"saved evidence replay, no inference"};
  }
  throw Error("unknown mode");
}
const pins={
  "research/BX316-320/multiview-21/audit.js": "2d04ec5521511c53d8c7937b76f9094b0c27f681",
  "research/BX316-320/multiview-21/results.json": "fc5a76da343f47b962c7e4e5ead32261e866166e",
  "research/BX316-320/multiview-21/features-0.json": "f141f7faf042e25eba2ab4bfd63c08806b8c1445",
  "research/BX316-320/multiview-21/features-1.json": "b90f24e35cc654239635cd13209a46b913e97af3",
  "research/BX316-320/multiview-21/features-2.json": "564365cd35798067b006b094452a99ddf36bda24",
  "research/BX316-320/multiview-21/audit-results.json": "fea33c944188bbda31ab749c91e9559ec6fcf369",
  "research/BX316-320/orb-reference-20/audit-fuse.js": "c1fc155f03dbd55df718ad79e653665275af95a0",
  "research/BX316-320/orb-reference-20/results.json": "1b1716f52ccc97db24bcafc8218448105f2ee264",
  "research/BX316-320/xfeat-local-19/geometry-results.json": "83fca2ea12485f6b496f9cb4daa6f296929e0a15",
  "research/BX316-320/orb-reference-20/fusion-results.json": "b839a6a4ff69554ac4079bed52b12c1efe39da50"
};
if(require.main===module){const fs=require("node:fs"),crypto=require("node:crypto"),path=require("node:path"),root=path.resolve(__dirname,"../..");const read=p=>{if(!Object.hasOwn(pins,p))throw Error("unpinned evidence");const b=fs.readFileSync(path.join(root,p));const h=crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");if(h!==pins[p])throw Error("Git blob mismatch: "+p);return b.toString("utf8");};console.log(JSON.stringify(geometryReplay(process.argv[2],read),null,2));}
module.exports=geometryReplay;
