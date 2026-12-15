// A133-GIT-CI/r1 DRAFT. Install only after independent review and direct activation approval.
const TASK = {"id":"a133-git-ci-probe-v1","commit":"1a69742ed8cbca7b53c13388036e30a9c0a37cab","blob":"88b8cca9309aa7f01acfb13be7e789832c57afb3","path":"research/provider/oci_trial_master_v1/tasks/a133_git_ci_probe_v1.py"};
function decide(q,r,h,prior,now,task,mode) {
  const fail=(why)=>({status:why,append:false});
  const hex=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
  const terminal=x=>["SUCCEEDED","FAILED","TIMED_OUT"].includes(x);
  const same=(a,b)=>a&&b&&a.id===b.id&&a.commit===b.commit&&a.blob===b.blob&&a.path===b.path;
  if(!q||q.schema!=="albumist-private-task-v1"||!Array.isArray(q.tasks)||q.tasks.length>32||
     !r||r.schema!=="albumist-private-receipts-v1"||!r.tasks||typeof r.tasks!=="object"||Array.isArray(r.tasks)||Object.keys(r.tasks).length>128) return fail("INVALID_CHANNEL");
  if(q.tasks.some(x=>!x||typeof x.id!=="string"||!hex(x.commit)||!hex(x.blob)||typeof x.path!=="string"||Object.keys(x).sort().join(",")!=="blob,commit,id,path")||new Set(q.tasks.map(x=>x.id)).size!==q.tasks.length) return fail("INVALID_QUEUE");
  const entry=q.tasks.find(x=>x.id===task.id), receipt=r.tasks[task.id];
  if(entry&&!same(entry,task)||receipt&&(receipt.commit!==task.commit||receipt.blob!==task.blob))return fail("PIN_MISMATCH");
  if(receipt)return fail(receipt.status==="SUCCEEDED"&&receipt.exit_code===0?"TRANSPORT_CONFIRMED":terminal(receipt.status)?"TRANSPORT_FAILED":"TRANSPORT_PENDING");
  if(entry)return fail("QUEUED");
  if(mode==="read")return fail("NOT_QUEUED");
  if(mode!=="send")return fail("INVALID_MODE");
  if(!Number.isFinite(now)||now>=Date.parse("2026-12-21T15:23:00Z"))return fail("EXPIRED");
  if(q.tasks.length>30||Object.keys(r.tasks).length>126)return fail("CAPACITY");
  if(q.tasks.some(x=>!terminal(r.tasks[x.id]?.status)||r.tasks[x.id]?.commit!==x.commit||r.tasks[x.id]?.blob!==x.blob))return fail("PRIOR_UNCONFIRMED");
  const k0=q.tasks.find(x=>x.id==="a133-lean-install-v1");
  if(!k0||k0.blob!=="81bba1196710a409b7810c0ef5528f91207bd222"||!prior||prior.source_blob!==k0.blob||prior.app_commit!=="98e4a1d746bef8b2b8e71fe4a56e12f55cfda111"||prior.group_empty!==true||!["BLOCKED","STOPPED","K0_PASSED"].includes(prior.status))return fail("K0_TERMINAL_UNCONFIRMED");
  const age=now-Date.parse(h?.utc);
  if(h?.bridge_status!=="READY"||h?.architecture!=="aarch64"||typeof h?.root_free_gib!=="number"||h.root_free_gib<15||!Number.isFinite(age)||age< -120000||age>1800000)return fail("HEALTH_UNCONFIRMED");
  return {status:"READY_TO_SEND",append:true,next:{schema:q.schema,tasks:[...q.tasks,task]}};
}
function selftest() {
 const t={id:"probe",commit:"a".repeat(40),blob:"b".repeat(40),path:"research/provider/oci_trial_master_v1/tasks/probe.py"};
 const k={id:"a133-lean-install-v1",commit:"c".repeat(40),blob:"81bba1196710a409b7810c0ef5528f91207bd222",path:"research/provider/oci_trial_master_v1/tasks/a133_lean_install_v1.py"};
 const now=Date.parse("2026-12-15T02:00:00Z");
 const q={schema:"albumist-private-task-v1",tasks:[k]},r={schema:"albumist-private-receipts-v1",tasks:{[k.id]:{commit:k.commit,blob:k.blob,status:"SUCCEEDED",exit_code:0}}};
 const h={utc:new Date(now-60000).toISOString(),architecture:"aarch64",bridge_status:"READY",root_free_gib:30};
 const p={source_blob:k.blob,app_commit:"98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",group_empty:true,status:"BLOCKED"};
 const checks=[
 ["append",decide(q,r,h,p,now,t,"send").append===true],
 ["read",decide(q,r,h,p,now,t,"read").status==="NOT_QUEUED"],
 ["duplicate",decide({...q,tasks:[k,t]},r,h,p,now,t,"send").status==="QUEUED"],
 ["receipt",decide({...q,tasks:[k,t]},{...r,tasks:{...r.tasks,probe:{commit:t.commit,blob:t.blob,status:"SUCCEEDED",exit_code:0}}},h,p,now,t,"read").status==="TRANSPORT_CONFIRMED"],
 ["stale",decide(q,r,{...h,utc:"2026-12-14T01:00:00Z"},p,now,t,"send").status==="HEALTH_UNCONFIRMED"],
 ["unknown group",decide(q,r,h,{...p,group_empty:false},now,t,"send").status==="K0_TERMINAL_UNCONFIRMED"],
 ["active",decide(q,{...r,tasks:{[k.id]:{...r.tasks[k.id],status:"STARTED"}}},h,p,now,t,"send").status==="PRIOR_UNCONFIRMED"],
 ["wrong pin",decide({...q,tasks:[k,{...t,blob:"d".repeat(40)}]},r,h,p,now,t,"read").status==="PIN_MISMATCH"],
 ["expiry",decide(q,r,h,p,Date.parse("2026-12-22T00:00:00Z"),t,"send").status==="EXPIRED"],
 ["unchanged original",q.tasks.length===1],
 ["failed receipt",decide({...q,tasks:[k,t]},{...r,tasks:{...r.tasks,probe:{commit:t.commit,blob:t.blob,status:"FAILED",exit_code:75}}},h,p,now,t,"read").status==="TRANSPORT_FAILED"],
 ["no K0",decide(q,r,h,null,now,t,"send").status==="K0_TERMINAL_UNCONFIRMED"]
 ];if(checks.some(x=>!x[1]))throw new Error(JSON.stringify(checks));return checks.length;
}

