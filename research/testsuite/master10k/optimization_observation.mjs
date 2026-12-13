// Pure observation adapter. No network, filesystem, provider or dispatch actions.
export function reconcileObservation({queue, receipts, telemetry, feed, previous, pins, researchHead, snapshotUtc}) {
  const need=(x,msg)=>{if(!x)throw Error(msg)};
  const hash=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
  const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const id=x=>typeof x==="string"&&/^[a-z0-9][a-z0-9-]{0,63}$/.test(x);
  const date=x=>{need(typeof x==="string"&&/(Z|[+-]\d\d:\d\d)$/.test(x)&&Number.isFinite(Date.parse(x)),"invalid timestamp");return Date.parse(x)};
  const count=(arr)=>{const out={};for(const x of arr)out[x]=(out[x]||0)+1;return out};
  need(hash(researchHead)&&object(pins)&&["snapshot","queue","receipts","telemetry","feed","previous"].every(k=>hash(pins[k])),"source pins required");
  const now=date(snapshotUtc);
  need(queue?.schema==="albumist-private-task-v1"&&Array.isArray(queue.tasks)&&queue.tasks.length<=32,"queue schema");
  need(receipts?.schema==="albumist-private-receipts-v1"&&object(receipts.tasks)&&Object.keys(receipts.tasks).length<=128,"receipt schema");
  need(telemetry?.schema==="albumist-oci-telemetry-v1"&&typeof telemetry.bridge_status==="string"&&Number.isFinite(telemetry.root_free_gib)&&telemetry.root_free_gib>=0,"telemetry schema");
  need(feed?.schema==="albumist-test-evidence-v1"&&Array.isArray(feed.entries),"evidence schema");
  need(previous?.schema==="albumist-current-observation-v1"&&object(previous.oracle)&&object(previous.evidence)&&object(previous.scientific),"previous state schema");
  const seen=new Set(), statuses=["STARTED","SUCCEEDED","FAILED","TIMED_OUT"],terminal=["SUCCEEDED","FAILED","TIMED_OUT"];
  const rows=Object.entries(receipts.tasks);
  for(const [k,r] of rows){
    need(id(k)&&object(r)&&hash(r.commit)&&hash(r.blob)&&statuses.includes(r.status),"invalid launcher receipt");
    const start=date(r.utc);
    if(terminal.includes(r.status))need(date(r.finished_utc)>=start&&date(r.finished_utc)<=now,"invalid terminal timestamp");
    need(start<=now,"future launcher receipt");
  }
  const unresolved=[];
  for(const t of queue.tasks){
    need(object(t)&&id(t.id)&&!seen.has(t.id)&&hash(t.commit)&&hash(t.blob)&&typeof t.path==="string"&&/^research\/provider\/oci_trial_master_v1\/tasks\/[a-zA-Z0-9_-]+\.py$/.test(t.path),"invalid queue item");
    seen.add(t.id);
    const r=Object.hasOwn(receipts.tasks,t.id)?receipts.tasks[t.id]:null;
    if(!r)unresolved.push("missing_receipt");
    else if(r.commit!==t.commit||r.blob!==t.blob)unresolved.push("pin_mismatch");
    else if(!terminal.includes(r.status))unresolved.push("nonterminal_launcher");
  }
  const historicalStarted=rows.filter(([k,r])=>r.status==="STARTED"&&!seen.has(k)).length;
  const evidenceIds=new Set();
  for(const e of feed.entries){
    need(object(e)&&typeof e.id==="string"&&e.id.length>0&&!evidenceIds.has(e.id)&&/^T(0[1-9]|1[0-4])$/.test(e.suite)&&["verified","blocked"].includes(e.status)&&hash(e.evidence_blob),"invalid evidence entry");
    evidenceIds.add(e.id);need(date(e.utc)<=now,"future evidence");
  }
  const age=Math.floor((now-date(telemetry.utc))/1000);
  need(age>=0,"future telemetry");
  const latest=feed.entries.reduce((a,e)=>!a||date(e.utc)>date(a)?e.utc:a,null);
  const prevLatest=previous.evidence.latest_entry_utc;
  const historicalCount=Object.values(previous.oracle.launcher_receipt_counts||{}).reduce((a,b)=>a+b,0);
  need(feed.entries.length>=previous.evidence.entries&&rows.length>=historicalCount,"aggregate history regressed");
  if(prevLatest)need(latest&&date(latest)>=date(prevLatest),"evidence timestamp regressed");
  need(date(telemetry.utc)>=date(previous.oracle.telemetry_utc),"telemetry timestamp regressed");
  const issues=unresolved.length+historicalStarted;
  return {schema:"albumist-current-observation-v1",scope:"Private read-only observation; no dispatch, scientific approval or live worker proof.",research_head:researchHead,snapshot_utc:snapshotUtc,source_pins:pins,oracle:{telemetry_utc:telemetry.utc,telemetry_age_at_snapshot_seconds:age,telemetry_fresh_at_snapshot:age<=1200,bridge_status:telemetry.bridge_status,root_free_gib:telemetry.root_free_gib,queue_entries:queue.tasks.length,unreconciled_launcher_entries:unresolved.length,launcher_issues:count(unresolved),historical_unresolved_launchers:historicalStarted,launcher_receipt_counts:count(rows.map(([,r])=>r.status)),journal_capacity_limit:128,journal_remaining_at_snapshot:128-rows.length,detached_worker_inventory:"unknown"},evidence:{entries:feed.entries.length,counts:count(feed.entries.map(e=>e.status)),suites:[...new Set(feed.entries.map(e=>e.suite))].sort(),latest_entry_utc:latest,new_entries_since_previous:feed.entries.length-previous.evidence.entries},scientific:previous.scientific,progress:{state:issues?"NEEDS_RECONCILIATION":"UNKNOWN",reason:issues?"launcher evidence unresolved":"verified detached-worker inventory unavailable",dispatch_authorized:false,retry_authorized:false,shutdown_authorized:false},limitations:["Launcher completion is not worker completion.","Aggregate counts do not prove complete history, worker inactivity, cost or scientific acceptance.","No live dashboard deployment or autonomous scheduler execution established."]};
}

