// node render.js <url> <breite> <hoehe> <dpr> <proben> <ziel-ordner> <prozesse> <t0,t1,…|@datei>
// Rendert eine Seite Bild für Bild. Die Seite setzt window.fertig=true und stellt window.bild(t,proben) bereit (darf async sein).
// Gibt bild() eine data:-Adresse zurück, wird sie gespeichert; sonst macht das Werkzeug ein Bildschirmfoto der ganzen Seite (Canvas + HTML).
const fs=require('fs'),path=require('path');let pw;for(const m of['playwright-core','/opt/node22/lib/node_modules/playwright'])try{pw=require(m);break}catch(e){}
const [,,url,b,h,dpr,N,ziel,P,ts]=process.argv,T=(ts[0]=='@'?fs.readFileSync(ts.slice(1),'utf8').trim():ts).split(/[,\s]+/).map((s,i)=>{const [t,n]=s.split(':');return{t:+t,n:n||t}});
const args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle','--no-sandbox','--hide-scrollbars','--run-all-compositor-stages-before-draw','--disable-checker-imaging'];
fs.mkdirSync(ziel,{recursive:true});let naechst=0,fehler=0;
async function einer(k){const o={args};if(process.env.CHROME)o.executablePath=process.env.CHROME;const br=await pw.chromium.launch(o),p=await br.newPage({viewport:{width:+b,height:+h},deviceScaleFactor:+dpr});
 p.on('pageerror',e=>{console.log('FEHLER',e.message.slice(0,600));fehler++});p.on('console',m=>{const t=m.text();if(/error|FEHLER|WARN/i.test(t)&&!/404|GPU stall|GL Driver|favicon/.test(t))console.log('Konsole:',t.slice(0,900))});
 const t0=Date.now();await p.goto(url+(url.includes('?')?'&':'?')+'px='+Math.round(b*dpr)+'&py='+Math.round(h*dpr));await p.waitForFunction('window.fertig===true',null,{timeout:180000});if(!k)console.log('bereit nach',Date.now()-t0,'ms');
 while(naechst<T.length&&!fehler){const q=T[naechst++],a=Date.now();const d=await p.evaluate(async([t,N])=>{const r=await window.bild(t,N);return typeof r=='string'&&r.startsWith('data:')?r:''},[q.t,+N]);const f=path.join(ziel,q.n+'.jpg');
  if(d)fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));else await p.screenshot({path:f,type:'jpeg',quality:96});if(T.length<13||naechst%40==0)console.log(q.n,Date.now()-a,'ms')}await br.close()}
Promise.all(Array.from({length:Math.min(+P,T.length)},(_,k)=>einer(k))).then(()=>process.exit(fehler?1:0)).catch(e=>{console.log('ABBRUCH',e.message.slice(0,900));process.exit(1)});
