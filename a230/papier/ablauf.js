// Zeitplan des Stücks: Kamera, Falten, Licht, Pass. Jedes Bild entsteht allein aus t.
import {dom,scheinStell,tiefe,grasStell,nebelZug,nebelBau,B,W,G,N,LP,T,S,V,FREI,mix,kl,sm,feder,D,K,NT,F,TAFEL,TAKT,EINSATZ,tafeln,passbild,leg3,legeKette,rahmen,vor,boden,lichtBei,setzLicht,NAH,FEN,R,Q} from './stueck.js'; import {passSeite,stempelGeraet} from './pass.js'; import {oberflaeche,schicken} from './rand.js';
export const DAUER=29.7; const VS=2*TAKT,PI=Math.PI, w01=(a,b,t)=>kl((t-a)/(b-a)), lerpV=(a,b,x)=>a.clone().lerp(b,x), ui=oberflaeche(document.getElementById('ph')),sch=schicken(document.getElementById('ph'));
// Titel der Startseite: auf das Papier gedruckt
Object.assign(B.K,W.RUHE); B.merkeRuhe({y0:566,h:96}); D.gem.tiT.value=G.vonLeinwand(402,96,x=>{x.clearRect(0,0,402,96); x.fillStyle='#2b2119'; x.font='650 46px Serif4'; x.letterSpacing='-1px'; x.fillText('Toskana',20,46); x.letterSpacing='0px'; x.font='600 15.5px Serif4'; x.fillStyle='#655443'; x.fillText('September 2026 · 9 Tage',21,70)},4); D.gem.tiA.value=1;
// ---------- Feste Maße im Film (sanfte Hügel) ----------
D.gem.ueb.value=.62; D.gem.vorn.value=470; W.glatt(D,1); nebelBau(rahmen(2)); const zuL=K.lage(Array(NT).fill(0),true),pA=zuL.V[0],pB=zuL.V[1]; const li=pA.x<pB.x?pA:pB,re=pA.x<pB.x?pB:pA; const PK={li:V(li.x,boden(li.x,li.z)-2,li.z),re:V(re.x,boden(re.x,re.z)-2,re.z)}; PK.dx=PK.re.clone().sub(PK.li).setY(0).normalize(); PK.m=PK.li.clone().add(PK.re).multiplyScalar(.5).add(V(0,TAFEL.H/2,0)); PK.gier=Math.atan2(-PK.dx.z,PK.dx.x);
const endL=K.lage(Array(NT).fill(0),false),eA=endL.V[NT-1],eB=endL.V[NT]; const PE={m:V((eA.x+eB.x)/2,boden((eA.x+eB.x)/2,(eA.z+eB.z)/2)-2+TAFEL.H/2,(eA.z+eB.z)/2),dx:V(eB.x-eA.x,0,eB.z-eA.z).normalize()};
const PASS={x:58,z:712,y:-26.6,gier:.06}; const passM=new T.Matrix4();
// ---------- Kamera ----------
const ruhe=W.ausK(W.RUHE); const h2=(u,d,h)=>vor(2,d,u,h,[u*.25,3]),h4=(u,d,h)=>vor(4,d,u,h,[u*.2,4]),h8=(u,d,h)=>vor(8,d,u,h,[u*.25,3]),h10=(u,d,h)=>vor(10,d,u,h,[u*.2,3]);
const KAM=W.bahn([
 {t:2.93,pos:V(74,74,118),ziel:PK.m.clone().add(V(-6,-2,0)),F:560,blende:1.2,halt:true},
 {t:4.1,pos:V(-42,112,164),ziel:V(52,46,-52),F:560,blende:1.1},
 {t:5.2,pos:V(-150,144,78),ziel:V(14,44,-144),F:600,blende:1.1},
 {t:5.95,pos:V(-158,132,64),ziel:V(10,47,-140),F:600,blende:1.1},
 {t:7.6,...h2(-40,138,-8),F:600,blende:1.3},{t:9.5,...h2(4,114,-10),F:620,blende:1.3},
 {t:11.25,...h4(-74,138,-12),F:600,blende:1.2},{t:13.25,...h4(-62,120,-4),F:620,blende:1.2},
 {t:15.0,pos:V(-150,64,-84),ziel:V(-34,52,-172),F:590,blende:1.2},
 {t:16.6,...h8(6,142,-2),F:600,blende:1.3},{t:18.3,...h8(-22,124,-4),F:620,blende:1.3},
 {t:19.5,...h10(-2,146,-3),F:600,blende:1.3},
 {t:21.0,pos:V(-186,226,-112),ziel:V(-4,28,-214),F:590,blende:.45},
 {t:22.2,pos:V(-150,440,210),ziel:V(4,2,-150),F:620,blende:.45},
 {t:23.4,pos:V(20,740,1040),ziel:V(36,-10,200),F:710,blende:1},
 {t:21.75+VS,pos:V(PASS.x+58,468,PASS.z+206),ziel:V(PASS.x+80,-20,PASS.z+2),F:900,blende:2,halt:true},
 {t:23.45+VS,pos:V(PASS.x+66,446,PASS.z+186),ziel:V(PASS.x+80,-20,PASS.z-1),F:900,blende:2,halt:true}]);
