// In-memory fresh regression adapter for a byte-fetching research environment.
// Caller supplies an authenticated read-only fetchFile(repo,path,ref,encoding) callback.
// Only the explicitly pinned decoder and existing research scripts are executed.
async function freshBatch(fetchFile,repo,ref,batch){
 const ex="research/datasets/experiments",crop=ex+"/crop-pilot-02";
 const old=await fetchFile(repo,crop+"/features-"+batch+".json",ref,"utf-8");
 const saved=JSON.parse(old.content);
 const code=await fetchFile(repo,crop+"/crop.js",ref,"utf-8");
 const priorCode=await fetchFile(repo,ex+"/copy-pilot-01/pilot.js",ref,"utf-8");
 const dec=await fetchFile("jpeg-js/jpeg-js","lib/decoder.js","v0.4.4","utf-8");
 if(code.sha!==saved.script_blob||dec.sha!=="1982481806e5fe29bd38cb008297f35731ade20b"||saved.decoder_blob!==dec.sha||priorCode.sha!=="7929f8453d76024abe7db609014a782d77d86e28")throw Error("code pin");
 const module={exports:null};
 new Function("module","tools","ALL_TOOLS","globalThis","window","XMLHttpRequest","fetch","process","require","console",dec.content)(module,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined,undefined);
 const {extract}=new Function(code.content+"\nreturn {extract};")();
 const {processImage,pixels,features}=new Function(priorCode.content+"\nreturn {processImage,pixels,features};")();
 const isAbo=batch.startsWith("abo");
 const manifest=JSON.parse((await fetchFile(repo,"research/datasets/"+(isAbo?"abo":"libphash-cc0")+"/manifest.json",ref,"utf-8")).content);
 const previous=JSON.parse((await fetchFile(repo,ex+"/"+(isAbo?"listing-pilot-01":"copy-pilot-01")+"/results.json",ref,"utf-8")).content);
 const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function bytes(s){s=s.replace(/\s/g,"");let a=new Uint8Array(s.length*3/4-(s.endsWith("==")?2:s.endsWith("=")?1:0)),j=0;for(let i=0;i<s.length;i+=4){let x=abc.indexOf(s[i])<<18|abc.indexOf(s[i+1])<<12|Math.max(0,abc.indexOf(s[i+2]))<<6|Math.max(0,abc.indexOf(s[i+3]));a[j++]=x>>16;if(j<a.length)a[j++]=x>>8;if(j<a.length)a[j++]=x}return a}
 function encode(a){let out="";for(let i=0;i<a.length;i+=3){let v=a[i]<<16|(a[i+1]||0)<<8|(a[i+2]||0);out+=abc[v>>18]+abc[(v>>12)&63]+(i+1<a.length?abc[(v>>6)&63]:"=")+(i+2<a.length?abc[v&63]:"=")}return out}
 function compact(x){let a=new Uint8Array(x.q.length*2),v=new DataView(a.buffer);x.q.forEach((n,i)=>v.setInt16(i*2,n));return {...x,q:encode(a)}}
 let n=0,earlier=0,errors=[];
 for(const record of saved.data){
  try {
   const x=manifest.files.find(x=>x.sha256===record.id);if(!x)throw Error("missing media");
   const r=await fetchFile(repo,x.path,ref,"base64"),a=bytes(r.content);
   if(r.sha!==x.sha||a.length!==x.bytes)throw Error("blob or length mismatch");
   const im=module.exports(a,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});
   if(im.data.length!==3*im.width*im.height)throw Error("dimensions");
   let z=extract(im,record.id,record.meta);z={...z,refs:z.refs.map(compact),qs:z.qs.map(compact)};
   if(JSON.stringify(z)!==JSON.stringify(record))throw Error("crop descriptor regression");
   n++;
   if(isAbo){let p=previous.features.find(v=>v.sha256===record.id);if(p){if(p.width!==im.width||p.height!==im.height||JSON.stringify(p.features)!==JSON.stringify(features(pixels(im,"identity"),true)))throw Error("listing descriptor regression");earlier++}}
   else {let p=previous.features.find(v=>v.id===record.id);if(p){if(JSON.stringify(p)!==JSON.stringify(processImage(im,record.id)))throw Error("copy descriptor regression");earlier++}}
  }catch(e){errors.push({id:record.id,error:String(e)})}
 }
 return {batch,expected:saved.data.length,decodedAndExactCropFeatures:n,exactEarlierFeatures:earlier,errors,sourceCommit:ref};
}
