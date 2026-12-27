import * as B from './buch.js'; import {IC,leisten} from './ui.js';
const {T,mix,kl,sm,K,Q,num}=B,ph=document.getElementById('ph'),PI=Math.PI;
export const N=['kyoto','lissabon','island','kopenhagen','dolomiten','toskana'],R=await Promise.all(N.map(B.lade)),n=N.length;
const O={ueb:1.05,vorn:170,satt:num('satt',.90),landH:num('landH',1.12),tonS:.5,fotoL:.35};
B.sonne.intensity=num('sonne',6.0); B.S.environmentIntensity=num('umg',.2); B.himmel.intensity=num('himmel',.8);
export const D=R.map(r=>{const d=B.doppelseite(r,{...O,fx:r.d.fx,fy:r.d.fy}); B.bestuecke(d); B.zeig(d,false); return d});
export const RUHE={p:11,F:1400,sP:.5,yP:432,Y0:190,x:0,yA:0,zP:-405,blende:1,fokZ:0}; Object.assign(K,RUHE); B.merkeRuhe({y0:556,h:100});
// Titel, auf die Seite gedruckt
await document.fonts.load('600 15px Inter'); await document.fonts.ready;
const probe=document.createElement('div'); probe.className='ti'; probe.style.cssText='top:562px;visibility:hidden'; probe.innerHTML='<small>Hg<i style="display:inline-block"></i></small><h1>Hg<i style="display:inline-block"></i></h1>'; ph.append(probe); const g0=ph.getBoundingClientRect().top,[y1,y2]=[...probe.querySelectorAll('i')].map(e=>e.getBoundingClientRect().bottom-g0); probe.remove();
export function titel(d,klein,gross,f=['#5b4936','#1c130c'],px=48){const c=document.createElement('canvas'),s=4; c.width=402*s; c.height=100*s; const x=c.getContext('2d'); x.scale(s,s); x.translate(0,-556); x.font='600 15px Inter'; x.letterSpacing='-.27px'; x.fillStyle=f[0]; x.fillText(klein,20,y1); for(;;){x.font=`650 ${px}px Serif4`; x.letterSpacing=(-.022*px)+'px'; if(px<=34||x.measureText(gross).width<=252)break; px-=.5} x.fillStyle=f[1]; x.fillText(gross,20,y2); const t=new T.CanvasTexture(c); t.colorSpace=T.SRGBColorSpace; t.flipY=false; t.anisotropy=8; t.generateMipmaps=true; t.minFilter=T.LinearMipmapLinearFilter; d.gem.tiT.value=t; d.gem.tiA.value=1}
D.forEach((d,j)=>titel(d,(j==n-1?'Neueste Reise · ':'')+R[j].d.datum+(j==n-1?'':' · '+R[j].d.tage),R[j].d.name));
export const AB=B.abzuege(R.map(l=>({foto:l.foto,fx:l.d.fx})),{b:72,h:100,ab:90,z:582});
leisten(ph); ph.insertAdjacentHTML('beforeend',`<div class=fi style="top:577px">${IC.play}Film</div><div class=sheet><h2>Deine Welt</h2></div><div class=hier><b>Hier läuft dein Film</b></div><div class=fing></div>`);
const el=q=>ph.querySelector(q),$={fi:el('.fi'),tab:el('.tab'),sheet:el('.sheet'),liste:el('.liste'),gear:el('.gear'),st:el('.st'),hier:el('.hier'),fing:el('.fing')};
// ---------------- Ablauf ------------------------------------------------------
export const EV=[]; const ev=(j,t0,d,r,typ)=>EV.push({j,t0,d,r,typ});
ev(-1,.55,1.05,1,'deckel'); for(let j=0;j<n-1;j++)ev(j,.98+.15*j,.88,1,'riffel');          // aufschlagen bis zur neuesten Reise
ev(4,4.30,1.15,-1,'wisch'); ev(3,6.50,1.15,-1,'wisch');                                  // zwei Wischer zurueck
for(const [k,j] of [[0,2],[1,1],[2,0]])ev(j,8.80+.17*k,.80,-1,'riffel');                  // an den Abzuegen ziehen
for(const k of [0,1,2,3])ev(k,11.0+.15*k,.80,1,'riffel');                                 // und wieder vor bis Dolomiten
export const ZEIT={tipp:13.2,wolke:15.35,zurueck:16.75,ende:20.3};
const kurve=(x,a,b)=>x<=0?0:x>=1?1:x**a/(x**a+(1-x)**b);
export let HALT=Q.has('halt')?N.indexOf(Q.get('halt')):-9;
function blatt(j,t){ if(HALT>-9)return j<HALT?[PI,0]:[0,0]; if(j>=n-1)return[0,0]; let w=0,k=0; for(const e of EV)if(e.j===j&&t>=e.t0){const x=kl((t-e.t0)/e.d),y=e.typ=='wisch'?kurve(x,1.6,2.1):e.typ=='deckel'?kurve(x,1.9,1.9):kurve(x,1.6,1.7); w=e.r>0?PI*y:PI*(1-y); k=e.typ=='deckel'?0:e.r*.00125*Math.sin(PI*y)*(.55+.75*Math.cos(PI*y))} return[w,k]}
const offen=(j,t)=>kl((blatt(j-1,t)[0]-blatt(j,t)[0])/PI);
// Federn: Land springt beim Aufklappen hoch, sinkt vor dem Umblaettern gleich mit
const DT=1/240,M=Math.ceil(ZEIT.ende/DT)+2,AUF=N.map((_,j)=>{const a=new Float32Array(M); let x=0,v=0; for(let i=0;i<M;i++){const z=sm(.64,1,offen(j,i*DT)),ab=z<x-.02,w=ab?40:14.5,ze=ab?1:.46; v+=(w*w*(z-x)-2*ze*w*v)*DT; x+=v*DT; a[i]=Math.max(0,x)} return a}); const aufBei=(j,t)=>AUF[j][kl(Math.round(t/DT),0,M-1)];
const lage=(a,b,x,o={})=>{for(const k in a)K[k]=mix(a[k],b[k],x)};
export const START={p:54,F:1400,sP:.535,yP:452,Y0:190,x:312,yA:5,zP:-10,blende:3,fokZ:-10};
const ORT=4,p0=D[ORT].nadeln[0]; export const FLUG={p:19,F:1150,sP:1.62,yP:560,Y0:330,x:p0.x+38,yA:46,zP:p0.z+18,blende:3.2,fokZ:p0.z+40};
const hinein=t=>kurve((t-ZEIT.tipp-.12)/2.5,2.1,1.7),heraus=t=>kurve((t-ZEIT.zurueck)/2.2,1.8,2.2);
export const flug=t=>t<ZEIT.zurueck?hinein(t):1-heraus(t);
export function stelle(t){
 const e=kurve((t-.62)/2.0,1.9,2.3),f=t>ZEIT.tipp?flug(t):0; if(t<3)lage(START,RUHE,e); else lage(RUHE,FLUG,f); if(f>0&&f<1){K.sP=.5*(FLUG.sP/.5)**f}
 B.deckelBei(blatt(-1,t)[0]); B.blockLinks(sm(.55,.9,blatt(-1,t)[0]/PI));
 let pos=-1; for(let j=-1;j<n-1;j++)pos+=blatt(j,t)[0]/PI;
 D.forEach((d,j)=>{const [wL,kL]=blatt(j-1,t),[wR,kR]=blatt(j,t),o=(wL-wR)/PI,an=o>.012; B.zeig(d,an); if(!an)return; let a=aufBei(j,t); let boost=1; if(j==ORT&&t>ZEIT.tipp){const x=t<ZEIT.zurueck?B.feder((t-ZEIT.tipp-.10)*1.15):1-sm(ZEIT.zurueck+.9,ZEIT.zurueck+1.75,t); boost=1+.42*x} d.gem.auf.value=a; 
  const nick=o>.999?0:0; B.lege(d,wL,wR,kL,kR,{auf:a*boost,lehn:11+74*(1-o)**1.1+nick,glanz:mix(.35,1,sm(.55,.97,o))}); d.fotoU.falzS.value=.55*(1-sm(.9,1,o)); d.dinge.visible=a>.02; if(a>.02)B.stellDinge(d,()=>Math.min(1.15,a))});
 AB.position.x=t<3&&HALT<-1?mix(285,0,e):0; AB.stell(pos,n)}
