// A137 display projection. Local JSON only. No fetch, storage, commands or raw log rendering.
const a137Int=(x)=>Number.isSafeInteger(x)&&x>=0;
const a137Num=(x)=>typeof x==="number"&&Number.isFinite(x)&&x>=0;
function a137Project(input){
 const need=(v,msg)=>{if(!v)throw Error(msg)};
 need(input&&input.schema==="a137-deepnote-summary/1","Unbekanntes Auswertungsformat");
 need(["synthetic_example","campaign_artifacts"].includes(input.data_class),"Datenklasse fehlt");
 need(input.lanes&&typeof input.lanes==="object","Spuren fehlen");
 const pin=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
 const source=typeof input.run==="string"&&/^[0-9]{1,22}$/.test(input.run)&&typeof input.attempt==="string"&&/^[1-9][0-9]{0,5}$/.test(input.attempt)&&pin(input.app_commit);
 const lanes={};
 for(const a of ["x64","arm"]){
  const z=input.lanes[a];need(z&&typeof z==="object","Architektur fehlt: "+a);
  for(const k of ["jobs_observed","seeds_in_received_ranges","attempted_seeds","resolved_new_seeds","green_new_seeds","red_new_seeds","attempted_unresolved","unattempted_received_or_planned","incomplete_blocks"])
    need(a137Int(z[k]),"Ungültige Zählung: "+k);
  need(z.planned_seeds===null||a137Int(z.planned_seeds),"Plan fehlt oder ungültig");
  need(z.resolved_new_seeds===z.green_new_seeds+z.red_new_seeds&&z.attempted_seeds===z.resolved_new_seeds+z.attempted_unresolved&&z.seeds_in_received_ranges>=z.attempted_seeds,"Inkonsistente Fallzahlen");
  need(z.planned_seeds===null||z.planned_seeds>=z.seeds_in_received_ranges&&z.planned_seeds===z.attempted_seeds+z.unattempted_received_or_planned,"Inkonsistenter Plan");
  need(z.planned_seeds!==null||z.seeds_in_received_ranges===z.attempted_seeds+z.unattempted_received_or_planned,"Inkonsistenter Empfang");
  for(const k of ["compute_seconds","counter_seconds"])need(a137Num(z[k]),"Ungültige Dauer");
  for(const k of ["resolved_new_per_compute_second","max_child_rss_mb"])need(z[k]===null||a137Num(z[k]),"Ungültiger Messwert");
  if(z.resolved_new_per_compute_second!==null)need(z.compute_seconds>0&&Math.abs(z.resolved_new_per_compute_second-z.resolved_new_seeds/z.compute_seconds)<=0.000051,"Ungültige Rate");
  const waits=z.queue_wait_seconds;
  if(waits!==null)need(waits&&a137Num(waits.min)&&a137Num(waits.median)&&a137Num(waits.max)&&waits.min<=waits.median&&waits.median<=waits.max&&a137Int(waits.jobs)&&waits.jobs>0&&waits.jobs===z.jobs_observed,"Wartezeit inkonsistent");
  const state=z.block_status;need(state&&typeof state==="object"&&!Array.isArray(state)&&Object.entries(state).every(([k,v])=>["gruen","rot","haenger","absturz","rechnerfehler"].includes(k)&&a137Int(v)),"Blockstatus ungültig");
  const counter=z.counter_block_status;need(counter&&typeof counter==="object"&&!Array.isArray(counter)&&Object.entries(counter).every(([k,v])=>["gruen","rot","haenger","absturz","rechnerfehler"].includes(k)&&a137Int(v)),"Gegenprobenstatus ungültig");
  const appEvents=(state.haenger||0)+(state.absturz||0)+(counter.haenger||0)+(counter.absturz||0);
  const infra=(state.rechnerfehler||0)+(counter.rechnerfehler||0);
  lanes[a]={...Object.fromEntries(["jobs_observed","planned_seeds","attempted_seeds","resolved_new_seeds","green_new_seeds","red_new_seeds","attempted_unresolved","unattempted_received_or_planned","incomplete_blocks","compute_seconds","counter_seconds","resolved_new_per_compute_second","max_child_rss_mb"].map(k=>[k,z[k]])),queue:waits===null?null:waits.median,appEvents,infra};
 }
 const all=[...(Array.isArray(input.findings)?input.findings:[]),...(Array.isArray(input.counterprobe_only_findings)?input.counterprobe_only_findings:[])];
 need(Array.isArray(input.findings)&&Array.isArray(input.counterprobe_only_findings)&&all.length<=160100,"Befunde fehlen oder zu groß");
 const keys=new Set();for(const f of all){need(f&&a137Int(f.seed)&&f.seed>0&&["x64","arm"].includes(f.arch)&&["bestätigt","unbestätigt","nur "+f.arch].includes(f.stufe),"Befund ungültig");const k=f.arch+":"+f.seed;need(!keys.has(k),"Doppelter Befund");keys.add(k)}
 for(const a of ["x64","arm"]){const f=all.filter(x=>x.arch===a);lanes[a].findings=f.length;lanes[a].confirmed=f.filter(x=>x.stufe==="bestätigt").length;lanes[a].single=f.filter(x=>x.stufe==="nur "+a).length;lanes[a].unconfirmed=f.filter(x=>x.stufe==="unbestätigt").length;}
 need(source||Object.values(lanes).every(z=>z.jobs_observed===0),"Lauf/App-Pin fehlt");
 return {class:input.data_class,run:source?input.run:null,attempt:source?input.attempt:null,app:source?input.app_commit:null,lanes,findings:all.map(f=>({seed:f.seed,arch:f.arch,stage:f.stufe}))};
}
// A Git blob fingerprint binds the selected bytes, not the authenticity of either local file.
async function a137BlobSha(bytes){
 const prefix=new TextEncoder().encode("blob "+bytes.byteLength+"\0");
 const joined=new Uint8Array(prefix.length+bytes.byteLength);joined.set(prefix);joined.set(bytes,prefix.length);
 if(!globalThis.crypto?.subtle)throw Error("Fingerabdruck hier nicht verfügbar");
 return Array.from(new Uint8Array(await globalThis.crypto.subtle.digest("SHA-1",joined)),n=>n.toString(16).padStart(2,"0")).join("");
}
function a137AnnotationProject(data,blob,input){
 const need=(v,msg)=>{if(!v)throw Error(msg)};
 const pin=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x);
 const bounded=(x,n)=>typeof x==="string"&&x.length>0&&x.length<=n&&!/[\x00-\x1f\x7f]/.test(x);
 need(data?.class==="campaign_artifacts"&&pin(blob),"Echte Auswertung mit Dateifingerabdruck zuerst öffnen");
 need(input&&input.schema==="a137-finding-annotations/1","Unbekanntes Befundformat");
 need(input.run===data.run&&input.attempt===data.attempt&&input.app_commit===data.app&&input.summary_blob===blob,"Befunddatei passt nicht zu Lauf, App oder Auswertungsdatei");
 need(Array.isArray(input.findings)&&input.findings.length<=Math.min(10000,data.findings.length),"Ungültige Befundanzahl");
 const refs=new Map(data.findings.map(f=>[f.arch+":"+f.seed,f]));const seen=new Set();
 return input.findings.map(f=>{
  const k=f?.primary_arch+":"+f?.seed,r=refs.get(k);
  need(r&&r.stage===f.stage&&f.stage==="bestätigt"&&!seen.has(k),"Befund nicht eindeutig im geladenen Ergebnis bestätigt");
  need(["x64","arm"].includes(f.counter_arch)&&f.counter_arch!==f.primary_arch,"Gegenarchitektur ungültig");
  need(typeof f.app_finding_id==="string"&&/^Z[1-9][0-9]{0,8}$/.test(f.app_finding_id)&&bounded(f.rule_label,160)&&bounded(f.source_location,240)&&bounded(f.app_status,240)&&pin(f.annotation_source_commit),"Befundangaben ungültig");
  seen.add(k);
  return {seed:r.seed,primary:r.arch,counter:f.counter_arch,id:f.app_finding_id,rule:f.rule_label,location:f.source_location,status:f.app_status,source:f.annotation_source_commit};
 });
}
function a137Mount(root){
 const $=id=>root.querySelector("#"+id);
 let selected=null,blob=null,annotation=[],version=0;
 function renderFindings(){const list=$("a137-findings");list.replaceChildren();$("a137-annotation-file").disabled=!selected||selected.class!=="campaign_artifacts"||!blob;const note=$("a137-finding-state");note.textContent=!selected?"Keine Befunde geladen.":!selected.findings.length?"Keine gemeldeten Seed-Funde in dieser Datei.":!blob?"Dateifingerabdruck nicht verfügbar; Zusatzbelege gesperrt.":annotation.length?annotation.length+" zugeordnete(r) Zusatzbeleg(e) · datiert, nicht live oder unabhängig authentifiziert":"Seed-Funde vorhanden · passende Zusatzdatei optional öffnen.";
 const map=new Map(annotation.map(f=>[f.primary+":"+f.seed,f]));for(const f of (selected?.findings||[]).slice(0,100)){const p=document.createElement("p");const x=map.get(f.arch+":"+f.seed);p.textContent="Seed "+f.seed+" · "+f.arch+" · "+f.stage+(x?" · "+x.id+" · Gegenprobe "+x.counter+" · "+x.rule+" · "+x.location+" · "+x.status+" · Quelle "+x.source.slice(0,12):"");list.append(p)}if((selected?.findings.length||0)>100){const p=document.createElement("p");p.textContent="Weitere Befunde: "+(selected.findings.length-100)+" (in der Quelldatei).";list.append(p)}}
 const num=x=>x==null?"—":x.toLocaleString("de-DE",{maximumFractionDigits:4});
 const labels=[["jobs_observed","Empfangene Primärjobs"],["planned_seeds","Geplante Seeds"],["resolved_new_seeds","Verwertbar geprüfte neue Seeds"],["green_new_seeds","Davon grün"],["red_new_seeds","Davon rot"],["attempted_unresolved","Begonnen, Ergebnis unklar"],["unattempted_received_or_planned","Nicht gerechnet"],["incomplete_blocks","Unvollständige Blöcke"],["findings","Seed-Funde"],["confirmed","Architekturübergreifend bestätigt"],["single","Nur diese Architektur"],["unconfirmed","Gegenprobe offen"],["appEvents","Hänger/Absturz (Blöcke)"],["infra","Rechnerfehler (Blöcke)"],["compute_seconds","Primär-Rechenzeit (s)"],["counter_seconds","Gegenproben-Rechenzeit (s)"],["resolved_new_per_compute_second","Verwertbare Seeds / Rechensekunde"],["max_child_rss_mb","Max. Child-RSS (MB)"],["queue","Mediane Wartezeit (s)"]];
 function render(data){
  $("a137-state").textContent=!data?"Keine Kampagnenergebnisse eingelesen – unbekannt":data.class==="synthetic_example"?"SYNTHETISCHES BEISPIEL – keine echten App-Messwerte":"Lokale Kampagnenauswertung – Herkunft nicht unabhängig verifiziert";
  $("a137-source").textContent=data?.run?"Run "+data.run+" · Versuch "+data.attempt+" · App "+data.app.slice(0,12):"Kein Laufbeleg. Keine Live-Verbindung für diese Spur.";
  const list=$("a137-lanes");list.replaceChildren();
  for(const a of ["x64","arm"]){
   const z=data?.lanes[a],article=document.createElement("article");article.className="a137-card";
   const h=document.createElement("h3");h.textContent="GitHub-Linux "+(a==="arm"?"ARM":"x64");article.append(h);
   const p=document.createElement("p");p.className="a137-sub";p.textContent=!z?"Nicht belegt":z.jobs_observed===0?"Kein Primärjob empfangen":"Datierter Laufbeleg, keine Live-Auslastung";article.append(p);
   for(const [key,label] of labels){const row=document.createElement("div");row.className="a137-row";const l=document.createElement("span"),v=document.createElement("strong");l.textContent=label;v.textContent=num(z?.[key]);row.append(l,v);article.append(row)}
   list.append(article);
  }
 }
 $("a137-file").addEventListener("change",async()=>{const f=$("a137-file").files[0];if(!f)return;const v=++version;$("a137-file").value="";try{if(f.size>2*1024*1024)throw Error("Datei zu groß");const bytes=new Uint8Array(await f.arrayBuffer());const x=a137Project(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes)));let hash=null;try{hash=await a137BlobSha(bytes)}catch(e){}if(v!==version)return;selected=x;blob=hash;annotation=[];render(x);renderFindings();$("a137-error").textContent=""}catch(e){if(v===version)$("a137-error").textContent="Nicht übernommen: "+e.message}});
 $("a137-annotation-file").addEventListener("change",async()=>{const f=$("a137-annotation-file").files[0];if(!f)return;const v=++version;$("a137-annotation-file").value="";try{if(f.size>2*1024*1024)throw Error("Datei zu groß");const raw=JSON.parse(await f.text());if(v!==version)return;annotation=a137AnnotationProject(selected,blob,raw);renderFindings();$("a137-error").textContent=""}catch(e){if(v===version)$("a137-error").textContent="Zusatzbeleg nicht übernommen: "+e.message}});
 $("a137-clear").addEventListener("click",()=>{version++;selected=null;blob=null;annotation=[];render(null);renderFindings();$("a137-error").textContent=""});render(null);renderFindings();
}

export {a137Project,a137Mount,a137AnnotationProject,a137BlobSha};
