// Lokaler Zustands- und Ereignistest. Kein Decoder oder Browser.
const assert=require('node:assert/strict'), vm=require('node:vm');
const html=require('node:fs').readFileSync('testseite.html','utf8');
const code=html.split('<script>')[1].split('</script>')[0];
let t=0, film, radio={value:'2'}, obj={};
const element=id=>obj[id]??={files:[{}],value:'',replaceChildren(v){film=v}};
const sections=['ein','intro','kino','frage','fertig'].map(id=>Object.assign(element(id),{id}));
const document={getElementById:element,querySelectorAll:s=>s==='section'?sections:[radio],
 querySelector:()=>radio,addEventListener(){},createElement(){return {
 set src(x){queueMicrotask(()=>this.oncanplay())},duration:1.6,
 played:{length:1,start:()=>0,end:()=>1.6},
 async play(){this.paused=false;this.onplaying()},pause(){this.paused=true;this.onpause()}
 }}};
vm.runInNewContext(code,{document,window:{scrollTo(){}},performance:{now:()=>t},
 crypto:require('node:crypto').webcrypto,Blob,URL:{createObjectURL:()=>'',revokeObjectURL(){}},
 setTimeout,clearTimeout});
(async()=>{
 for(const los of ['12345678','11111111','00000000','ffffffff']){
  element('los').value=los;await obj.bereit.onclick();obj.start.onclick();
  assert(obj.frage.hidden);
  if(los==='00000000')obj.ende.onclick();
  else{
   t+=los==='ffffffff'?500:1600;film.pause();film.onended();assert(obj.frage.hidden);
   if(los!=='ffffffff'){
    obj.weiter.onclick();t+=800;obj.weiter.onclick();t+=3000;obj.weiter.onclick();
    t+=800;film.pause();film.onended();assert(!obj.frage.hidden);
    radio.onchange();obj.ab.onclick();
   }
  }
  const r=JSON.parse(element('text').value);
  assert.equal(r.folge,parseInt(los,16)%2?'YX':'XY');
  assert.equal(r.wahl,['00000000','ffffffff'].includes(los)?null:2);
  if(r.wahl)assert.equal(r.filme[1].zeit,1.6);
  obj.neu.onclick();
 }
 console.log('Vier Abläufe korrekt');
})()
