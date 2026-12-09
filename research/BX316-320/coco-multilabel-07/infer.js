// Preregistered inference arms, independent of image labels except oracle.
function runOne(x,im,api,model,loc){
 if(im.width!==x.width||im.height!==x.height)throw Error('dimension mismatch');
 const l=loc.propose(im),rects={full:[0,0,im.width,im.height],center:l.center,auto:l.auto};
 const boxes=x.annotations.filter(a=>a.category_id>=16&&a.category_id<=25).map(a=>{let [x,y,w,h]=a.bbox;return {id:a.id,category_id:a.category_id,iscrowd:a.iscrowd,area:w*h,rect:[Math.max(0,Math.floor(x)),Math.max(0,Math.floor(y)),Math.min(im.width,Math.ceil(x+w)),Math.min(im.height,Math.ceil(y+h))]}}).filter(b=>b.rect[2]>b.rect[0]&&b.rect[3]>b.rect[1]);
 if(boxes.length){let b=boxes.slice().sort((a,b)=>b.area-a.area||a.id-b.id)[0];rects.oracle=b.rect;}
 let outputs={};for(let [k,r] of Object.entries(rects)){let input=api.resize(k==='full'?im:loc.crop(im,r)),z=api.run(model,input);outputs[k]={input_sha256:api.sha256(input),logits:z.logits,geometry:boxes.map(b=>({id:b.id,...loc.overlap(r,b.rect)}))};}
 return {rects,boxes,windows:l.windows,outputs};
}