// Häuser dicht vor der Linse weglassen
{const li=[]; for(let t=3;t<20;t+=.15){const k=KAM(t); li.push([k.pos.x,k.pos.z,k.pos.y])} for(const s of D.stuecke)for(const q of s.liste)if(q.typ===undefined&&q.t!==undefined&&li.some(k=>Math.hypot(k[0]-q.x,k[1]-q.z)<(k[2]>90?46:72)))q.weg=1; for(const s of D.stuecke)for(const q of s.liste)if(q.typ!==undefined&&li.some(k=>k[2]<90&&Math.hypot(k[0]-q.x,k[1]-q.z)<15))q.weg=1}
{const l2=[]; for(let t=7.3;t<10.1;t+=.2){const k=KAM(t); l2.push([k.pos.x,k.pos.z])} for(const s of D.stuecke)for(const q of s.liste)if(q.typ!==undefined&&l2.some(k=>Math.hypot(k[0]-q.x,k[1]-q.z)<74))q.weg=1}   // vor Montalcino keine Bäume dicht vor der Linse
const kugel=k=>{const d=k.pos.clone().sub(k.ziel),l=d.length(); return{z:k.ziel,l,g:Math.atan2(d.x,d.z),n:Math.asin(d.y/l),F:k.F,sy:k.sy||0,b:k.blende||0}},zwischen=(a,b,x,xz=x)=>{const l=Math.exp(mix(Math.log(a.l),Math.log(b.l),x)),g=mix(a.g,b.g,x),n=mix(a.n,b.n,x),z=lerpV(a.z,b.z,xz); return{pos:z.clone().add(V(Math.sin(g)*Math.cos(n)*l,Math.sin(n)*l,Math.cos(g)*Math.cos(n)*l)),ziel:z,F:Math.exp(mix(Math.log(a.F),Math.log(b.F),x)),sy:mix(a.sy,b.sy,x),blende:mix(a.b,b.b,x),roll:0}};
const kR=kugel({...ruhe,ziel:ruhe.pos.clone().add(ruhe.ziel.clone().sub(ruhe.pos))}),kP=kugel(KAM(2.93)),TE=23.45+VS,TR=28.95,kE=kugel(KAM(TE)); const weich=(a,b,t)=>{const x=w01(a,b,t); return x*x*x*(x*(6*x-15)+10)};
function kamera(t){if(t<=.42||t>=TR)return ruhe; if(t<2.93){const x=mix(sm(.42,2.93,t),weich(.42,2.93,t),.35); return zwischen(kR,kP,x,Math.pow(x,.72))} if(t<=TE)return KAM(t); const x=mix(sm(TE,TR,t),weich(TE,TR,t),.35); return zwischen(kE,kR,x,Math.pow(x,.8))}
// ---------- Das große Foto faltet sich ----------
const kopf0=LP.kopf('Montepulciano','17:32'),fb=LP.faltblatt(1240,930,9,{f:F['09'],s:D.fotoU.fS.value},[{seite:'l',f:F['11'],fy:.6},{seite:'o',f:F['15'],fx:.8},{seite:'r',f:F['16'],fy:.3},{seite:'o',f:F['07'],fx:.6},{seite:'l',f:F['03'],fx:.62,tafel:kopf0}]);
const FALT=[.42,1.04,1.54,1.99,2.38,2.74],eas=x=>.30*x+.70*x*x*(3-2*x); export {FALT};
const mitteR=fb.st.map(q=>[q.r[0]+q.r[2]/2,q.r[1]+q.r[3]/2]),s1=TAFEL.W/fb.st[5].r[2],q0=new T.Quaternion().setFromAxisAngle(V(1,0,0),-11*PI/180),q1=new T.Quaternion().setFromAxisAngle(V(0,1,0),PK.gier); const cw0=V(0,-6,-405).add(V(0,mitteR[0][1],0).applyQuaternion(q0));
// Das Blatt bleibt beim Falten gross in der Bildmitte, während das Land darunter heranwächst: Lage als Bildpunkt, Tiefe und Punkte je Einheit
const achsen=k=>{const f=k.ziel.clone().sub(k.pos).normalize(),r=V(0,0,0).crossVectors(f,V(0,1,0)).normalize(),u=V(0,0,0).crossVectors(r,f); return{f,r,u}},projiz=(k,p)=>{const {f,r,u}=achsen(k),d=p.clone().sub(k.pos),t=d.dot(f); return[201+d.dot(r)/t*k.F,437+(k.sy||0)-d.dot(u)/t*k.F,t]};
const [ax0,ay0,at0]=projiz(kamera(.42),cw0),[ax1,ay1,at1]=projiz(kamera(2.93),PK.m),zp1=s1*560/at1; const reihe=(ks,t)=>{let i=0; while(i<ks.length-2&&t>ks[i+1][0])i++; const a=ks[i],b=ks[i+1],h=b[0]-a[0],x=kl((t-a[0])/h),v=j=>j<=0||j>=ks.length-1?0:((ks[j][1]-ks[j-1][1])/(ks[j][0]-ks[j-1][0])*(ks[j+1][0]-ks[j][0])+(ks[j+1][1]-ks[j][1])/(ks[j+1][0]-ks[j][0])*(ks[j][0]-ks[j-1][0]))/(ks[j+1][0]-ks[j-1][0]),x2=x*x,x3=x2*x; return (2*x3-3*x2+1)*a[1]+(x3-2*x2+x)*h*v(i)+(3*x2-2*x3)*b[1]+(x3-x2)*h*v(i+1)};
function FALTBILD(t){const k=kamera(t),{f,r,u}=achsen(k); const x=reihe([[.42,ax0],[1.04,196],[1.54,200],[1.99,204],[2.38,206],[2.74,mix(204,ax1,.8)],[2.93,ax1]],t),y=reihe([[.42,ay0],[1.04,ay0+34],[1.54,318],[1.99,352],[2.38,376],[2.74,mix(384,ay1,.8)],[2.93,ay1]],t),zp=Math.exp(reihe([[.42,Math.log(.5)],[1.04,Math.log(.525)],[1.54,Math.log(.60)],[1.99,Math.log(.84)],[2.38,Math.log(1.08)],[2.74,Math.log(zp1*1.02)],[2.93,Math.log(zp1)]],t)); const l=k.pos.distanceTo(k.ziel),d=mix(mix(at0,l*.80,sm(.6,1.5,t)),at1,sm(2.2,2.93,t)); return{c:k.pos.clone().addScaledVector(f,d).addScaledVector(r,(x-201)/k.F*d).addScaledVector(u,(437+(k.sy||0)-y)/k.F*d),s:zp*d/k.F}}
function falten(t){let k=0; while(k<5&&t>=FALT[k+1])k++; const x=k<5?w01(FALT[k],FALT[k+1],t):0,e=eas(x); fb.stell(k,PI*e,[1.0,.85,.7,.6,.55,0][k]*Math.sin(PI*x)); const a=mitteR[k],b=mitteR[Math.min(5,k+1)],cx=mix(a[0],b[0],e),cy=mix(a[1],b[1],e); const f=sm(.42,2.80,t),g=mix(f,Math.pow(f,1.5),.6); const s=Math.exp(mix(0,Math.log(s1),sm(.8,2.80,t))); const O=FALTBILD(t),c=O.c,sk=O.s; const q=q0.clone().slerp(q1,sm(.9,2.8,t)); fb.scale.setScalar(sk); fb.quaternion.copy(q); fb.position.copy(c).sub(V(cx,cy,0).multiplyScalar(sk).applyQuaternion(q)); fb.setSelb(mix(1,.60,sm(.6,2.7,t)))}
// ---------- Kette ----------
const oeff=x=>x<=0?0:1-Math.exp(-7.6*x)*Math.cos(6.6*x),ZU=i=>18.12+VS+2.02*(1-Math.pow(1-i/(NT-1),1.65)); export {ZU};
const offen=t=>tafeln.map((_,i)=>t<20?oeff(t-EINSATZ-i*TAKT/8):1-Math.pow(sm(ZU(i),ZU(i)+.36,t),.9));
// ---------- Pass, Stempel ----------
const seiteR=passSeite({nr:7,name:'Toskana',zeit:'September 2026',tage:'9',orte:'6',fotos:'312',km:'172',seite:''}),seiteL=passSeite({nr:6,name:'Lissabon',zeit:'Mai 2025',tage:'5',orte:'4',fotos:'184',seite:''}); const pass=await G.pass({links:seiteL,rechts:seiteR}); pass.scale.set(1,1,1);
const [PW,PH]=pass.gr; const auf=(tx,b,h,elt)=>{const o=G.aufdruck(tx,b,h); S.remove(o); elt.add(o); o.rotation.x=-PI/2; return o}; const FO={x:2+12+32,z:-PH/2+2.5+32+48}; // Mitte des Passbilds auf der rechten Seite
const stT=G.stempelBild('oval',{land:'ITALIEN',monat:'SEP',jahr:'2026',farbe:'#9a1f16'}),SZ=[100,69.3],SP={x:FO.x+42,z:FO.z-30,r:.17}; const ab1=auf(stT,SZ[0],SZ[1],pass); ab1.rotation.set(-PI/2,0,SP.r); ab1.position.set(SP.x,.35,SP.z);
const ab2T=G.vonLeinwand(TAFEL.W,TAFEL.H,(x,w,h)=>{x.clearRect(0,0,w,h); x.translate(w/2+(SP.x-FO.x),h/2+(SP.z-FO.z)); x.rotate(-SP.r); x.drawImage(stT.image,-SZ[0]/2,-SZ[1]/2,SZ[0],SZ[1])},8),ab2=auf(ab2T,TAFEL.W,TAFEL.H,pass);
// linke Seite: Lissabon steckt schon da, abgestempelt (auf dem Deckel, darum im Raum des Deckels)
const DICK=.5,HO=NT*DICK+.4; {const lb=LP.tafel(F.l7,{fx:.32,oben:3.1,unten:3.1}); S.remove(lb); pass.klapp.add(lb); pass.lb=lb; lb.uni.selb.value=.45}
const sL=G.stempelBild('kreis',{land:'PORTUGAL',monat:'MAI',jahr:'2025',farbe:'#2c4a86'}); const abL=auf(sL,62,62,pass.klapp),abL2=auf(G.vonLeinwand(TAFEL.W,TAFEL.H,(x,w,h)=>{x.clearRect(0,0,w,h); x.translate(w/2+30,h/2+40); x.rotate(.22); x.drawImage(sL.image,-31,-31,62,62)},8),TAFEL.W,TAFEL.H,pass.klapp);
// Deckel-Innenseite: liegt bei Klappwinkel PI nach oben, x läuft dort nach links
{const X=-(PW-2-12-32); const y=-0; const m=pass.klapp; const pl=(o,x,z,h,r)=>{o.rotation.set(PI/2,0,0); o.position.set(-x,-h,z); o.rotation.z=r; o.scale.x*=1}; pl(abL,X+30,FO.z+40,.35,-.22); pl(abL2,X,FO.z,3.2,0); pass.lbM={x:-X,z:FO.z}}
const geraet=stempelGeraet(34); geraet.scale.set(1.42,1.05,1.0);
function passStell(t){const da=t>19.7&&t<TR-VS; pass.visible=da; geraet.visible=t>21.7&&t<23.5; if(!da){passbild.visible=false;return}
 const zu=sm(23.45,24.35,t),raus=sm(23.9,25.4,t); pass.auf(mix(3.02,.095,zu)); const stoss=t>22.53?Math.exp(-(t-22.53)*11)*Math.sin((t-22.53)*46):0; pass.position.set(PASS.x-120*raus*0,PASS.y-1.2*stoss,PASS.z+720*raus*raus); pass.rotation.set(0,PASS.gier+.006*stoss,0); pass.updateMatrixWorld(true);
 const im=t>=22.53; ab1.visible=ab2.visible=im; const zielP=pass.localToWorld(V(FO.x,.2,FO.z)); 
 // das Päckchen fliegt vom Ende der Strecke in den Pass
 const x=w01(20.42,21.62,t),e=x*x*(3-2*x),liegt=t>=21.62; const qE=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(PE.dx,V(0,1,0),V(0,0,0).crossVectors(PE.dx,V(0,1,0)))),qP=new T.Quaternion().setFromEuler(new T.Euler(0,PASS.gier,0)).multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),-PI/2)); const q=qE.clone().slerp(qP,sm(.05,.92,x)); const m=lerpV(PE.m,zielP.clone().add(V(0,HO/2,0)),e).add(V(0,330*Math.sin(PI*Math.pow(x,.8))*(1-.25*x),0)); const ux=V(1,0,0).applyQuaternion(q),uy=V(0,1,0).applyQuaternion(q),uz=V(0,0,1).applyQuaternion(q);
 if(t>=20.42){const A=m.clone().addScaledVector(ux,-TAFEL.W/2).addScaledVector(uy,-TAFEL.H/2); tafeln.forEach((o,i)=>{leg3(o,A.clone().addScaledVector(uz,(i-NT/2)*DICK),ux,uy)}); leg3(passbild,A.clone().addScaledVector(uz,HO/2),ux,uy); passbild.visible=true; if(liegt){ab2.position.set(FO.x,HO+.75,FO.z)} for(const o of tafeln)o.visible=!(zu>.97)}else passbild.visible=false; passbild.uni.selb.value=.5; if(zu>.97)passbild.visible=ab2.visible=false;
 {const Lm=pass.lbM,k=pass.klapp; pass.lb.uni.vA.value.set(Lm.x+TAFEL.W/2,-3,Lm.z+TAFEL.H/2); pass.lb.uni.vB.value.set(Lm.x-TAFEL.W/2,-3,Lm.z+TAFEL.H/2); pass.lb.uni.kipp.value.set(0,0,-1)}
 const ho=t<22.53?170*Math.pow(1-sm(21.95,22.53,t),1.4)+0:210*Math.pow(sm(22.72,23.35,t),1.5); const sp=pass.localToWorld(V(SP.x,0,SP.z)); geraet.position.set(sp.x+(t>22.6?90*sm(22.8,23.45,t):40*(1-sm(21.95,22.4,t))),PASS.y+HO+.6+ho,sp.z+(t>22.6?60*sm(22.8,23.45,t):0)); geraet.rotation.set(0,PASS.gier+SP.r,0)}
