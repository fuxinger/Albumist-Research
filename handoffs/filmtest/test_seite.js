// Keine Netzwerkzugriffe. Der echte Seitencode läuft mit simulierten Medienereignissen.
const assert=require('node:assert/strict'), vm=require('node:vm');
const fs=require('node:fs'), {execFileSync}=require('node:child_process');
const code=fs.readFileSync('testseite.html','utf8').split('<script>')[1].split('</script>')[0];

function seite({bit=0,probe=false,speicher={},fehler=false}={}){
 let t=0,video,radio={value:'2'},obj={},events={},tasks=[],requests=[],timer=new Map(),seq=0;
 const el=id=>obj[id]??={hidden:true,value:'',removeAttribute(){},select(){this.markiert=true},
  replaceChildren(v){video=v}};
 const sections=['intro','ladenetz','kino','frage','fertig'].map(id=>Object.assign(el(id),{id}));
 const quer={matches:false,addEventListener:(k,fn)=>events.drehen=fn};
 const on=(k,fn)=>events[k]=fn;
 const klassen=new Set(),classList={add:k=>klassen.add(k),remove:k=>klassen.delete(k),toggle:(k,an)=>an?klassen.add(k):klassen.delete(k)};
 const doc={hidden:false,body:{classList},getElementById:el,querySelectorAll:s=>s==='section'?sections:[radio],
  querySelector:()=>radio,addEventListener:on,createElement(){return {
   paused:true,ended:false,videoWidth:180,playbackRate:1,
   set src(blob){this.url=blob;this.duration=blob.sek;this.played={length:1,start:()=>0,end:()=>blob.sek};
     tasks.push(()=>this.onloadedmetadata())},get src(){return this.url},
   async play(){if(this.sperre)throw Error('kein Start');this.paused=false;this.onplaying()},
   pause(){if(!this.paused){this.paused=true;this.onpause?.()}},
   ende(){this.ended=true;this.pause();this.onended()}
  }}};
 class XHR{
  open(m,url){assert.equal(m,'GET');requests.push(url);this.url=url}
  send(){tasks.push(()=>{
   this.status=fehler?404:200;this.response={size:500,sek:this.url==='film-x.mp4'?120:115};
   this.onprogress({lengthComputable:true,loaded:200,total:500});this.onload()
  })}
  abort(){}
 }
 const nav={};
 vm.runInNewContext(code,{document:doc,window:{scrollTo(){},addEventListener:on},performance:{now:()=>t},
  crypto:{getRandomValues:b=>{b[6]=bit;return b}},URL:{createObjectURL:x=>x,revokeObjectURL(){}},
  navigator:nav,matchMedia:()=>quer,location:{hash:probe?'#probe':''},
  sessionStorage:{getItem:k=>speicher[k]??null,setItem:(k,v)=>speicher[k]=v},
  setTimeout:(fn,delay)=>{timer.set(++seq,{fn,delay});return seq},clearTimeout:n=>timer.delete(n),
  XMLHttpRequest:XHR});
 return {el,events,doc,klassen,quer,nav,radio,speicher,film:()=>video,warte:ms=>t+=ms,
  async laden(){
   const p=el('laden').onclick();
   assert.deepEqual(requests,['film-x.mp4','film-y.mp4']);
   assert(el('start').hidden);
   timer.forEach(x=>{if(x.delay===10000)x.fn()});
   assert.match(el('netz').textContent,/langsam/);
   tasks.shift()();assert.equal(el('px').value,fehler ? 0.4 : 1);assert(el('start').hidden);
   while(tasks.length)tasks.shift()();
   await p;
   assert.equal(el('start').hidden,fehler);
   if(!fehler)el('start').onclick();
  },
  ende(){t+=video.duration*1000;video.ende()},
  antwort(){radio.onchange();el('warum').value='So schön!';el('ab').onclick();return el('text').value}
 };
}
function pruefen(text){
 const zeile=execFileSync('python3',['-c',
  'import auswerten,sys,json;print(json.dumps(auswerten.lesen(sys.argv[1],dict(X=120,Y=115))))',text]);
 return JSON.parse(zeile);
}
(async()=>{
 for(const bit of [0,1]){
  const s=seite({bit});await s.laden();
  assert(s.el('frage').hidden);
  for(const name of ['blur','visibilitychange','drehen']){
   s.warte(1000);s.doc.hidden=name==='visibilitychange';s.quer.matches=name==='drehen';
   assert(s.klassen.has('kino')&&s.klassen.has('spielt')); // Im Vollbild sind Titel und Abbruch beim Abspielen weg, in der Pause da
   s.events[name]();assert(s.film().paused);assert(!s.klassen.has('spielt'));s.warte(8000);
   s.doc.hidden=s.quer.matches=false;s.el('weiter').onclick();assert(!s.film().paused);
  }
  s.warte(s.film().duration*1000-3000);s.film().ende();assert(s.el('frage').hidden);assert(!s.klassen.has('spielt'));
  s.el('weiter').onclick();s.ende();assert(!s.el('frage').hidden);assert(!s.klassen.has('kino'));
  const a=s.antwort(),d=pruefen(a);
  assert.deepEqual([d[0],d[2],d[3],d[4]],['T',bit?'YX':'XY',2,'So schön!']);
  let gesendet,kopie;
  s.nav.share=async obj=>gesendet=obj.text;await s.el('teilen').onclick();assert.equal(gesendet,a);
  delete s.nav.share;s.nav.clipboard={writeText:async text=>kopie=text};
  await s.el('teilen').onclick();assert.equal(kopie,a);
  delete s.nav.clipboard;await s.el('teilen').onclick();assert(s.el('text').markiert);
  const neu=seite({speicher:s.speicher});assert.equal(neu.el('text').value,a);
 }
 const p=seite({probe:true});await p.laden();p.ende();p.el('ende').onclick();
 assert.equal(pruefen(p.el('text').value)[0],'P');
 const t=seite();await t.laden();t.warte(1000);t.events.blur();t.warte(150000);
 t.el('weiter').onclick();t.film().ende();assert.equal(pruefen(t.el('text').value)[3],0);
 const b=seite();await b.laden();b.events.blur();b.film().sperre=true;b.el('weiter').onclick();
 await Promise.resolve();assert.match(b.el('status').textContent,/Fortsetzen/);
 b.film().sperre=false;b.el('weiter').onclick();assert(!b.film().paused);
 b.film().onseeking();assert.equal(pruefen(b.el('text').value)[3],0);
 const f=seite({fehler:true});await f.laden();assert(!f.el('nochmal').hidden);
 console.log('Beide Folgen, Unterbrechungen, Wiederholung, Texttransport und Fehlerfälle geprüft.');
})().catch(e=>{console.error(e);process.exitCode=1});
