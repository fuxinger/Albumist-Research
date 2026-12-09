// Post-failure policy experiment: no re-fitting, preserve proposal and authorization as separate channels.
function gateDiagnostic(z){
 const counts={};
 for(const arm of ["mobile","hybrid"]){
  counts[arm]={};
  for(const min of [1,2]){
   const rows={};let acceptedWrong=0;
   for(let i=0;i<z.testCases.length;i++){
    const c=z.testCases[i],proposal=z.decisions[arm][i];
    for(const k of ["all",c.reg])if(!rows[k])rows[k]={correct:0,wrong:0,withheldCorrect:0,withheldWrong:0,missedTruth:0};
    for(let q=0;q<3;q++){
     const j=proposal[q];let support=0;
     if(j>=0){
      // Observed token overlap only. Token authenticity is NOT proven.
      for(const x of new Set(c.now[q].ids))if(c.old[j].ids.includes(x)&&c.old.filter(a=>a.ids.includes(x)).length===1&&c.now.filter(a=>a.ids.includes(x)).length===1)support++;
     }
     const accept=j>=0&&support>=min;
     for(const k of ["all",c.reg]){
      const r=rows[k];
      if(j>=0){if(accept){if(c.truth[q]===j)r.correct++;else r.wrong++}else if(c.truth[q]===j)r.withheldCorrect++;else r.withheldWrong++}
      if(c.truth[q]>=0&&(!accept||j!==c.truth[q]))r.missedTruth++;
     }
    }
   }
   for(const [k,r] of Object.entries(rows)){const n=k==="all"?z.testCases.length:z.testCases.filter(c=>c.reg===k).length;const a=r.correct+r.wrong;r.error=a?r.wrong/a:null;r.recall=r.correct/(2*n)}
   counts[arm][min]=rows;
  }
 }
 return counts;
}