// ---------- alles stellen ----------
export function stelle(t){const u=t-VS,film=t>.42&&t<TR; const na=sm(1.0,2.6,t)*(1-sm(19.5,20.6,u)),w=sm(.66,2.05,t)*(1-sm(18.8,20.15,u)); D.gem.ueb.value=mix(1.05,.62,na); W.glatt(D,Math.round(na*20)/20); B.UN.feld.value=.75*na; D.gem.satt.value=mix(.9,.98,na); D.gem.rauh.value=mix(2.2,0,na); NAH.value=na; D.gem.vorn.value=mix(170,470,sm(.42,.86,t)*(1-sm(20.05,20.95,u))); D.gem.tiA.value=1-sm(.42,.62,t)+sm(TR-.55,TR-.05,t);
 const TF=23.95+VS,steht=t<=.42?0:mix(84,0,feder((t-TF)*1.0)); B.lege(D,PI,0,0,0,{auf:1,lehn:11+steht}); W.buchBei(PI); W.weite(D,w); if(D.umland)D.umland.o.position.y=-16*(1-sm(.02,.08,w)); for(const p of D.foto)p.o.visible=t<=.42||t>TF-.05; {const kq=Q.get('kam'); if(kq){const k=kq.split(',').map(Number); W.stelle({pos:V(k[0],k[1],k[2]),ziel:V(k[3],k[4],k[5]),F:k[6]||560,blende:k[7]??1})}else W.stelle(Q.has('faecher')?{...kamera(t),blende:.15}:kamera(t))} const L=lichtBei(t); setzLicht(L); W.dom.visible=film; W.dom.position.copy(FREI.pos); D.gem.fotoL.value=t<=.42?.35:t>TF?.35*sm(TF,TF+1,t):0;
 const z=FREI.ziel,p=FREI.pos,nah=p.distanceTo(z); const lx=mix(z.x,p.x,.25),lz=mix(z.z,p.z,.25),r0=nah>1500?1:sm(900,1500,nah); B.LI.mx=mix(lx,0,r0); B.LI.mz=mix(lz,-60,r0); B.LI.gr=mix(mix(230,620,sm(150,1100,nah)),760,r0); B.LI.weich=.05;
 const weg=sm(.7,1.8,t)*(1-sm(20.2,21.2,u)); N.waldBei(D,sm(.9,2.0,t)*(1-sm(18.7,19.6,u))); N.stell(D,q=>q.faden||q.weg?1-weg*.9999:q.typ===undefined?1-weg*.36:1);
 grasStell(na); nebelZug(t); fb.visible=t>.42&&t<2.93; if(fb.visible)falten(t); const ks=t>=2.93&&u<20.42; for(const o of tafeln)o.visible=ks||u>=20.42&&t<TR; if(ks)legeKette(offen(t),t<20);
 tafeln.forEach((o,i)=>{const b=tiefe[i]||0; if(!b)return; const m=o.uni.vA.value.clone().add(o.uni.vB.value).multiplyScalar(.5),dx=p.x-m.x,dz=p.z-m.z,l=Math.hypot(dx,dz)+1e-3,di=o.uni.vB.value.clone().sub(o.uni.vA.value).normalize(),co=Math.abs(dx*-di.z+dz*di.x)/l; o.uni.tief.value=ks?b*(1-sm(165,250,l))*sm(.45,.80,co):0});
 passStell(u); const a=kl(feder((t-11.34)*.80),0,1.08)*(1-sm(14.7,15.4,t)); dom.visible=ks&&t>11.33&&t<15.4; if(dom.visible)dom.stell(a,17,FREI.pos); tafeln[4].uni.leerH.value=dom.visible?1:0; scheinStell(ks?L.sp:0)}
