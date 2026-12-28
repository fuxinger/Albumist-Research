// „Der rote Faden“, zweite Fassung. Jedes Bild entsteht allein aus der Zeit t.
import * as B from '../kit2/buch.js'; import * as W from '../kit2/welt.js'; import * as G from '../kit2/dinge.js'; import {startseite} from '../kit2/start.js'; import {filmTasten} from '../kit2/rahmen.js';
import * as P from './pano.js'; import {faden,GLUT} from './faden.js';
const {T,FREI,mix,kl,sm}=B,V=(x,y,z)=>new T.Vector3(x,y,z),RAD=Math.PI/180; export const ENDE=30.0;
const SE=B.SW==375,STADT=B.Q.get('reise')=='lissabon',MX=B.SW/2,yF=SE?470:622,UEB=B.num('ueb',.72);
const R=await B.lade(STADT?'lissabon':'toskana',1),D=B.doppelseite(R,{ueb:1,vorn:128,fx:R.d.fx,fy:R.d.fy,satt:.95,landH:.95,tonS:.6,fotoL:0}); B.bestuecke(D); await W.umland(R,D); B.lege(D,Math.PI,0,0,0,{auf:1,lehn:11}); W.buchBei(Math.PI); W.weite(D,1); for(const p of D.foto)p.o.visible=false; D.gem.mist.value=0; D.gem.ueb.value=UEB;
// ---------- Stationen: jedes Foto an seinem Ort. b = Breite in Punkten, m = welche Stelle des Fotos in der Bildmitte steht, dreh = Blickrichtung (der nächste Ort liegt immer rechts) ----------
const TAKT=1.4795,R0=2.96, S0=B.num('s',.95),NEIG=B.num('neig',20);
const ST=STADT?[{n:'04',ort:0,dreh:172,b:620,m:.52,tag:1,uhr:'20:24',h:19.55,tonS:.45,landH:.80,satt:.62}]:[
 {n:'03',dreh:140,b:592,m:.610},{n:'08',dreh:125,b:624,m:.405},{n:'09',dreh:110,b:612,m:.668},{n:'16',dreh:95,b:388,m:.5},{n:'17',dreh:90,b:648,m:.350,neben:16},{n:'04',dreh:85,b:652,m:.5,kam:{mx:MX-24}},{n:'15',dreh:70,b:652,m:.672}];
