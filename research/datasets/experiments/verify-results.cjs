// Independent distance/decision replay from saved bit strings. Does not decode images.
function verifyResults(copy,listing) {
  const ham=(a,b)=>{if(typeof a!=="string"||a.length!==b.length)throw Error("length");return Array.from(a).reduce((s,x,i)=>s+Number(x!==b[i]),0)/a.length;};
  const score=(q,g,arm)=>arm==="orbit"?Math.min(...g.orbit.map(h=>ham(q.p,h))):ham(q[arm],g[arm]);
  let counts={copyRows:0,copyPairs:0,copyFields:0,listingRows:0,listingPairs:0,listingFields:0};
  let sums={};
  for(const r of copy.rows){
    const item=copy.features.find(x=>x.id===r.id),q=item.queries.find(x=>x.kind===r.kind).features;
    const p=score(q,item.refs,r.arm),n=copy.features.filter(x=>x.id!==r.id).map(x=>score(q,x.refs,r.arm));
    const expected={pos:p,bestNegative:Math.min(...n),rank:1+n.filter(x=>x<p).length,tie:n.filter(x=>x===p).length,strictTop1:n.every(x=>x>p),trueAccept:p<=.2,falseAccepts:n.filter(x=>x<=.2).length,negativeCount:n.length};
    for(const [k,v] of Object.entries(expected)){if(r[k]!==v)throw Error("copy "+k);counts.copyFields++;}
    counts.copyRows++;counts.copyPairs+=n.length+1;
    let a=sums[r.arm]??={},b=a[r.kind]??={n:0,top1:0,trueAccept:0,falseAccepts:0,negativePairs:0};
    b.n++;b.top1+=r.strictTop1;b.trueAccept+=r.trueAccept;b.falseAccepts+=r.falseAccepts;b.negativePairs+=r.negativeCount;
  }
  if(JSON.stringify(sums)!==JSON.stringify(copy.summary))throw Error("copy aggregate");
  sums={};
  for(const r of listing.rows){
    const q=listing.features.find(x=>x.sha256===r.query),gallery=listing.features.filter((x,i)=>i%2===0);
    let scores=gallery.map(g=>({sha256:g.sha256,product:g.product,group:g.group,score:score(q.features,g.features,r.arm)}));
    for(let i=0;i<scores.length;i++){if(JSON.stringify(scores[i])!==JSON.stringify(r.scores[i]))throw Error("listing pair");counts.listingPairs++;}
    let p=scores.find(x=>x.product===q.product).score,n=scores.filter(x=>x.product!==q.product),h=n.filter(x=>x.group===q.group);
    let expected={strictTop1:n.every(x=>p<x.score),trueAccept:p<=.2,falseAccepts:n.filter(x=>x.score<=.2).length,hardFalseAccepts:h.filter(x=>x.score<=.2).length,hardNegativeCount:h.length,negativeCount:n.length};
    for(const [k,v] of Object.entries(expected)){if(r[k]!==v)throw Error("listing "+k);counts.listingFields++;}
    counts.listingRows++;
    let a=sums[r.arm]??={n:0,top1:0,accepted:0,falseAccepts:0,hardFalseAccepts:0,negativePairs:0,hardNegativePairs:0};
    a.n++;a.top1+=r.strictTop1;a.accepted+=r.trueAccept;a.falseAccepts+=r.falseAccepts;a.hardFalseAccepts+=r.hardFalseAccepts;a.negativePairs+=r.negativeCount;a.hardNegativePairs+=r.hardNegativeCount;
  }
  if(JSON.stringify(sums)!==JSON.stringify(listing.summary))throw Error("listing aggregate");
  return counts;
}
if(typeof module!=="undefined")module.exports=verifyResults;
