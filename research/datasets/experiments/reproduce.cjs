#!/usr/bin/env node
// Run from a checked-out research repository, using the exact external decoder source.
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),vm=require("node:vm");
const root=path.resolve(__dirname,"../../.."),base=__dirname;
const read=p=>fs.readFileSync(p),json=p=>JSON.parse(read(p));
function blob(b){return crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex");}
const decoderPath=process.argv[2]&&path.resolve(process.argv[2]);
if(!decoderPath)throw Error("Usage: node research/datasets/experiments/reproduce.cjs /path/to/jpeg-js-v0.4.4/lib/decoder.js");
if(blob(read(decoderPath))!=="1982481806e5fe29bd38cb008297f35731ade20b")throw Error("decoder blob mismatch");
const decoder=require(decoderPath);
const {processImage,evaluate,pixels,features,scores}=vm.runInNewContext(read(path.join(base,"copy-pilot-01/pilot.js")).toString()+"\n({processImage,evaluate,pixels,features,scores})");
function decode(record){
  const b=read(path.join(root,record.path));
  if(blob(b)!==record.sha||b.length!==record.bytes||crypto.createHash("sha256").update(b).digest("hex")!==record.sha256)throw Error("data integrity "+record.path);
  const img=decoder(b,{useTArray:true,formatAsRGBA:false,tolerantDecoding:false,maxResolutionInMP:12,maxMemoryUsageInMB:128});
  if(img.data.length!==3*img.width*img.height)throw Error("dimensions");return img;
}
const expectedCopy=json(path.join(base,"copy-pilot-01/results.json"));
const expectedListing=json(path.join(base,"listing-pilot-01/results.json"));
const wm=json(path.join(root,"research/datasets/libphash-cc0/manifest.json"));
const am=json(path.join(root,"research/datasets/abo/manifest.json"));
const plan=json(path.join(base,"listing-pilot-01/PREREG.json"));
const compare=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error("different "+label);};
const c=expectedCopy.features.map(x=>{const z=wm.files.find(y=>y.sha256===x.id);return processImage(decode(z),x.id);});
compare(c,expectedCopy.features,"copy features");
compare(evaluate(c),expectedCopy.rows,"copy rows");
const l=plan.rows.map(x=>{const z=am.files.find(y=>y.sha256===x.sha256&&y.product===x.product&&y.group===x.group),img=decode(z);return {...x,width:img.width,height:img.height,features:features(pixels(img,"identity"),true)};});
compare(l,expectedListing.features,"listing features");
let rows=[];const gallery=l.filter((x,i)=>i%2===0),queries=l.filter((x,i)=>i%2===1);
for(const q of queries)for(const arm of ["a","d","p","orbit"]){
  let s=gallery.map(g=>({sha256:g.sha256,product:g.product,group:g.group,score:scores(q.features,g.features)[arm]})),p=s.find(g=>g.product===q.product),n=s.filter(g=>g.product!==q.product),h=n.filter(g=>g.group===q.group);
  rows.push({query:q.sha256,product:q.product,group:q.group,arm,scores:s,strictTop1:n.every(x=>p.score<x.score),trueAccept:p.score<=.2,falseAccepts:n.filter(x=>x.score<=.2).length,hardFalseAccepts:h.filter(x=>x.score<=.2).length,hardNegativeCount:h.length,negativeCount:n.length});
}
compare(rows,expectedListing.rows,"listing rows");
console.log(JSON.stringify(require("./verify-results.cjs")(expectedCopy,expectedListing),null,2));
