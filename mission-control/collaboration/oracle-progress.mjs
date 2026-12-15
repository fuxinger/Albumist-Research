export function oracleProgress(input,now){
  const task="a133-lean-install-v2",commit="eef727c3d2316aa0b39c72281d24392c7d548bf1",blob="a0691bceaaa7b67c32daede9cac556c0aa78f54e",app="98e4a1d746bef8b2b8e71fe4a56e12f55cfda111";
  const names=["toolchain","packages","smoke","checkout","build","k0","publish"],labels=["Swift vorbereiten","Entwicklerpakete","Swift-Funktionstest","App-Quellcode","Kompilierung","K0 – 304 Fälle","Ergebnisrückfluss"];
  const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const ts=x=>typeof x==="string"&&x.length<=40&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)$/.test(x)?Date.parse(x):NaN;
  const num=(x,min,max)=>typeof x==="number"&&Number.isFinite(x)&&x>=min&&x<=max;
  const out={state:"UNKNOWN",task,app,elapsed:null,age:null,count:null,stage:null,steps:names.map((id,i)=>({id,label:labels[i],state:"UNKNOWN",seconds:null}))};
  const state=s=>({...out,state:s});
  if(!obj(input)||input.schema!=="albumist-oracle-progress-input-v1"||!Number.isFinite(now))return out;
  const r=input.receipt,b=input.heartbeat,t=input.result;
  if(!obj(r))return state("NO_RECEIPT");
  if(r.commit!==commit||r.blob!==blob)return state("PIN_MISMATCH");
  const launch=ts(r.utc);
  if(!Number.isFinite(launch)||launch>now)return state("INVALID_TIME");
  out.elapsed=Math.floor((now-launch)/1000);
  if(r.status!=="SUCCEEDED"||r.exit_code!==0)return state(r.status==="STARTED"?"LAUNCH_STARTED":"LAUNCH_UNCONFIRMED");
  if(t!==undefined&&t!==null){
    if(!obj(t)||t.schema!=="albumist-a133-k0-projection-v1"||t.app_commit!==app||t.campaign!=="K0"||t.expected_cases!==304)return state("INVALID_TERMINAL");
    if(t.status==="K0_PASSED_REPORTED"&&t.passed===true&&t.observed_cases===304&&num(t.seconds,.001,600)){out.count=304;out.steps[5]={...out.steps[5],state:"DONE",seconds:t.seconds};out.steps[6]={...out.steps[6],state:"REPORTED"};return state(t.status)}
    if(["BLOCKED","STOPPED","UNKNOWN"].includes(t.status)&&t.passed===false)return state(t.status);
    if(t.status!=="LAUNCH_CONFIRMED_TERMINAL_PENDING")return state("UNVERIFIED_TERMINAL");
  }
  if(b===undefined||b===null)return state(out.elapsed>2850?"TERMINAL_OVERDUE":"LAUNCH_CONFIRMED_TERMINAL_PENDING");
  if(!obj(b)||b.schema!=="albumist-oracle-heartbeat-v1"||b.task!==task||b.commit!==commit||b.blob!==blob||b.app_commit!==app)return state("HEARTBEAT_PIN_MISMATCH");
  const observed=ts(b.utc),started=ts(b.stage_started_utc),i=names.indexOf(b.stage);
  if(i<0||!Number.isFinite(observed)||!Number.isFinite(started)||started<launch-5000||observed<started||observed>now||!Number.isInteger(b.sequence)||b.sequence<1||!obj(b.completed))return state("INVALID_HEARTBEAT");
  if(Object.keys(b.completed).length!==i||!names.slice(0,i).every(k=>num(b.completed[k],0,2700)))return state("INVALID_HEARTBEAT");
  if(b.observed_cases!==undefined&&(i!==5||!Number.isInteger(b.observed_cases)||b.observed_cases<0||b.observed_cases>304))return state("INVALID_HEARTBEAT");
  out.age=Math.floor((now-observed)/1000);out.stage=b.stage;
  out.steps=out.steps.map((x,j)=>j<i?{...x,state:"DONE",seconds:b.completed[x.id]}:j===i?{...x,state:out.age>120?"LAST_OBSERVED":"ACTIVE_REPORTED",seconds:Math.floor((observed-started)/1000)}:{...x,state:"PENDING"});
  if(i===5&&Number.isInteger(b.observed_cases))out.count=b.observed_cases;
  return state(out.elapsed>2850?"TERMINAL_OVERDUE":out.age>120?"STALE_HEARTBEAT":"PROGRESS_REPORTED");
}
