function verifySSD(s,api){
 const fail=(b,m)=>{if(!b)throw Error(m)},q=api.bytes(s.boxBytes),r=api.bytes(s.scoreBytes),a=api.bytes(s.anchorBytes),d=new DataView(a.buffer,a.byteOffset,a.byteLength),get=i=>d.getFloat32(i*4,true);
 fail(q.length===7668&&r.length===174447&&a.length===30672,"length");fail(api.sha256(q)===s.boxSHA256&&api.sha256(r)===s.scoreSHA256,"raw hash");
 const [bs,bz]=s.boxQuant,[ss,sz]=s.scoreQuant;fail(bs>0&&ss>0&&Number.isInteger(bz)&&Number.isInteger(sz),"quant");let candidates=[],classCounts={},rawScores=0;
 for(let i=0;i<1917;i++){let scores=Array.from(r.slice(i*91+1,i*91+91),(v,j)=>({category:j+1,score:Math.fround((v-sz)*ss)})).sort((a,b)=>b.score-a.score||a.category-b.category),v=scores[0];rawScores+=scores.length;
  if(v.score<.5)continue;let a0=i*4,dy=Math.fround((q[a0]-bz)*bs),dx=Math.fround((q[a0+1]-bz)*bs),dh=Math.fround((q[a0+2]-bz)*bs),dw=Math.fround((q[a0+3]-bz)*bs),h=get(a0+2),w=get(a0+3),cy=get(a0)+h*(dy/10),cx=get(a0+1)+w*(dx/10),hh=h*Math.exp(dh/5)/2,ww=w*Math.exp(dw/5)/2;
  candidates.push({anchor:i,category:v.category,score:v.score,box:[cy-hh,cx-ww,cy+hh,cx+ww]});classCounts[v.category]=(classCounts[v.category]||0)+1;
 }
 const iou=(a,b)=>{let [y1,x1,y2,x2]=a,[Y1,X1,Y2,X2]=b,h=Math.min(y2,Y2)-Math.max(y1,Y1),w=Math.min(x2,X2)-Math.max(x1,X1),i=h>0&&w>0?h*w:0;return i/((y2-y1)*(x2-x1)+(Y2-Y1)*(X2-X1)-i);};
 let queue=candidates.slice().sort((a,b)=>b.score-a.score||a.anchor-b.anchor),out=[];while(queue.length&&out.length<20){let top=queue.shift();out.push(top);queue=queue.filter(v=>iou(top.box,v.box)<=.6);}
 fail(candidates.length===s.candidateCount&&out.length===s.detections.length,"candidate count "+candidates.length+"/"+s.candidateCount+" "+out.length+"/"+s.detections.length);
 for(let i=0;i<out.length;i++){let a=out[i],b=s.detections[i];fail(a.anchor===b.anchor&&a.category===b.category&&a.score===b.score&&a.box.every((x,j)=>Math.abs(x-b.box[j])<=1e-12),"detection");}
 fail(s.trace.every((t,i)=>t.index===i&&t.length>0&&/^[a-f0-9]{64}$/.test(t.sha256)),"trace inventory");
 return {rawBoxes:q.length,rawClassValues:r.length,foregroundRankValues:rawScores,anchorValues:a.length/4,traceRecords:s.trace.length,postprocessingReplay:"pass",candidates:candidates.length,detections:out.length,classes:classCounts,scope:"Independent stored output reconstruction; no independent neural inference or official TFLite parity."};
}
