function runChecks(){
 let checks=0;const eq=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m);checks++},near=(a,b,m)=>{if(Math.abs(a-b)>1e-12)throw Error(m);checks++};
 const g=centers();eq(g.length,2125,'grid count');let pos=0;for(const [s,w] of [[8,40],[16,20],[32,10],[64,5]]){for(let k=0;k<w*w;k++)eq(g[pos++],[k%w*s,Math.floor(k/w)*s,s],'grid')}
 let maxError=0;for(let k=0;k<256;k++){let a=Array.from({length:8},(_,i)=>Math.sin(k*7+i*13)*15),w=a.map(Math.exp),want=w.reduce((s,x,i)=>s+x*i,0)/w.reduce((s,x)=>s+x,0);maxError=Math.max(maxError,Math.abs(integral(a)-want));near(integral(a),want,'integral');near(integral(a.map(x=>x+1000)),want,'shift')}
 near(integral(Array(8).fill(0)),3.5,'uniform');near(integral([1000,-1000,-1000,-1000,-1000,-1000,-1000,-1000]),0,'extreme');
 const a=new Float32Array(N*D),put=(i,c,s)=>a[i*D+c]=s;
 eq(decode(a),{candidates:0,detections:[]},'empty');put(0,15,.05);eq(decode(a).candidates,0,'strict threshold');put(0,15,.9);put(0,16,.8);put(1,15,.7);put(2124,0,.6);
 let r=decode(a);eq(r.candidates,4,'candidates');eq(r.detections.map(x=>[x.point,x.classId]),[[0,15],[0,16],[2124,0]],'class aware');eq(r.detections[0].box,[0,0,28/320,28/320],'origin clipping');eq(r.detections[2].box,[32/320,32/320,1,1],'last clipping');
 const items=Array.from({length:101},(_,i)=>({point:i,classId:i%80,score:.9-i*.001,box:[i/200,0,(i+.5)/200,.01]}));eq(nms(items).length,100,'cap');
 const q=(point,classId,score,box)=>({point,classId,score,box});eq(nms([q(0,0,.9,[0,0,1,1]),q(1,0,.8,[0,0,.6,1])]).length,2,'IoU equality');
 for(let k=0;k<128;k++){const items=Array.from({length:24},(_,i)=>{let x=((i*13+k*7)%40)/100,y=((i*3+k*11)%40)/100;return q(i,(i+k)%3,1-i/30,[x,y,x+.4,y+.4])});let ref=[];for(let c=0;c<3;c++){let queue=items.filter(x=>x.classId===c);while(queue.length){let v=queue.shift();ref.push(v);queue=queue.filter(w=>{const x=Math.max(0,Math.min(v.box[2],w.box[2])-Math.max(v.box[0],w.box[0])),y=Math.max(0,Math.min(v.box[3],w.box[3])-Math.max(v.box[1],w.box[1]));return x*y<=.6*((v.box[2]-v.box[0])*(v.box[3]-v.box[1])+(w.box[2]-w.box[0])*(w.box[3]-w.box[1])-x*y)})}}ref.sort((a,b)=>b.score-a.score);eq(nms(items),ref,'independent NMS')}
 let rejected=0;for(const bad of [()=>decode([]),()=>{a[0]=NaN;decode(a)},()=>{a[0]=1.01;decode(a)},()=>{a[0]=0;a[80]=Infinity;decode(a)}]){try{bad()}catch(e){rejected++}}eq(rejected,4,'reject');
 return {checks,grid:2125,integralVectors:256,independentNmsFixtures:128,rejected,maxError,failures:0};
}
