"use strict";
function selftest(m){
 let tests=[];
 const eq=(name,x,y)=>{if(typeof x==="number"&&typeof y==="number"?Math.abs(x-y)>1e-10:JSON.stringify(x)!==JSON.stringify(y))throw Error(name+": "+JSON.stringify(x)+" != "+JSON.stringify(y));tests.push(name)};
 const rejects=(name,fn)=>{let ok=false;try{fn()}catch(e){ok=true}eq(name,ok,true)};
 let b=m.binary([1,1,0,0,null,1],[1,0,1,0,1,null]);eq("confusion", [b.tp,b.fn,b.fp,b.tn,b.unknown,b.abstain],[1,1,1,1,1,1]);eq("binary f1",b.f1,.5);eq("abstention coverage",b.coverage,.8);eq("undefined recall",m.binary([0],[0]).recall,null);
 let l=m.multilabel([[1,0],[0,null]],[[1,1],[1,0]]);eq("micro f1",l.micro.f1,.5);eq("macro f1",l.macroF1,1/3);eq("unknown retained",l.micro.unknown,1);
 let r=m.retrieval(["b","a","c"],{a:1,b:0,c:1,d:1},2);eq("AP denominator includes missed",r.AP,(.5+2/3)/3);eq("recall@k",r.recallAtK,1/3);eq("perfect nDCG",m.retrieval(["a","b"],{a:3,b:1},2).ndcgAtK,1);rejects("unknown relevance rejected",()=>m.retrieval(["z"],{a:1},1));rejects("ranking duplicates rejected",()=>m.retrieval(["a","a"],{a:1},2));
 eq("CER",m.textError("kitten","sitting").rate,.5);eq("WER",m.textError("a b c","a d c","word").rate,1/3);eq("Unicode",m.textError("😃a","😃b").rate,.5);eq("empty ref undefined",m.textError("","a").rate,null);
 eq("IoU",m.iou([0,0,2,2],[1,1,3,3]),1/7);eq("nonoverlap",m.iou([0,0,1,1],[2,2,3,3]),0);rejects("invalid boxes",()=>m.iou([0,0,0,1],[0,0,1,1]));
 eq("boundary unique matching",m.boundaries([0,10],[1,2,9],2).f1,.8);eq("boundary no match",m.boundaries([0],[2],1).f1,0);rejects("duplicate boundaries",()=>m.boundaries([1,1],[1],1));
 let c=m.clusters(["a","a","b","b"],["x","x","x","x"]);eq("cluster merge precision",c.precision,.5);eq("cluster merge recall",c.recall,1);eq("cluster perfect",m.clusters(["a","b"],["x","y"]).f1,1);
 eq("Spearman inverse",m.spearman([1,2,3],[3,2,1]),-1);eq("Spearman ties",m.spearman([1,1,2],[2,2,4]),1);eq("constant undefined",m.spearman([1,1],[1,2]),null);
 eq("preference unknown/abstain",m.preference([1,0,-1,null],[1,null,1,1]),{correct:1,judged:3,unknown:1,abstain:1,accuracyAll:1/3,accuracyAnswered:.5,coverage:2/3});
 eq("hard gate",m.invariants([{id:"neverAdd",pass:false},{id:"offline",pass:true}]),{passed:false,failures:["neverAdd"]});rejects("duplicate check IDs",()=>m.invariants([{id:"a",pass:true},{id:"a",pass:true}]));
 return {status:"PASS_SYNTHETIC_METRIC_CONTROLS",count:tests.length,tests,scope:"Reference metric primitives only; no data/model/native or acceptance evidence."}
}
module.exports=selftest;

if(require.main===module)console.log(JSON.stringify(module.exports(require('./metrics.cjs')),null,2));
