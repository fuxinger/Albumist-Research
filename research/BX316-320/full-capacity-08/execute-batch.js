// Connector execution helper: use the supplied pinned fetch adapter g.
// No external writes; caller persists returned batch even when errors occur.
async function executeBatch(g,repo,ref,pin,items){
 const dir='research/BX316-320/full-capacity-08/',prev='research/BX316-320/coco-multilabel-07/';
 const [pr,mc,dec,w,sel,lc]=await Promise.all([g(repo,ref,dir+'protocol.json'),g(repo,ref,dir+'mobile-full-fast.js'),g('jpeg-js/jpeg-js','v0.4.4','lib/decoder.js'),g('google-coral/test_data','104342d2d3480b3e66203073dac24f4e2dbb4c41','mobilenet_v1_1.0_224_quant.tflite','base64'),g(repo,pin,prev+'protocol.json'),g(repo,pin,'research/BX316-320/auto-crop-06/localize.js')]);
 const p=JSON.parse(pr.content),s=JSON.parse(sel.content),load=(s,e)=>Function('tools','globalThis','window','XMLHttpRequest','require','module',s+'\nreturn '+e)(),api=load(mc.content,'({bytes,sha256,parse,resize,run})'),decode=load(dec.content,'decode'),loc=load(lc.content,'({crop})'),mb=api.bytes(w.content);
 if(w.sha!==p.model.blob||api.sha256(mb)!==p.model.sha256||dec.sha!=='1982481806e5fe29bd38cb008297f35731ade20b')throw Error('pin');
 const model=api.parse(mb),data=[],errors=[],priors={};
 for(let [batch,index,arm] of items){try{
  if(!priors[batch])priors[batch]=await g(repo,pin,prev+'batch-'+batch+'.json');
  const x=JSON.parse(priors[batch].content).data[index],a=s.selected.find(a=>a.id===x.id);
  if(!p.arms.includes(arm)||!x.rects[arm])throw Error('arm not registered');
  let r=await g(s.source.repo,s.source.ref,'tiny_coco/val2017/'+a.file_name,'base64'),b=api.bytes(r.content);
  if(r.sha!==x.source_blob||api.sha256(b)!==x.sha256||b.length!==x.bytes)throw Error('image pin');
  let im=decode(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});
  if(im.width!==x.width||im.height!==x.height)throw Error('shape');
  let input=api.resize(arm==='full'?im:loc.crop(im,x.rects[arm])),z=api.run(model,input);
  data.push({id:x.id,sha256:x.sha256,source_blob:r.sha,width:im.width,height:im.height,rect:x.rects[arm],arm,input_sha256:api.sha256(input),logits:z.logits});
 }catch(e){errors.push({batch,index,arm,error:String(e)})}}
 return {protocol_blob:pr.sha,code_blob:mc.sha,decoder_blob:dec.sha,model_blob:w.sha,selection_blob:sel.sha,localizer_blob:lc.sha,prior_blobs:Object.fromEntries(Object.entries(priors).map(([k,v])=>[k,v.sha])),items,data,errors};
}
