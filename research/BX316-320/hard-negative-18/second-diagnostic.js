function secondDiagnostic(first,half,transfer,oldCode,frozen){
 if(half.length!==20||half.some((x,i)=>x.id!==first.imageIds[i]))throw Error("identity alignment");
 const vectors=half.map(x=>x.embedding.map(v=>(v-x.embedding_zero)*x.embedding_scale));
 function cosine(a,b){let aa=0,bb=0,ab=0;for(let i=0;i<a.length;i++){aa+=a[i]*a[i];bb+=b[i]*b[i];ab+=a[i]*b[i]}if(!(aa>0&&bb>0))throw Error("norm");return Math.min(1,Math.max(0,ab/Math.sqrt(aa*bb)))}
 const rows=first.source.rows.map(r=>({...r,half:cosine(vectors[r.i],vectors[r.j])}));
 const score={small:r=>r.scores.mobile,half:r=>r.half,mean:r=>(r.scores.mobile+r.half)/2,visual:r=>r.scores.visual,dct:r=>r.scores.dct};
 const pairMetrics={};for(const [k,s] of Object.entries(score)){const pos=rows.filter(r=>r.truth.G),neg=rows.filter(r=>!r.truth.G);let win=0;for(const p of pos)for(const n of neg)win+=s(p)>s(n)?1:s(p)===s(n)?.5:0;let top1=0;for(let i=0;i<20;i++){const q=rows.filter(r=>r.i===i||r.j===i),best=Math.max(...q.map(s));if(q.filter(r=>s(r)===best).every(r=>r.truth.G))top1++}pairMetrics[k]={positive:pos.length,negative:neg.length,auc:win/(pos.length*neg.length),top1,queries:20}}
 const result={};for(const k of ["half","mean"]){let source={rows:rows.map(r=>({i:r.i,j:r.j,truth:r.truth,scores:{...r.scores,mobile:score[k](r)}}))};result[k]=transfer(oldCode,source,frozen,first.groups,740000);if(JSON.stringify(result[k].testCases)!==JSON.stringify(first.testCases))throw Error("episode mismatch")}
 return {pairMetrics,rows,result};
}