// ---------------- Bedienung ---------------------------------------------------
const setz=(e,o,tr='')=>{e.style.opacity=o; e.style.transform=tr; e.style.visibility=o<=.002?'hidden':'visible'};
const FI=[[4.22,5.0,[122,520],[318,512]],[6.42,7.2,[122,520],[318,512]],[8.70,9.62,[150,742],[362,738]],[10.92,11.9,[300,738],[88,742]],[ZEIT.tipp-.16,ZEIT.tipp+.10,[334,603],[334,603]]];
export function seite(t){ const zu=ZEIT.zurueck,k=HALT>-9?1:Math.max(sm(2.35,2.8,t)*(1-sm(ZEIT.tipp+.10,ZEIT.tipp+.42,t)),sm(zu+1.75,zu+2.15,t)); let ruhig=1; D.forEach((d,j)=>{const o=offen(j,t); if(o>.5)ruhig=sm(.93,.995,o)}); if(HALT>-9)ruhig=1; else if(t<2.2)ruhig=0; const dr=t>ZEIT.tipp-.08&&t<ZEIT.tipp+.12?.95:1;
 setz($.fi,k*ruhig,`scale(${mix(.86,1,ruhig)*dr})`); setz($.tab,k,`translateY(${(1-k)*46}px)`); setz($.sheet,sm(0,.2,k),`translateY(${(1-k)*90}px)`); setz($.liste,k); setz($.gear,k); const w=HALT>-9?1:sm(1.35,1.75,t); $.st.style.color=`rgb(${[0,1,2].map(()=>Math.round(255*w)).join()})`;
 setz($.hier,sm(ZEIT.wolke+.55,ZEIT.wolke+.85,t)*(1-sm(zu-.05,zu+.25,t)));
 let fo=0,x=0,y=0,s=1; for(const [a,b,A,Z] of FI){const u=sm(a+.10,b-.08,t),o=sm(a-.12,a,t)*(1-sm(b,b+.16,t)); if(o>fo){fo=o; x=mix(A[0],Z[0],u); y=mix(A[1],Z[1],u); s=mix(1.35,1,sm(a-.12,a+.04,t))}} setz($.fing,fo,`translate(${x-24}px,${y-24}px) scale(${s})`);
 const wa=sm(ZEIT.wolke-.55,ZEIT.wolke+.45,t)*(1-sm(zu+.05,zu+1.0,t)); B.AUS.wolk=Q.has('ohneW')?0:wa; B.AUS.wz=.62*(t-ZEIT.wolke+1)+.2*Math.max(0,t-ZEIT.wolke+1)**2; B.AUS.wauf=sm(zu-.15,zu+.55,t); B.AUS.n=Math.round(t*60)%977}
window.film=(t,N=6,bl=1/60)=>{seite(t); B.rechne(N,i=>stelle(t+(N>1?(i+.5)/N*bl:0)))}; window.B=B; window.D=D; window.stelle=stelle; window.fertig=true;
