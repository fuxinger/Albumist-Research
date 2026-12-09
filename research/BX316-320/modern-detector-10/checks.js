function runChecks(evaluate,match){
 const box=[0,0,1,1],v=['cat','dog'],t=(category,b=box)=>({category,box:b}),p=(category,b=box,score=.9)=>({category,box:b,score});
 let cases=[
 ['overlapping classes',[t('cat'),t('dog')],[p('cat'),p('dog')],[2,0,0,false,false,false]],
 ['duplicate',[t('cat')],[p('cat'),p('cat')],[1,1,0,false,false,false]],
 ['ambiguous assignment',[t('cat',[0,0,.75,1]),t('cat',[.25,0,1,1])],[p('cat'),p('cat',[0,0,.75,1])],[2,0,0,false,false,false]],
 ['score boundary',[t('cat')],[p('cat',box,.5),p('cat',box,.499)],[1,0,0,false,false,false]],
 ['iou boundary',[t('cat')],[p('cat',[0,0,.5,1])],[1,0,0,false,false,false]],
 ['negative FP',[],[p('dog')],[0,1,0,false,true,true]],
 ['negative abstain',[],[],[0,0,0,true,true,false]],
 ['positive abstain',[t('cat')],[],[0,0,1,true,false,false]],
 ['wrong class',[t('cat')],[p('dog')],[0,1,1,false,false,false]]];
 const eq=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m+': '+JSON.stringify(a));};
 for(const [name,truth,pred,expected] of cases){
 let r=evaluate(truth,pred,v);
 eq([r.tp,r.fp,r.fn,r.abstain,r.negative,r.negativeFalsePositive],expected,name);
 eq(r,evaluate(truth.slice().reverse(),pred.slice().reverse(),v),name+' permutation');
 for(const k of ['tp','fp','fn'])eq(Object.values(r.perClass).reduce((s,x)=>s+x[k],0),r[k],name+' class total');
 }
 const bad=[()=>evaluate([], [p('unknown')],v),()=>evaluate([], [p('cat',[0,0,0,1],.01)],v),()=>evaluate([], [p('cat',box,NaN)],v),()=>evaluate([t('cat',[-.1,0,1,1])],[],v),()=>evaluate([],[],['cat','cat']),()=>evaluate([], [p('dog',box,1.1)],v)];
 let rejected=0;for(const f of bad){try{f()}catch(e){rejected++}}eq(rejected,bad.length,'invalid input');
 function brute(edges,i=0,used=0){if(i===edges.length)return 0;let best=brute(edges,i+1,used);for(const j of edges[i])if(!(used&(1<<j)))best=Math.max(best,1+brute(edges,i+1,used|(1<<j)));return best;}
 let graphs=0;for(let bits=0;bits<512;bits++){const edges=Array.from({length:3},(_,i)=>[0,1,2].filter(j=>bits&(1<<(i*3+j))));eq(match(edges,3),brute(edges),'graph '+bits);graphs++;}
 return {cases:cases.length,permutationChecks:cases.length,perClassTotalChecks:cases.length*3,invalidRejected:rejected,independentGraphs:graphs,failures:0};
}
