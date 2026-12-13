// Predeclared synthetic T09 source-assignment robustness diagnostic.
// No real images, no admission, no holdout, no oracle-correct prefilled labels.
// All arms receive same signals; only observed shared flag (possibly wrong) is supplied.
// Anchor arm assumes C is a separately sourced signal. That assumption is deliberately tested only in this design.
// Majority vs observed-family guard vs anchor agreement vs anchor-unanimity.
// Error rates, missingness and family misassignment are imposed, not measured.
function experiment(){
  const seeds=[9132027,9132028,9132029], N=5000, results=[];
  const names=["majority","observed_family_guard","anchor_agreement","anchor_unanimity"];
  function vote(xs){const a=xs.filter(x=>x===0).length,b=xs.filter(x=>x===1).length;return a>=2&&a>b?0:b>=2&&b>a?1:null}
  const fixtures=[
    vote([0,0,null])===0, vote([0,1,null])===null, vote([null,null,1])===null,
    vote([1,1,0])===1, vote([null,1,1])===1
  ];if(!fixtures.every(Boolean))throw Error("fixture");
  for(const p of [.65,.8,.95])for(const missing of [0,.3])for(const sharedProbability of [0,.5,1])for(const assignmentError of [0,.1,.3,.5]){
    const totals=Object.fromEntries(names.map(k=>[k,{correct:0,wrong:0,abstained:0}]));
    const seedResults=[];
    for(const seed of seeds){
      let state=seed;
      const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};
      const counts=Object.fromEntries(names.map(k=>[k,{correct:0,wrong:0,abstained:0}]));
      for(let i=0;i<N;i++){
        const truth=i%2, shared=rand()<sharedProbability, wrongAssignment=rand()<assignmentError;
        const observedShared=shared!==wrongAssignment;
        const e0=rand()>=p,e1=rand()>=p,e2=rand()>=p;
        const a=rand()<missing?null:truth^Number(e0);
        const b=rand()<missing?null:truth^Number(shared?e0:e1);
        const c=rand()<missing?null:truth^Number(e2);
        // Conflicting members of an observed shared family provide no family vote.
        const family=a!==null&&b!==null&&a!==b?null:a??b;
        const anchor=c!==null&&(a===c||b===c)?c:null;
        const unanimous=anchor!==null&&[a,b].every(v=>v===null||v===c)?c:null;
        const preds={majority:vote([a,b,c]),observed_family_guard:observedShared?vote([family,c]):vote([a,b,c]),anchor_agreement:anchor,anchor_unanimity:unanimous};
        for(const k of names)counts[k][preds[k]===null?"abstained":preds[k]===truth?"correct":"wrong"]++;
      }
      for(const k of names){const v=counts[k];if(v.correct+v.wrong+v.abstained!==N)throw Error("count");for(const m of Object.keys(v))totals[k][m]+=v[m]}
      seedResults.push({seed,counts});
    }
    results.push({p,missing,sharedProbability,assignmentError,n:N*seeds.length,counts:totals,seedResults});
  }
  return {schema:"albumist-t09-source-assignment-robustness-v4",synthetic_only:true,scientific_release:false,holdout_used:false,scenarios:results.length,seeds,rows_per_seed:N,paired_method_decisions:results.length*N*seeds.length*names.length,fixture_checks:fixtures.length,results,limitations:"Synthetic independent anchor C assumed; true reliability, dependencies and family labels not inferred. Reused seeded cases across conditions, not independent samples. No oracle-prefilled correct answers. Compare full-correct fraction, wrong fraction and coverage; no real-event performance claim."};
}
if(typeof module!=="undefined")module.exports=experiment;
if(typeof require!=="undefined"&&require.main===module)console.log(JSON.stringify(experiment(),null,2));
