async function runBatch(read,start,end){
 const code=await read("research/BX311-315/mobilenet-pilot-02/mobile.js");if(code.sha!=="fb497f2ba0311fe754d31ae5dbece2bcda6b314a")throw Error("model code");
 const api=new Function(code.content+"\nreturn {bytes,sha256,parse,resize,run};")();
 const m=await read("mobilenet_v1_0.25_128_quant.tflite","base64","google-coral/test_data","104342d2d3480b3e66203073dac24f4e2dbb4c41"),b=api.bytes(m.content);
 if(m.sha!=="22b67d6a63753ad9907a4c8505632479ac439b94"||api.sha256(b)!=="cb273c23ee76374b05b9583177e28aa19744858a7679c56a250e83d0333da785")throw Error("model pin");
 const model=api.parse(b),d=await read("lib/decoder.js","utf-8","jpeg-js/jpeg-js","v0.4.4");if(d.sha!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder");
 const mod={exports:null};new Function("module","tools","ALL_TOOLS","globalThis","window","XMLHttpRequest","fetch","process","require","console",d.content)(mod,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined);
 const bc=await read("research/BX311-315/typed-affinity-01/features.js"),ec=await read("research/BX316-320/class-evidence-02/extract.js");
 if(ec.sha!=="9eab15f337ede9f072af171f14082ecda88d2d02")throw Error("extract pin");
 const descriptor=new Function(bc.content+"\nreturn descriptor;")(),extract=new Function(ec.content+"\nreturn extract;")();
 const prior=JSON.parse((await read("research/BX316-320/overlap-seeded-01/results.json")).content);let old=[];
 for(const s of prior.sources){const f=await read("research/BX316-320/overlap-seeded-01/"+s.file);if(f.sha!==s.blob)throw Error("prior feature pin");old.push(...JSON.parse(f.content).data)}
 const mf=JSON.parse((await read("research/datasets/libphash-cc0/manifest.json")).content).files;
 const ordered=old.map(x=>mf.find(r=>r.sha256===x.id)).concat(mf.filter(x=>x.split==="class_evidence_new"));
 if(ordered.length!==35||new Set(ordered.map(x=>x.sha256)).size!==35)throw Error("inventory");
 let data=[],errors=[],exact=0;
 for(let i=start;i<end;i++){const r=ordered[i];try{const f=await read(r.path,"base64"),a=api.bytes(f.content);if(f.sha!==r.sha||a.length!==r.bytes||api.sha256(a)!==r.sha256)throw Error("media pin");const im=mod.exports(a,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});const x=extract(r,im,api,model,descriptor);
 if(i<27){const {logits,...previous}=x;if(JSON.stringify(previous)!==JSON.stringify(old[i]))throw Error("prior feature mismatch");exact++}
 data.push(x)}catch(e){errors.push({id:r.sha256,error:String(e)})}}
 return {range:[start,end],model_blob:m.sha,code_blob:code.sha,decoder_blob:d.sha,baseline_blob:bc.sha,extract_blob:ec.sha,prior_records_exact:exact,data,errors};
}