// Nur mit ?faecher in der Adresse (Bild 10 im Ablauf): zweites Ansehen, ein Tipp auf ein Blatt öffnet die Fotos des Orts als Fächer
const FA=Q.has('faecher')?G.faecher([F['12'],F['14'],F['15'],{...F['13'],fy:.42}],{b:27,rand:1.15,winkel:.27,r:1.25}):null;
function faecherStell(){const p=FREI.pos,f=FREI.ziel.clone().sub(p).normalize(),r=f.clone().cross(V(0,1,0)).normalize(),o=r.clone().cross(f); FA.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(r,o,f.clone().negate())); FA.position.copy(p).addScaledVector(f,92).addScaledVector(o,-27).addScaledVector(r,1); FA.stell(1)}
window.bild=(t,n=1)=>{const v=Q.has('ohneui'); const j=B.rechne(n,i=>{stelle(t+(n>1?(i+.5)/n/(t<3?150:60):0)); if(FA)faecherStell()}); ui.stelle(1-sm(.42,.75,t)+sm(TR-.1,TR+.3,t),sm(1.0,1.4,t)*(1-sm(4.2,4.8,t)),sm(.10,.22,t)*(1-sm(.36,.48,t)),sm(0,.12,t)*(1-sm(.40,.6,t))); sch(sm(22.95+VS,23.3+VS,t)*(1-sm(23.6+VS,23.85+VS,t))); if(v)return j};
if(FA){const b0=window.bild,s0=stelle; window.bild=(t,n=1)=>{const j=b0(t,n),e=document.querySelector('.fing'); e.style.opacity=1; e.style.transform='translate(262px,672px) scale(1)'; return j}}
window.stelle=stelle; window.kamera=kamera; window.fertig=true;