async function main() {
  const repo="fuxinger/Albumist-Research-Logs";
  const mode=process.argv[2];
  if(mode==="selftest"){console.log("SELFTEST "+selftest());return;}
  if(process.env.GITHUB_REPOSITORY!==repo||process.env.GITHUB_REF!=="refs/heads/main"||process.env.GITHUB_EVENT_NAME!=="workflow_dispatch"||!["send","read"].includes(mode)||!process.env.GH_TOKEN)throw new Error("CONTEXT");
  const api=async(path,method="GET",body)=>{
    const resp=await fetch("https://api.github.com/repos/"+repo+path,{method,headers:{"Authorization":"Bearer "+process.env.GH_TOKEN,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body),redirect:"error",signal:AbortSignal.timeout(15000)});
    if(!resp.ok)throw new Error("API_"+resp.status);
    return resp.json();
  };
  if((await api("")).private!==true)throw new Error("SCOPE");
  const ref=await api("/git/ref/heads/main");
  const head=ref.object.sha;
  const load=async(path,commit)=>{
    const f=await api("/contents/"+path+"?ref="+commit);
    if(f.type!=="file"||f.encoding!=="base64"||f.size>131072)throw new Error("INPUT_BOUND");
    return {sha:f.sha,data:JSON.parse(Buffer.from(f.content,"base64").toString("utf8"))};
  };
  const [q,r,h]=await Promise.all(["oracle-task-queue.json","oracle-task-receipts.json","oracle-master-status.json"].map(p=>load(p,head)));
  let prior=null;
  if(mode==="send"&&!q.data.tasks?.some(x=>x.id===TASK.id)){
    const k=await api("/git/ref/heads/oracle-a133-lean-install-v1-terminal");
    prior=(await load("oracle-a133-lean-install-v1.json",k.object.sha)).data;
  }
  const decision=decide(q.data,r.data,h.data,prior,Date.now(),TASK,mode);
  if(decision.append){
    const commit=await api("/contents/oracle-task-queue.json","PUT",{message:"[skip ci] A133-GIT-CI/r1 one transport probe",content:Buffer.from(JSON.stringify(decision.next,null,2)+"\n").toString("base64"),sha:q.sha,branch:"main"});
    const verified=await load("oracle-task-queue.json",commit.commit.sha);
    if(JSON.stringify(verified.data)!==JSON.stringify(decision.next))throw new Error("READBACK");
    console.log("QUEUED_NOT_EXECUTED");
  }else{
    console.log(decision.status);
    if(!["TRANSPORT_CONFIRMED","QUEUED","TRANSPORT_PENDING","NOT_QUEUED"].includes(decision.status))process.exitCode=1;
  }
}
main().catch(e=>{console.error("LINK_BLOCKED",/^API_[0-9]+$|^CONTEXT$|^SCOPE$|^INPUT_BOUND$|^READBACK$/.test(e.message)?e.message:"ERROR");process.exitCode=1;});
