"use strict";
function controls(engine){
 const H="a".repeat(64),cases=[{id:"a",truth:1,split:"dev",group:"g1",adjudicated:true,evidence_sha256:H},{id:"b",truth:0,split:"dev",group:"g2",adjudicated:true,evidence_sha256:H}];
 const plan={task:"T03",metric:"binary",split:"dev",frozen:true,case_ids:["a","b"],corpus_sha256:H,reference_sha256:H,plan_sha256:H};
 const pred={arm:"fixture",plan_sha256:H,corpus_sha256:H,execution_sha256:H,rows:[{id:"a",status:"ok",prediction:1},{id:"b",status:"abstain"}]};
 let checks=[];function check(n,x){if(!x)throw Error(n);checks.push(n)}
 function rejects(n,fn){let failed=false;try{fn()}catch(e){failed=true}check(n,failed)}
 let e=engine.evaluate(plan,cases,pred);check("partial coverage explicit",e.coverage===.5&&e.abstentions===1);check("no release status",e.status==="EVALUATED_NOT_ACCEPTED");check("groups counted",e.independentGroups===2);
 rejects("wrong task metric",()=>engine.evaluate({...plan,task:"T14"},cases,pred));
 rejects("unfrozen plan",()=>engine.evaluate({...plan,frozen:false},cases,pred));
 rejects("missing predictions",()=>engine.evaluate(plan,cases,{...pred,rows:pred.rows.slice(0,1)}));
 rejects("duplicate predictions",()=>engine.evaluate(plan,cases,{...pred,rows:[pred.rows[0],pred.rows[0]]}));
 rejects("failed inference",()=>engine.evaluate(plan,cases,{...pred,rows:[pred.rows[0],{...pred.rows[1],status:"error"}]}));
 rejects("reference not adjudicated",()=>engine.evaluate(plan,[{...cases[0],adjudicated:false},cases[1]],pred));
 rejects("reference split differs",()=>engine.evaluate(plan,[{...cases[0],split:"holdout"},cases[1]],pred));
 rejects("wrong execution pin",()=>engine.evaluate(plan,cases,{...pred,execution_sha256:"unknown"}));
 rejects("wrong manifest pin",()=>engine.evaluate(plan,cases,{...pred,corpus_sha256:"b".repeat(64)}));
 check("all 14 suites mapped",Object.keys(engine.allowed).length===14);
 return {status:"PASS_SYNTHETIC_EVALUATION_CONTROLS",count:checks.length,checks,scope:"Reference evaluator contract controls only, no model runs."}
}
module.exports=controls;

if(require.main===module)console.log(JSON.stringify(module.exports(require('./evaluate.cjs')(require('./metrics.cjs'))),null,2));
