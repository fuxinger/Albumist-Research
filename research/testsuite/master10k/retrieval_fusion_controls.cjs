"use strict";
function selftest(f){
 let n=0;const ck=(x,msg)=>{if(!x)throw Error(msg);n++};const rejects=(fn,msg)=>{let b=false;try{fn()}catch(e){b=true}ck(b,msg)};
 const arms=["A","B","C"];
 const sample=(split,g,i)=>({id:split+i,split,group:g,adjudicated:true,relevance:{a:1,b:0,c:0},scores:{A:{a:.8,b:.3,c:.2},B:{a:.2,b:.9,c:.1},C:{a:.6,b:.7,c:.1}}});
 const dev=[sample("dev","d1",1),sample("dev","d2",2)],val=[sample("validation","v1",1),sample("validation","v2",2)],hold=[sample("holdout","h1",1),sample("holdout","h2",2)];
 ck(f.candidates(arms).length===13,"bounded variant count");
 let lock=f.select(dev,val,arms,2,4);ck(lock.status==="SELECTED_NOT_CONFIRMED","selection not acceptance");ck(lock.baseline.id==="single:A","best dev single");ck(lock.devRank[0].mAP===1,"perfect reference ranking");ck(lock.valRank.length>=4&&lock.valRank.length<=5,"bounded validation shortlist");
 let res=f.confirm(hold,lock,.01,32,1000);ck(res.verdict==="INCONCLUSIVE","no forced winner");ck(res.ci95[0]===0&&res.ci95[1]===0,"paired bootstrap");
 rejects(()=>f.select(dev,[{...val[0],group:"d1"}],arms,2,4),"validation leakage");
 rejects(()=>f.confirm([{...hold[0],group:"v1"},hold[1]],lock,.01),"holdout leakage");
 rejects(()=>f.select([{...dev[0],scores:{A:dev[0].scores.A,B:dev[0].scores.B}}],val,arms,2,4),"missing arm");
 rejects(()=>f.select([{...dev[0],scores:{...dev[0].scores,A:{a:2,b:.3,c:.2}}}],val,arms,2,4),"uncalibrated");
 rejects(()=>f.select([{...dev[0],split:"holdout"}],val,arms,2,4),"holdout selection");
 return {status:"PASS_SYNTHETIC_FUSION_CONTROLS",count:n,scope:"Reference late-fusion and group bootstrap controls, not actual model comparison."};
}
module.exports=selftest;

if(require.main===module)console.log(JSON.stringify(module.exports(require('./retrieval_fusion.cjs')(require('./metrics.cjs'))),null,2));
