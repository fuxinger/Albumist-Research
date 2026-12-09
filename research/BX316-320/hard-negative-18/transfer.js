// Frozen hybrid17 transfer; shares its exact feature, scoring, episode generator and decision code.
function transfer(oldCode,source,frozen,groups,seed){
 let s=oldCode;
 function replace(a,b){if(!s.includes(a))throw Error("missing original block: "+a.slice(0,80));s=s.replace(a,b)}
 const start=s.indexOf(" const rows=source.rows,groups="),end=s.indexOf(" const M=",start);
 if(start<0||end<0)throw Error("original structure");
 s=s.slice(0,start)+" const rows=source.rows,groups=providedGroups,split={test:providedGroups.map((_,i)=>i)};\n"+s.slice(end);
 replace("length:51", "length:providedGroups.flat().length");replace("i<51","i<providedGroups.flat().length");
 replace("{dev:710000,val:720000,test:730000}","{test:providedSeed}");
 const a=s.indexOf(" const ml=train("),b=s.indexOf(" const score=",a);
 if(a<0||b<0)throw Error("training block");
 s=s.slice(0,a)+" const models=frozen.models;\n"+s.slice(b);
 const c=s.indexOf(" const selected={},calibration={}");if(c<0)throw Error("selection block");
 s=s.slice(0,c)+`
 const selected=frozen.selected,summary={},decisions={},testScores={};
 for(const arm of arms){
  const {t,m}=selected[arm];
  summary[arm]={all:metrics(cases.test,arm,t,m),regimes:Object.fromEntries(regimes.map(r=>[r,metrics(cases.test.filter(c=>c.reg===r),arm,t,m)]))};
  testScores[arm]=cases.test.map(c=>c.x.map(row=>row.map(x=>score(arm,x))));
  decisions[arm]=testScores[arm].map(mat=>decide(mat,t,m));
 }
 return {groups,caseCount:cases.test.length,assignmentCount:assignments.length,selected,summary,testCases:cases.test.map(({x,...c})=>c),decisions,testScores};
 }`;
 return new Function("providedGroups","providedSeed","frozen",s+"\nreturn experiment")(groups,seed,frozen)(source);
}
function pairMatrix(data,baseline){
 const vectors=data.map(x=>x.embedding.map(v=>(v-x.embedding_zero)*x.embedding_scale));
 function cosine(a,b){let aa=0,bb=0,ab=0;for(let i=0;i<a.length;i++){aa+=a[i]*a[i];bb+=b[i]*b[i];ab+=a[i]*b[i]}if(!(aa>0&&bb>0))throw Error("norm");return Math.min(1,Math.max(0,ab/Math.sqrt(aa*bb)))}
 const rows=[];
 for(let i=0;i<data.length;i++)for(let j=i+1;j<data.length;j++){
  const a=data[i],b=data[j];rows.push({i,j,truth:{G:a.group===b.group},scores:{dct:baseline.dct(a,b),visual:baseline.visual(a.visual,b.visual),mobile:cosine(vectors[i],vectors[j])}});
 }return {rows};
}
