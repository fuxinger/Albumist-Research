// T09 source-family guard: fixed synthetic experiment, no real data.
function experiment(){
  // Synthetic sensitivity only. Source-family labels are assumed, not inferred.
  const results=[];
  for(const p of [.65,.8,.95]) for(const missing of [0,.3]) for(const shared of [false,true]){
    let state=9132026;
    const random=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};
    const counts=Object.fromEntries(["agreement","family_guard","three_family"].map(a=>[a,{correct:0,wrong:0,abstained:0}]));
    for(let i=0;i<10000;i++){
      const truth=i%2, original=i%10<4?truth:null;
      const errors=[random()>=p,random()>=p,random()>=p];
      const signals=errors.map((e,j)=>random()<missing?null:truth^Number(shared&&j===1?errors[0]:e));
      const [a,b,c]=signals;
      const agree=a!==null&&a===b?a:null;
      const independent=shared?(a!==null&&a===c?a:b!==null&&b===c?b:null):agree;
      const triple=!shared&&a!==null&&a===b&&b===c?a:null;
      for(const [arm,value] of Object.entries({agreement:agree,family_guard:independent,three_family:triple})){
        const pred=original??value;
        counts[arm][pred===null?"abstained":pred===truth?"correct":"wrong"]++;
      }
    }
    for(const c of Object.values(counts))if(c.correct+c.wrong+c.abstained!==10000)throw Error("count mismatch");
    results.push({p,missing,shared,counts});
  }
  return {synthetic_only:true,scientific_release:false,holdout_used:false,scenarios:results.length,decisions:results.length*30000,results};
}
console.log(JSON.stringify(experiment(),null,2));
