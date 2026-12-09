// Exact prior preprocessing and inference; preserve classifier outputs.
function extract(rec,im,api,model,descriptor){
 if(im.width!==rec.width||im.height!==rec.height||im.data.length!==3*im.width*im.height)throw Error("image shape");
 const input=api.resize(im),z=api.run(model,input,false,false);
 const old={id:rec.sha256,file:rec.file,subject:rec.subject,family:rec.family??null,width:im.width,height:im.height,visual:descriptor(im),input_sha256:api.sha256(input),embedding:z.embedding,embedding_scale:z.embeddingScale,embedding_zero:z.embeddingZero};
 if(z.logits.length!==1001||z.logits.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error("head");
 return {...old,logits:z.logits};
}