export function runControls(){
  const stamp="2026-01-01T10:00:00Z",h="a".repeat(40),b="b".repeat(40);
  const fixture=()=>({queue:{schema:"albumist-private-task-v1",tasks:[{id:"fixture",commit:h,blob:b,path:"research/provider/oci_trial_master_v1/tasks/fixture.py"}]},receipts:{schema:"albumist-private-receipts-v1",tasks:{fixture:{status:"SUCCEEDED",commit:h,blob:b,utc:stamp,finished_utc:stamp}}},telemetry:{schema:"albumist-oci-telemetry-v1",bridge_status:"READY",root_free_gib:20,utc:stamp},feed:{schema:"albumist-test-evidence-v1",entries:[{id:"test",suite:"T01",status:"verified",evidence_blob:b,utc:stamp}]},previous:{schema:"albumist-current-observation-v1",oracle:{telemetry_utc:stamp,launcher_receipt_counts:{}},evidence:{entries:0,latest_entry_utc:null},scientific:{admission:"not established"}},pins:Object.fromEntries(["snapshot","queue","receipts","telemetry","feed","previous"].map(k=>[k,h])),researchHead:h,snapshotUtc:stamp});
  const assert=(x)=>{if(!x)throw Error("control assertion")};
  const rejects=(f)=>{let ok=false;try{reconcileObservation(f)}catch{ok=true}assert(ok)};
  const tests=[
    ["launcher_not_worker",()=>{const r=reconcileObservation(fixture());assert(r.progress.state==="UNKNOWN"&&r.oracle.unreconciled_launcher_entries===0&&!r.progress.dispatch_authorized)}],
    ["missing_receipt",()=>{const f=fixture();f.receipts.tasks={};assert(reconcileObservation(f).progress.state==="NEEDS_RECONCILIATION")}],
    ["pin_conflict",()=>{const f=fixture();f.receipts.tasks.fixture.blob=h;assert(reconcileObservation(f).oracle.launcher_issues.pin_mismatch===1)}],
    ["started_launcher",()=>{const f=fixture();f.receipts.tasks.fixture.status="STARTED";assert(reconcileObservation(f).oracle.launcher_issues.nonterminal_launcher===1)}],
    ["historical_started",()=>{const f=fixture();f.queue.tasks=[];f.receipts.tasks.fixture.status="STARTED";assert(reconcileObservation(f).oracle.historical_unresolved_launchers===1)}],
    ["timeout_terminal_not_success",()=>{const f=fixture();f.receipts.tasks.fixture.status="TIMED_OUT";const r=reconcileObservation(f);assert(r.oracle.launcher_receipt_counts.TIMED_OUT===1&&!r.progress.retry_authorized)}],
    ["duplicate_queue",()=>{const f=fixture();f.queue.tasks.push(f.queue.tasks[0]);rejects(f)}],
    ["duplicate_evidence",()=>{const f=fixture();f.feed.entries.push(f.feed.entries[0]);rejects(f)}],
    ["stale_telemetry",()=>{const f=fixture();f.snapshotUtc="2026-01-01T11:00:00Z";assert(!reconcileObservation(f).oracle.telemetry_fresh_at_snapshot)}],
    ["future_receipt",()=>{const f=fixture();f.receipts.tasks.fixture.finished_utc="2026-01-01T11:00:00Z";rejects(f)}],
    ["history_regression",()=>{const f=fixture();f.previous.evidence.entries=2;rejects(f)}],
    ["no_scientific_promotion",()=>{const f=fixture();const r=reconcileObservation(f);assert(r.scientific.admission==="not established"&&!r.progress.shutdown_authorized)}],
    ["capacity",()=>{const r=reconcileObservation(fixture());assert(r.oracle.journal_remaining_at_snapshot===127)}],
    ["source_pin_required",()=>{const f=fixture();delete f.pins.feed;rejects(f)}]
  ];
  for(const [name,test] of tests){test();}
  return {passed:tests.length,tests:tests.map(([name])=>name)};
}