if(SE)for(const q of ST)q.b*=.80; if(!STADT)for(const q of ST)Object.assign(q,{...W.BLICKE[q.n],...q}); ST.forEach((q,i)=>q.t=[2.78,6.02,9.36,12.32,15.28,18.24,21.20][i]);
const F={}; await Promise.all([...new Set(ST.map(q=>q.n))].map(async n=>{F[n]=await P.foto((STADT?'lissabon-':'toskana-')+n)})); for(const q of ST){q.f=F[q.n]; q.hoch=q.b*q.f.h/q.f.w}
const TITEL={f:F[STADT?'04':'09'],b:704,r:[-106,-26,704,528]}, NAD=D.nadeln, D0=STADT?172:140, NL=NAD.length-1;
const achse=d=>({r:[Math.cos(d*RAD),-Math.sin(d*RAD)],v:[-Math.sin(d*RAD),-Math.cos(d*RAD)]}), vonOrt=(p,d,r,v)=>{const a=achse(d); return{x:p.x+a.r[0]*r+a.v[0]*v,z:p.z+a.r[1]*r+a.v[1]*v}};
// ---------- Faden: weiche Linie durch alle sechs Orte in der Reihenfolge der Reise, liegt wie gespannt über dem Land ----------
const weg=R.d.weg.map(p=>V(p[0],0,p[1])),NP=460,LN=new T.CatmullRomCurve3(weg,false,'centripetal').getSpacedPoints(NP); LN.forEach(p=>{p.b=R.hoch(p.x,p.z)}); LN.forEach(p=>{p.h=p.b}); for(let z=0;z<160;z++)for(let i=1;i<NP;i++)LN[i].h=Math.max(LN[i].b,.5*(LN[i-1].h+LN[i+1].h)-.02);
const LL=[0]; for(let i=1;i<=NP;i++)LL.push(LL[i-1]+Math.hypot(LN[i].x-LN[i-1].x,LN[i].z-LN[i-1].z)); const LG=LL[NP], uOrt=NAD.map(p=>{let m=0,d=1e9; LN.forEach((q,i)=>{const e=Math.hypot(q.x-p.x,q.z-p.z); if(e<d){d=e;m=i}}); return m});
for(const q of ST){q.u=uOrt[q.ort]+(q.neben||0); const p=LN[Math.min(NP,q.u)]; q.p=q.neben?{x:p.x,z:p.z}:NAD[q.ort]}
const HO=(x,z)=>R.hoch(x,z);
// ---------- Kamera ----------
const kam=(p,o)=>W.sicht(p,{s:S0,neig:NEIG,yP:yF,mx:MX,dz:-80,F:1400,blende:.6,...o});
for(const q of ST){q.k=kam(q.p,{dreh:q.dreh,...(q.kam||{})}); q.yb=Math.min(...[-240,-120,0,120,240].map(a=>{const v=vonOrt({x:q.k.x,z:q.k.zP},q.dreh,a,0); return HO(v.x,v.z)}))*UEB-10}
const mitte=vonOrt({x:0,z:0},125,152,205), OBEN={mx:MX,p:B.num('oneig',31),F:1400,sP:.90,yP:SE?400:510,Y0:190,x:mitte.x,yA:0,zP:mitte.z,dreh:125,blende:.4}; const ybO=-4;
const KN=['mx','p','F','sP','yP','Y0','x','yA','zP','dreh','blende'],mischK=(a,b,x)=>{const o={}; for(const k of KN){const u=a[k]??0,w=b[k]??0; o[k]=k=='F'||k=='sP'?Math.exp(mix(Math.log(u),Math.log(w),x)):mix(u,w,x)} return o};
const zug=(t,a,b,p=2.0,q=2.7)=>{const x=(t-a)/(b-a); return x<=0?0:x>=1?1:x**p/(x**p+(1-x)**q)};
// Zugzeiten: Zug i bringt Station i. Vorlauf .92 s vor der Ruhe, weiches Einrasten
// Zuege mit dem Finger: greifen, 1:1 mitziehen bis zum Loslassen, dann zieht der Faden das Foto an seinen Platz
const ZUG=ST.map((q,i)=>i?[q.t-.76,q.t+.15]:[1.60,2.76]), HAND1=[null,[4.76,5.54,6.10],[8.10,8.84,9.42]], HOCH=[23.35,24.75], PASS=[26.94,28.40], STEMPEL=28.6; for(const i of[1,2])if(ZUG[i])ZUG[i]=[HAND1[i][0],HAND1[i][2]];
const herm=(x,a,b,h,u,w)=>{const x2=x*x,x3=x2*x; return(2*x3-3*x2+1)*a+(x3-2*x2+x)*h*u+(3*x2-2*x3)*b+(x3-x2)*h*w}, WEG0=244;
const zugI=(i,t)=>{const h=HAND1[i]; if(!h)return zug(t,...ZUG[i],2.0,2.4); const [a,m,e]=h; if(t<=a)return 0; if(t>=e)return 1; const sd=SDi(i),vr=1.02; return t<m?herm((t-a)/(m-a),0,sd,m-a,0,vr):herm((t-m)/(e-m),sd,1,e-m,vr,0)};
// der Punkt des Bildschirms (sx,sy) im Abstand dist von der Linse
const punkt=(sx,sy,dist)=>{const k=FREI,d=k.ziel.clone().sub(k.pos).normalize(),r=V(0,0,0).crossVectors(d,V(0,1,0)).normalize(),u=V(0,0,0).crossVectors(r,d),e=dist/k.F; return k.pos.clone().addScaledVector(d,dist).addScaledVector(r,(sx-B.SW/2+k.sx)*e).addScaledVector(u,(B.SH/2-sy+k.sy)*e)};
const wo=p=>{const k=FREI,d=k.ziel.clone().sub(k.pos).normalize(),r=V(0,0,0).crossVectors(d,V(0,1,0)).normalize(),u=V(0,0,0).crossVectors(r,d),q=p.clone().sub(k.pos),z=q.dot(d); return[B.SW/2-k.sx+q.dot(r)/z*k.F,B.SH/2+k.sy-q.dot(u)/z*k.F,z]};
// ---------- Zustand: an welcher Station, wie weit gezogen ----------
function zustand(t){let i=0; while(i<ST.length-1&&t>=ZUG[i+1][0])i++; if(t<ZUG[0][0])return{i:-1,s:0}; const s=zugI(i,t); return s>=1?{i,s:0}:{i:i-1,s}}
const ruhe=(q,t)=>{const x=Math.max(0,t-q.t+.4); return{...q.k,sP:q.k.sP*(1+.010*x)}};
const rect=(q,t,yb)=>{const x=Math.max(-.3,t-q.t),g=1+.0055*x,b=q.b*g,h=q.hoch*g; return[MX-q.m*b-2.2*x,yb-h,b,h]};
let WEITER=0; const HD=new T.Vector3();
// ---------- Fadenlage ----------
const FA=faden(760), ANF=vonOrt(NAD[0],D0,-245,-66), ANM=vonOrt(NAD[0],D0,-100,-34), END=vonOrt(NAD[NL],70,270,-120), ENM=vonOrt(NAD[NL],70,120,-40);
const GRIFF=STADT?[]:[{i:1,sx:318},{i:2,sx:316}]; // zwei Züge mit dem Finger
const glatt3=(L,n)=>new T.CatmullRomCurve3(L,false,'centripetal').getPoints(n-1), nS=70,nE=50;
const hU=(p,u,r=3)=>p.h*u+r, pV=(p,y)=>V(p.x,y,p.z);
for(const g of GRIFF){const z=ZUG[g.i][0]-.001,q=ST[g.i-1]; if(!q)continue; W.stelle(W.ausK(ruhe(q,z))); let m=0,d=1e9; for(let i=q.u+6;i<=NP;i++){const w=wo(V(LN[i].x,hU(LN[i],UEB),LN[i].z)); if(Math.abs(w[0]-g.sx)<d){d=Math.abs(w[0]-g.sx); m=i; g.w=w}} g.u=m; const a=rect(ST[g.i-1],z,0),b=rect(ST[g.i],z,0); g.L=a[0]+a[2]+LUECKE()-b[0]; g.los=HAND1[g.i][1]}
function LUECKE(){return 34}
function SDi(i){const g=GRIFF.find(g=>g.i==i); return WEG0/(g?.L||500)}
// Punkt unter dem Finger: auf dem Sehstrahl, knapp ueber dem Land
const ueberLand=(sx,sy,z0,hoch,ueb)=>{let z=z0+140,p; for(let i=0;i<160;i++){p=punkt(sx,sy,z); if(p.y>=HO(p.x,p.z)*ueb+hoch)break; z-=4} return p};
const fingerBei=(g,t)=>{const s=zugI(g.i,Math.min(t,g.los)),x=s*g.L/WEG0; return[g.w[0]-s*g.L,g.w[1]+74*Math.pow(kl(x),1.25)]};
function fadenPunkte(t,k,ueb){const lose=1-sm(23.0,24.1,t),q=[],p0=pV(NAD[0],hU(LN[0],ueb)),p5=pV(NAD[NL],hU(LN[NP],ueb)); // Anfang: vom Finger auf dem Knopf herunter, danach liegt das lose Ende links vorn
 const an=glatt3([V(ANF.x,54,ANF.z),V(ANM.x,HO(ANM.x,ANM.z)*ueb+12,ANM.z),p0],nS), f=t<2.6?kl((t-1.35)/.75):1; if(f<1){const d=wo(p0)[2],w=wo(p0),x=106,y=SE?330:420,kn=glatt3([punkt(x,y,d-20),punkt(mix(x,w[0],.10)-6,mix(y,w[1],.52),d-12),punkt(mix(x,w[0],.62)-10,mix(y,w[1],.90),d-4),p0],nS),e=f*f*(3-2*f); an.forEach((p,i)=>p.lerp(kn[i],1-e))}
 const en=glatt3([p5,V(ENM.x,HO(ENM.x,ENM.z)*ueb+12,ENM.z),V(END.x,60,END.z)],nE); const mi=LN.map(p=>V(p.x,hU(p,ueb),p.z));
 // von selbst: eine kleine Welle läuft voraus zum nächsten Ort
 for(let i=1;i<ST.length;i++){const s=zug(t,...ZUG[i],1.6,1.8); if(s<=0||s>=1)continue; const a=ST[i-1].u,b=ST[i].u,c=mix(a-14,b+10,s),h=(GRIFF.some(g=>g.i==i)?0:13)*Math.sin(Math.PI*s)**.7; mi.forEach((p,j)=>{const x=(j-c)/15; if(Math.abs(x)<3)p.y+=h*Math.exp(-x*x)})}
 for(const [z,h] of[[3.10,9],[3.68,12]]){const x=t-z; if(x>0&&x<.9){const a=ST[0].u,b=a+150; for(let j=a;j<b;j++)mi[j].y+=h*Math.sin(Math.PI*(j-a)/(b-a))*Math.exp(-4.2*x)*(.5-.5*Math.cos(x*31))*1.6}} // zupft von selbst
 HAND=null; for(const g of GRIFF){const t0=ZUG[g.i][0]-.2; if(!g.w||t<t0||t>g.los+1)continue; const b=mi[g.u].clone(); let dv; if(t<=g.los){const [x,y]=t<ZUG[g.i][0]?g.w:fingerBei(g,t); dv=ueberLand(x,y,g.w[2],mix(3,18,sm(0,.2,zugI(g.i,t))),ueb).sub(b); HAND=[x,y]} else{const z=t-g.los; dv=lasse(g).clone().multiplyScalar(1-sm(0,.17,z)); dv.y+=11*sm(.05,.16,z)*Math.exp(-5.5*z)*(.6+.4*Math.cos(33*z))}
  mi.forEach((p,j)=>{const x=Math.abs(LL[j]-LL[g.u])/(j<g.u?118:150); if(x<1.05){p.addScaledVector(dv,Math.max(0,1.035-Math.sqrt(x*x+.001225))); p.y=Math.max(p.y,HO(p.x,p.z)*ueb+3)}})}
 const alle=[...an.slice(0,-1),...mi,...en.slice(1)],n=alle.length; const loA=1-sm(8.0,9.4,t); let von=Math.round((nS-1)*(1-loA)),bis=n-Math.round((nE-1)*(1-lose)); if(t<1.8){const x=kl((t-.27)/1.33); bis=Math.round(n*(x*x*(3-2*x)*.35+x*.65))} return{P:alle.slice(von,Math.max(von,bis)),mi}}
