// Extract locked neural and coarse visual records from actual JPEG bytes.
function extractOne(rec,im,model,api,baseline,crop){
 const {resize,run,sha256}=api,{descriptor}=baseline,{grid,sym,feature}=crop;
 const g=grid(im,1,1,0,0),orbit=[];for(const flip of [false,true])for(let r=0;r<4;r++)orbit.push(feature(sym(g,r,flip)).p);
 const input=resize(im),z=run(model,input,false,false),rank=z.logits.map((q,i)=>({i,q})).sort((a,b)=>b.q-a.q||a.i-b.i).slice(0,5);
 return {id:rec.sha256,product:rec.product,group:rec.group,width:im.width,height:im.height,identity:orbit[0],orbit,visual:descriptor(im),input_sha256:sha256(input),embedding:z.embedding,embedding_scale:z.embeddingScale,embedding_zero:z.embeddingZero,top5:rank,logits:z.logits};
}