let HAND=null; const LOS=new Map(); function lasse(g){if(!LOS.has(g)){const alt={...FREI,pos:FREI.pos.clone(),ziel:FREI.ziel.clone()}; const s=zugI(g.i,g.los),k=mischK(ruhe(ST[g.i-1],g.los),ruhe(ST[g.i],g.los),s); W.stelle(W.ausK(k)); const [x,y]=fingerBei(g,g.los); LOS.set(g,ueberLand(x,y,g.w[2],16,UEB).sub(V(LN[g.u].x,hU(LN[g.u],UEB),LN[g.u].z))); W.stelle(alt)} return LOS.get(g)}
// ---------- Knoten: ein kleiner Knoten für jedes Foto ----------
const KG=new T.TorusKnotGeometry(1,.46,56,7,2,3),KM=FA.material, KNO=ST.map(q=>{const o=new T.Mesh(KG,KM); o.castShadow=true; B.S.add(o); return o});
// ---------- Nadeln: eine je Ort, die des Fotos steht groesser ----------
D.dinge.visible=false; const nM=B.mach(new T.MeshStandardMaterial({color:0xd2331d,roughness:.26,envMapIntensity:1.2}),{laubAn:.2,ende:'outgoingLight+=diffuseColor.rgb*nacht*.40;'},'nkopf'),nS2=B.mach(new T.MeshStandardMaterial({color:0xe9e2d4,roughness:.35}),{laubAn:.2},'nstiel'),kG=new T.SphereGeometry(1,28,20),sG=new T.CylinderGeometry(.5,.5,1,10).translate(0,.5,0);
const NN=NAD.map(()=>{const k=new T.Mesh(kG,nM),s=new T.Mesh(sG,nS2); for(const o of[k,s]){o.castShadow=true; o.receiveShadow=true; B.S.add(o)} return{k,s}});
function nadel(i,w,g,ueb){const o=NN[i],p=NAD[i],y=HO(p.x,p.z)*ueb,e=V(p.x,y,p.z).distanceTo(FREI.pos)/FREI.F*g; o.k.visible=o.s.visible=g>.01; if(g<=.01)return; const h=mix(33,48,w)*e,q=mix(5.4,8.6,w)*e; o.s.position.set(p.x,y-2,p.z); o.s.scale.set(1.7*e,h+2,1.7*e); o.k.position.set(p.x,y+h+q*.6,p.z); o.k.scale.setScalar(q)}
// ---------- Pass ----------
const KARTE={...W.KARTE,mx:238,...(SE?{mx:212,sP:.80,yP:330,Y0:330}:{})}, PX=-166,PY=52,PZ=352,PASSK={mx:MX,p:63,F:1400,sP:SE?1.86:2.03,yP:SE?300:392,Y0:SE?300:392,x:PX,yA:PY,zP:PZ,dreh:0,blende:1.1};
const seite=(male)=>G.vonLeinwand(172,245,(x,w,h)=>{x.clearRect(0,0,w,h); x.strokeStyle='rgba(150,84,64,.42)'; x.lineWidth=.42; for(let i=0;i<34;i++){x.beginPath(); for(let a=0;a<=w;a+=2){const y=i*7.4+4+Math.sin(a/19+i*.55)*3.1+Math.sin(a/7.3-i*.3)*.8; a?x.lineTo(a,y):x.moveTo(a,y)} x.stroke()} male(x,w,h)},5);
const PA=await G.pass({rechts:seite(x=>{x.textAlign='center'; x.fillStyle='#33261d'; x.font='640 23px Serif4'; x.letterSpacing='-.3px'; x.fillText('Toskana',86,203); x.fillStyle='#5f4c3a'; x.font='600 8.6px Inter'; x.letterSpacing='0px'; x.fillText('9 Tage · 6 Orte · 172 km · 312 Fotos',86,220)})}); PA.position.set(PX-88,PY-1,PZ); PA.auf(Math.PI*.985); PA.visible=false;
// kraeftiger Stempel: gleiche Form wie der Kreis der App, staerkere Striche; der aeussere Ring ist genau der aufgerollte Faden
const kraft=(land,jahr,monat,farbe)=>G.vonLeinwand(128,128,x=>{x.strokeStyle=x.fillStyle=farbe; const un=(a,r)=>[64+Math.cos(a)*(r+.5*Math.sin(a*3+1)),64+Math.sin(a)*(r+.5*Math.cos(a*2.3))], kr=(r,w)=>{x.lineWidth=w; x.beginPath(); for(let i=0;i<=120;i++){const p=un(i/120*6.28319,r); i?x.lineTo(...p):x.moveTo(...p)} x.closePath(); x.stroke()}; kr(59.4,5.2); kr(43.2,1.9);
 const bogen=(t,g,sp,r,o)=>{x.font=`700 ${g}px Serif4`; x.textAlign='center'; const b=[...t].map(c=>x.measureText(c).width+sp),L=b.reduce((p,c)=>p+c,0); let q=-L/2; [...t].forEach((c,i)=>{const a=(o?-Math.PI/2:Math.PI/2)+(o?1:-1)*(q+b[i]/2)/r; q+=b[i]; x.save(); x.translate(64+r*Math.cos(a),64+r*Math.sin(a)); x.rotate(a+(o?1:-1)*Math.PI/2); x.fillText(c,0,0); x.restore()})}; bogen(land,12.8,2.4,46.6,1); bogen('★ ★ ★',10.5,2,56,0); x.textAlign='center'; x.font='700 29px Serif4'; x.fillText(jahr,64,72); x.font='700 12.5px Serif4'; x.letterSpacing='2px'; x.fillText(monat,65,89); x.letterSpacing='0px';
 x.globalCompositeOperation='destination-out'; let z=11; const zu=()=>(z=z*48271%2147483647)/2147483647; for(let i=0;i<1500;i++){x.globalAlpha=zu()*.42; x.beginPath(); x.arc(zu()*128,zu()*128,zu()*.7,0,7); x.fill()} x.globalCompositeOperation='source-over'; x.globalAlpha=1},7);
const GR=100,RING=V(60,1,-62),RR=59.4/128*GR,druck=(form,o,g,x,z,dr,d=1)=>{const [w,h]=G.STEMPEL[form],s=G.aufdruck(G.stempelBild(form,o),g,g*h/w,{druck:d}); PA.add(s); s.rotation.set(-Math.PI/2,0,dr); s.position.set(x,.8,z); return s};
const NEU=(()=>{const q=G.aufdruck(kraft('ITALIEN','2026','SEP','#a01c0e'),GR,GR,{druck:1}); PA.add(q); q.rotation.set(-Math.PI/2,0,.10); q.position.set(RING.x,.8,RING.z); return q})(), BLASS=druck('oval',{land:'KROATIEN',frage:'Warst du hier?',farbe:'#2f5a3c'},100,116,20,-.13,.80), ALT=druck('rechteck',{land:'PORTUGAL',ankunft:'',monat:'MAI',jahr:'2025',farbe:'#173f63'},62,138,-86,-.16,1);
const ring=q=>{const a=1.92-q; return PA.localToWorld(V(RING.x+Math.sin(a)*(RR+.7*Math.sin(q*.37)),RING.y+Math.min(2.2,q*.12),RING.z+Math.cos(a)*(RR+.7*Math.cos(q*.43))))};
const TIPP=B.num('tipp',0), FEST=druck('oval',{land:'KROATIEN',ankunft:'',monat:'JUL',jahr:'2024',farbe:'#1f5a3a'},100,BLASS.position.x,BLASS.position.z,-.13,1); FEST.visible=TIPP>=1; if(TIPP>=1)BLASS.visible=false;
let EW=null; function endFaden(t,ueb){if(!EW){PA.updateMatrixWorld(true); const c0=LN.map(p=>V(p.x,hU(p,W.KARTE.ueb),p.z)).reverse(),M=c0[c0.length-1]; const br=glatt3([M,V(-6,34,62),V(-46,34,114),V(-104,46,164),PA.localToWorld(V(RING.x+RR*.66,13,RING.z-RR-24)),PA.localToWorld(V(RING.x+RR*.93,5,RING.z-RR*.74)),ring(0)],150).slice(1); const c=[...c0,...br]; for(let a=.05;a<6.2832*2.25;a+=.05)c.push(ring(a)); const l=[0]; for(let i=1;i<c.length;i++)l.push(l[i-1]+c[i].distanceTo(c[i-1])); EW={c,l,L:l[l.length-1],l0:l[c0.length-1]}}
 const {c,l,L,l0}=EW,LR=RR*6.2832*2.1,ko=mix(l0,L,sm(PASS[0]-.02,28.44,t)),en=mix(0,L-LR,sm(PASS[0]+.2,28.585,t)); return c.filter((p,i)=>l[i]>=en&&l[i]<=ko)}
// ---------- Startseite, Tasten, Texte ----------
const st=startseite(),ta=filmTasten(document.body,{breite:B.SW,oben:SE?48:92}),na=W.namen(D,{px:16.5}),el=(c,h='')=>{const e=document.createElement('div'); e.className=c; e.innerHTML=h; document.body.append(e); return e};
const ver=el('ver'),tupf=el('tupf'),zieh=el('zieh','Zieh am Faden'); for(const q of ST)q.e=el('ort',`<b>${NAD[q.ort].n}</b><i>Tag ${q.tag} · ${q.uhr} Uhr</i>`);
const ende=el('ende','<div class=knopf><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 12.800V2.300M6.400 5.600L10 2.100l3.600 3.500"/><path d="M6.300 8.200H5.200c-.9 0-1.600.7-1.600 1.600v6.300c0 .9.7 1.600 1.600 1.600h9.600c.9 0 1.600-.7 1.600-1.600V9.800c0-.9-.7-1.600-1.600-1.600h-1.100"/></svg>Film verschicken</div><div class=klein>30 Sekunden, mit Musik</div>'); ende.style.top=(SE?520:704)+'px';
const mel=el('meld','Kroatien zählt jetzt mit · <b>Rückgängig</b>'); if(SE){document.body.classList.add('se'); document.querySelector('.isl')?.remove()}
{const h=st.ph.querySelector('.hsch'); h.style.height='874px'; h.style.background='linear-gradient(rgba(12,8,5,.10),rgba(12,8,5,0) 9%,rgba(12,8,5,0) 23%,rgba(12,8,5,.30) 36%,rgba(12,8,5,.50) 57%,rgba(12,8,5,.50))'} // ohne Kante, wenn das Blatt faellt
// ---------- ein Bild ----------
const AB=B.num('ab',0),abend=()=>{W.stunde(AB==1?19.9:20.2); const s=B.sonne,h=B.himmel; s.color.setRGB(...(AB==1?[1,.60,.36]:AB==2?[.95,.50,.46]:[1,.52,.36])); s.intensity=[3.9,6.5,2.8][AB]; h.color.setRGB(.34,.46,1.); h.intensity=[.92,.8,.85][AB]; B.S.environmentIntensity=.05; const e=[13,10,16][AB]*RAD,a=[292,282,300][AB]*RAD; B.LI.r=[Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e)]; B.UN.nacht.value=[.70,.40,.9][AB]; B.AUS.bel=1.15};
function stelle(t,tm=t){const z=zustand(t),A=z.i<0?null:ST[z.i],N2=ST[z.i+1],s=z.s; const ho=zug(t,...HOCH,2.1,2.3),pa=zug(t,...PASS,2.0,2.2); let k=A?ruhe(A,t):{...OBEN,x:OBEN.x}, yb=A?A.yb:ybO; if(s>0){k=mischK(k,ruhe(N2,t),s); yb=mix(yb,N2.yb,s)}
 if(ho>0)k=mischK(k,KARTE,ho); if(pa>0)k=mischK(k,PASSK,pa); const ueb=mix(UEB,W.KARTE.ueb,ho); D.gem.ueb.value=ueb; const stoss=t>=STEMPEL?3.2*Math.exp(-(t-STEMPEL)*13)*Math.cos((t-STEMPEL)*46):0; const f=W.ausK(k); f.sy+=stoss; W.stelle(f);
 // Licht nach der Uhrzeit des Fotos, wechselt mit dem Zug
 const hA=A?A.h:17.67,hB=s>0?N2.h:hA; W.lichtMix(()=>W.stunde(hA),()=>W.stunde(hB),s); if(ho>0)W.lichtMix(()=>W.stunde(19.3),abend,ho); B.UN.dunstS.value=0; W.dom.visible=false;
 const nz=A&&N2&&N2.tag>A.tag?(z.i<2?.85:B.num('nb',.72))*Math.sin(Math.PI*kl(s))**1.4:0; P.PU.nacht.value=nz; if(nz>0){B.sonne.intensity*=1-(z.i<2?.80:.62)*nz; B.himmel.intensity*=1+.2*nz; B.himmel.color.lerp(new T.Color(.30,.42,1),nz*.8); B.UN.nacht.value=Math.max(B.UN.nacht.value,nz)}
 const fa=A?A.f:TITEL.f, a=A||W.BLICKE['09'],b=N2||a; for(const n of['tonS','landH','satt'])D.gem[n].value=mix(a[n],b[n],s); W.ton(D,s>0?[[fa,1-s],[N2.f,s]]:[[fa,1]]);
 if(ho>0){D.gem.landH.value=mix(D.gem.landH.value,.95,ho); D.gem.tonS.value=mix(D.gem.tonS.value,.45,ho)}
 if(pa>0){W.lichtMix(abend,()=>{abend(); B.sonne.color.setRGB(1,.80,.58); B.sonne.intensity=7.4; B.S.environmentIntensity=.16; B.himmel.intensity=1.5; B.himmel.color.setRGB(.42,.54,1); B.LI.r=[-1,.95,.10]; B.AUS.bel=1},pa); B.AUS.vig=.62*pa; D.gem.landH.value=mix(.95,.27,pa); B.UN.lichter.value=mix(2.6,1.2,pa); B.UN.dunstS.value=0}else{B.UN.lichter.value=2.6; B.AUS.vig=0}
 // Fotowand
 const d=k.dreh*RAD,ruck=ho*620; P.wand.visible=ho<.985; P.wand.position.set(k.x+(-Math.sin(d))*ruck,-70,k.zP-Math.cos(d)*ruck); P.wand.rotation.set(-.314,d,0); const fuss=wo(V(k.x-Math.sin(d)*ruck,yb,k.zP-Math.cos(d)*ruck))[1]+5; P.PU.hell.value=mix(1,.55,ho); P.loese(1-sm(.22,.74,ho),ho>0?mix(4,430,sm(.03,.50,ho)):0,fuss);
 const rA=A?rect(A,t,fuss):[TITEL.r[0],fuss-TITEL.r[3]+(t<.3?0:0),TITEL.r[2],TITEL.r[3]]; let Li=[]; const PK=.055;
 if(s>0&&ho<=0){const rB=rect(N2,t,fuss),H=64; let li,re,L,nx; if(!A){L=rB[0]+rB[2]+LUECKE()-rA[0]; rB[0]-=(1-s)*L; rA[0]+=s*L; li={f:N2.f,r:rB,par:drift(N2,t)-kl((1-s)*L*PK,-26,26)}; re={f:fa,r:rA,par:kl(s*L*PK,-26,26)}; nx=rB[0]+rB[2]+LUECKE()/2; nx=mix(mix(-1.9*H,nx,sm(0,.25,s)),B.SW+1.9*H,sm(.75,1,s))}
  else{L=rA[0]+rA[2]+LUECKE()-rB[0]; const o=drift(A,t),p=drift(N2,t); rA[0]-=s*L; rB[0]+=(1-s)*L; li={f:fa,r:rA,par:o-kl(s*L*PK,-26,26)}; re={f:N2.f,r:rB,par:p+kl((1-s)*L*PK,-26,26)}; nx=rA[0]+rA[2]+LUECKE()/2; nx=mix(mix(B.SW+1.9*H,nx,sm(0,.25,s)),-1.9*H,sm(.75,1,s))}
  P.setz(li,re,nx,sm(0,.10,s)*(1-sm(.90,1,s)),H); Li=[{...li,w:.9},{...re,w:.9}]}
 else{const e={f:fa,r:rA,par:A?drift(A,t):0}; P.setz(e); Li=[{...e,w:.9*(1-sm(.42,.86,ho))}]}
 P.dunst({...k,x:P.wand.position.x,zP:P.wand.position.z},ho>0?Li.map(q=>({...q,hell:mix(1,.55,ho)})):Li,mix(210,420,sm(0,.5,ho)));
 const v=achse(k.dreh); B.LI.gr=pa>0?mix(1100,330,pa):1100; const so=mix(330,60,Math.max(ho,pa)); B.LI.mx=k.x-v.v[0]*so; B.LI.mz=k.zP-v.v[1]*so;
 // Faden, Knoten, Nadeln
 const dick=B.num('dick',7)*mix(1,.92,ho)*mix(1,1.25,pa); GLUT.value=.14+.75*sm(.3,1,ho)*(1-sm(0,.6,pa)); let F1; const tE=PASS[0]-.02; if(tm<tE)F1=fadenPunkte(tm,k,ueb); const Q=tm<tE?F1.P:endFaden(tm,ueb); FA.visible=t>.27&&t<STEMPEL+.01&&Q.length>2; if(FA.visible)FA.lege(Q,p=>p.distanceTo(FREI.pos)*dick/2800);
 KNO.forEach((o,i)=>{const q=ST[i],p=F1&&F1.mi[q.u],da=t>.27&&F1&&Q.length>nS+q.u; o.visible=!!da; if(!da)return; const w=i==z.i?1-s:i==z.i+1?s:0,r=p.distanceTo(FREI.pos)*dick/2800; o.position.set(p.x,p.y+r*.2,p.z); o.rotation.set(.5,i*1.3+q.dreh*RAD,.25); o.scale.setScalar(r*mix(1.15,1.65,w)*(1-.35*ho))});
 const akt=A?A.ort:-1,nae=N2?.ort; for(let q=0;q<NAD.length;q++){const w=Math.max(q==akt?1-(nae==akt?0:s):0,q==nae?s:0)*(1-ho),an=t<1.8?sm(uOrt[q]+nS-40,uOrt[q]+nS+20,Q.length):1; nadel(q,w,an*mix(1,.92,ho),ueb)}
 PA.visible=pa>.004; if(PA.visible){PA.position.y=mix(-70,PY-1,sm(0,.5,pa)); PA.updateMatrixWorld(true)} NEU.visible=t>=STEMPEL}
const PAR=B.num('par',0),drift=(q,t)=>PAR||-3.2*(t-q.t-1.0);
function oben(t){st.stelle(1-sm(.34,1.12,t)); st.druck(sm(.06,.20,t)*(1-sm(.30,.46,t))); ta.stelle(sm(.75,1.15,t));
 let v=0; ST.forEach((q,i)=>{const e=q.t,a=sm(e-.42,e+.05,t),w=ZUG[i+1]?ZUG[i+1][0]:HOCH[0],b=sm(w+.06,w+.36,t),o=a*(1-b); q.e.style.opacity=o; q.e.style.transform=`translateX(${((1-a)*(i?26:-26)-b*26).toFixed(1)}px)`; v=Math.max(v,o)}); ver.style.opacity=sm(1.7,2.7,t)*(1-sm(23.1,24.2,t));
 zieh.style.opacity=sm(2.95,3.3,t)*(1-sm(4.62,4.9,t)); zieh.style.transform=`translateX(${(-9*Math.max(0,Math.sin((t-3.10)*5.4))*sm(3.05,3.2,t)*(1-sm(4.2,4.4,t))).toFixed(1)}px)`;
 let f=null,o=0,sk=1; for(const g of GRIFF){if(!g.w)continue; const t0=ZUG[g.i][0]; if(t>t0-.55&&t<g.los+.45){const an=sm(t0-.5,t0-.2,t),ab=sm(g.los,g.los+.26,t); f=t<t0?[g.w[0]+16*(1-an),g.w[1]+20*(1-an)]:fingerBei(g,t); if(ab>0){f=[f[0]-46*ab,f[1]+10*ab]} o=an*(1-ab); sk=mix(1.3,1,an)+.3*ab}} tupf.style.opacity=o; if(f)tupf.style.transform=`translate(${(f[0]-23).toFixed(1)}px,${(f[1]-23).toFixed(1)}px) scale(${sk.toFixed(3)})`;
 na.stelle(t>=23.6&&t<27.25?sm(23.95,24.85,t)*(1-sm(26.92,27.2,t)):0); const e=sm(28.62,29.05,t); ende.style.opacity=e; ende.style.transform=`translateY(${(16*(1-e)).toFixed(1)}px)`; mel.style.opacity=TIPP>=1?e:0;
 if(TIPP>0&&t>29){const w=wo(PA.localToWorld(V(BLASS.position.x+(TIPP>=1?34:10),1,BLASS.position.z+(TIPP>=1?26:8)))); tupf.style.opacity=TIPP>=1?0:1; tupf.style.transform=`translate(${(w[0]-23).toFixed(1)}px,${(w[1]-23).toFixed(1)}px)`}}
window.bild=(t,N=1)=>{B.rechne(N,i=>stelle(t+(N>1?((i+.5)/N-.5)/100:0),t)); stelle(t); oben(t)}; window.S2={B,W,D,ST,GRIFF,ZUG,wo,LN}; window.fertig=true;
