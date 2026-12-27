// Baukasten A230, Teil 2: zuklappbares Buch, Land ueber den Buchrand hinaus, Himmel, Uhrzeit. Alles aus freien Daten oder selbst gezeichnet.
import * as B from './buch.js'; const {T,mix,kl,sm,mach,S,UN,L}=B; const KIT=new URL('.',import.meta.url).href, V=(x,y,z)=>new T.Vector3(x,y,z);
// ---------- Umland: das Land waechst ueber den Buchrand hinaus (weit 0..1), gleiche Hoehen und Farben wie die Seite ----------
export async function umland(R,D){const h=new Uint16Array(await (await fetch(`${KIT}tex/${R.n}-wh.bin`)).arrayBuffer()); const hT=new T.DataTexture(h,1241,901,T.RedFormat,T.HalfFloatType); hT.minFilter=hT.magFilter=T.LinearFilter; hT.needsUpdate=true; const cT=await L.loadAsync(`${KIT}tex/${R.n}-wc.jpg`); cT.colorSpace=T.SRGBColorSpace; cT.flipY=false; cT.anisotropy=12;
 // Gitter: nah fein, fern grob
 const NX=420,NZ=320,g=new T.PlaneGeometry(1,1,NX,NZ).rotateX(-Math.PI/2),p=g.attributes.position,st=(t,w)=>Math.sign(t)*(w*.30*Math.abs(t)+w*.70*Math.abs(t)**2.6); for(let i=0;i<p.count;i++)p.setXYZ(i,st(p.getX(i)*2,3700),0,st(p.getZ(i)*2,2690)); 
 const uni={whT:{value:hT},wcT:{value:cT},hT:D.gem.hT,ueb:D.gem.ueb,auf:D.gem.auf,kante:D.gem.kante,weit:{value:0},landH:D.gem.landH,satt:D.gem.satt,tonF:D.gem.tonF,tonS:D.gem.tonS,papF:D.gem.papF};
 const vk=`uniform sampler2D whT,hT; uniform float ueb,auf,kante,weit;
float aussen(vec2 p){vec2 q=abs(p)-vec2(620.,450.); return length(max(q,0.));}
float an(vec2 p){return smoothstep(0.,1.,(weit*4600.-aussen(p))/260.);}
float wh(vec2 p){float w=texture2D(whT,(p/6.+vec2(620.5,450.5))/vec2(1241.,901.)).r; vec2 q=vec2(600.,430.)-abs(p); float i=smoothstep(0.,60.,min(q.x,q.y)); float s=texture2D(hT,(p/2.+vec2(310.5,225.5))/vec2(621.,451.)).r; return mix(w,s,i)*ueb*auf*an(p);}\n`;
 const m=mach(new T.MeshStandardMaterial({roughness:.95}),{uni,vk,vn:'{vec2 p=position.xz; float e=max(6.,aussen(p)*.02+6.); objectNormal=normalize(vec3(wh(p-vec2(e,0.))-wh(p+vec2(e,0.)),2.*e,wh(p-vec2(0.,e))-wh(p+vec2(0.,e))));}',vp:'{vec2 p=position.xz; vS=p; transformed=vec3(p.x,wh(p)-.6,p.y);}',
  fk:'uniform sampler2D wcT; uniform float weit,landH,satt,tonS; uniform vec3 tonF,papF; float aussenF(vec2 p){vec2 q=abs(p)-vec2(620.,450.); return length(max(q,0.));}\n',
  farbe:'{vec2 p=vS; float a=aussenF(p); if(a<=0.||a>weit*4600.)discard; vec3 c=texture2D(wcT,p/vec2(7440.,5400.)+.5).rgb; float see=smoothstep(.02,.10,c.b-c.r)*step(c.r,.30); float cl=dot(c,vec3(.3,.6,.1)); c=mix(vec3(cl),c,satt); c=mix(c,c*tonF/max(dot(tonF,vec3(.3,.6,.1)),.02),tonS*(1.-see)); c*=landH; float f=smoothstep(0.,180.,weit*4600.-a); diffuseColor.rgb=mix(papF,c,f);}'},'umland');
 const o=new T.Mesh(g,m); o.frustumCulled=false; o.receiveShadow=true; o.castShadow=false; o.visible=false; S.add(o); D.umland={o,uni}; return D.umland}
// weit 0: nur Buch · 1: Land bis zum Horizont. kante 1: weiche Seitenkante, 0: die Seite geht nahtlos ins Umland ueber.
export function weite(D,w){const k=sm(0,.12,w); D.gem.kante.value=1-k; if(D.umland){D.umland.o.visible=w>.001; D.umland.uni.weit.value=w}}
// ---------- Himmel ----------
const himU={oben:{value:new T.Color(.16,.36,.75)},unten:{value:new T.Color(.85,.80,.72)},glut:{value:new T.Color(1,.7,.4)},gl:{value:.6},so:{value:V(0,.4,-1)},an:{value:1},wol:{value:.6},zug:{value:0},wT:{value:null},stern:{value:0}};
export const himmelsU=himU;
export const dom=new T.Mesh(new T.SphereGeometry(9000,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:himU,vertexShader:'varying vec3 d; void main(){d=normalize(position); vec4 p=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p;}',fragmentShader:`varying vec3 d; uniform vec3 oben,unten,glut,so; uniform float gl,an,wol,zug,stern; uniform sampler2D wT;
 float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 void main(){vec3 n=normalize(d); float h=max(n.y,0.); vec3 c=mix(unten,oben,1.-exp(-h*3.4)); float s=max(dot(n,normalize(so)),0.); c+=glut*gl*(pow(s,6.)*.55+pow(s,60.)*.9+smoothstep(.9994,.9997,s)*6.);
 vec2 p=n.xz/(n.y+.10); float a=texture2D(wT,p*.10+zug).r*.6+texture2D(wT,p*.27+zug*1.7+.3).r*.4; float w=smoothstep(.50,.80,a)*wol*smoothstep(.0,.10,n.y); float li=texture2D(wT,p*.10+zug-normalize(so).xz*.012).r; vec3 wf=mix(unten*1.05,vec3(1.35,1.28,1.2)*mix(vec3(1.),glut,.45),clamp(.55+(a-li)*3.,0.,1.)); c=mix(c,wf,w*.85);
 if(stern>0.){vec2 q=floor(p*90.); float r=h1(q); vec2 f=fract(p*90.)-.5; c+=stern*step(.985,r)*smoothstep(.22,.0,length(f))*(.4+.9*h1(q+7.));}
 gl_FragColor=vec4(c*an,1.);}`})); dom.frustumCulled=false; dom.renderOrder=-5; dom.visible=false; S.add(dom);
himU.wT.value=await (async()=>{const t=await L.loadAsync(KIT+'tex/wolke.png'); t.wrapS=t.wrapT=T.RepeatWrapping; return t})();
// ---------- Uhrzeit: Sonne, Himmel, Dunst, Farbe (Stunde 0..24, Ort auf der Nordhalbkugel, Fruehherbst) ----------
const F=(r,g,b)=>[r,g,b], TAG=[ // h, Sonnenhoehe, Richtung (0 = Norden, 90 = Osten), Sonne rgb·Staerke, Umgebung, Himmellicht, oben, unten, glut, gl, Dunst, bel
 [ 4.5, 4, 95,F(.30,.38,.62),.9,.09,.35,F(.012,.022,.060),F(.040,.055,.100),F(.2,.2,.3),.0,F(.035,.050,.090),1.2],
 [ 6.2, 6, 95,F(1.0,.55,.34),7.5,.07,.20,F(.13,.20,.40),F(.95,.55,.38),F(1.,.55,.30),.55,F(.62,.42,.36),1.05],
 [ 7.6,14,105,F(1.0,.76,.52),12.,.08,.17,F(.17,.34,.66),F(1.0,.78,.56),F(1.,.75,.45),.60,F(.74,.60,.48),1.0],
 [10.0,38,130,F(1.0,.93,.82),8.6,.12,.32,F(.13,.33,.74),F(.72,.82,.92),F(1.,.95,.85),.35,F(.58,.68,.80),1.0],
 [13.0,52,185,F(1.0,.96,.90),8.0,.13,.36,F(.11,.31,.76),F(.66,.80,.95),F(1.,.97,.9),.30,F(.55,.68,.84),1.0],
 [16.5,30,240,F(1.0,.88,.70),10.,.11,.27,F(.13,.33,.70),F(.86,.84,.78),F(1.,.88,.62),.45,F(.66,.68,.70),1.0],
 [18.4,11,262,F(1.0,.66,.36),14.,.07,.15,F(.15,.28,.56),F(1.10,.70,.40),F(1.,.60,.26),.90,F(.80,.52,.32),1.0],
 [19.4, 5,272,F(1.0,.44,.24),9.0,.07,.18,F(.12,.16,.36),F(1.05,.46,.28),F(1.,.42,.20),.95,F(.60,.32,.28),1.05],
 [20.4, 8,280,F(.42,.40,.70),1.6,.09,.38,F(.040,.065,.170),F(.36,.24,.34),F(.8,.4,.4),.25,F(.17,.14,.24),1.2],
 [22.0,30,200,F(.34,.42,.70),1.3,.08,.32,F(.010,.018,.055),F(.040,.055,.110),F(.2,.2,.3),.0,F(.028,.040,.080),1.3]];
export function stunde(h,o={}){let i=0; while(i<TAG.length-2&&h>TAG[i+1][0])i++; const a=TAG[i],b=TAG[i+1],t=kl((h-a[0])/(b[0]-a[0])),q=k=>Array.isArray(a[k])?a[k].map((v,j)=>mix(v,b[k][j],t)):mix(a[k],b[k],t);
 const el=q(1)*Math.PI/180,az=q(2)*Math.PI/180; const r=[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)]; if(o.richtung!==false)B.LI.r=r; B.sonne.color.setRGB(...q(3)); B.sonne.intensity=q(4)*(o.sonne??1); S.environmentIntensity=q(5)*(o.umg??1); B.himmel.intensity=q(6)*(o.himmel??1); const ob=q(7),un=q(8),gl=q(9); himU.oben.value.setRGB(...ob); himU.unten.value.setRGB(...un); himU.glut.value.setRGB(...gl); himU.gl.value=q(10); himU.so.value.set(...r); B.himmel.color.setRGB(...ob.map((v,j)=>mix(v,un[j],.5)*1.5+.15)); UN.dunstF.value.set(...q(11)); B.AUS.bel=q(12); himU.stern.value=kl(1-ob[2]*9); return {hoehe:q(1),nacht:kl(1-q(4)/6)}}
// ---------- Buch auf- und zuklappen: w = 0 (zu) .. PI (flach offen); Deckel und linker Seitenstapel kommen aus buch.js ----------
export function buchBei(w){B.deckelBei(w); B.blockLinks(sm(.55,.9,w/Math.PI))}

// ---------- Licht am Tisch wie auf der Startseite (Strang „Buch als Startseite“) ----------
export function zimmer(){B.sonne.color.set(0xffe2bd); B.sonne.intensity=6; S.environmentIntensity=.2; B.himmel.intensity=.8; B.himmel.color.set(0xd6e4ff); B.LI.r=[-.80,1.0,.62]; B.LI.gr=760; B.LI.mx=0; B.LI.my=0; B.LI.mz=-60; B.AUS.bel=1; UN.dunstS.value=0; dom.visible=false; himU.stern.value=0}
// weicher Wechsel zwischen zwei Lichtstimmungen a und b (Funktionen, die B.* setzen), x 0..1
export function lichtMix(a,b,x){const lies=()=>({c:B.sonne.color.clone(),i:B.sonne.intensity,e:S.environmentIntensity,h:B.himmel.intensity,hc:B.himmel.color.clone(),r:[...B.LI.r],bel:B.AUS.bel}); a(); const A=lies(); b(); const C=lies(); B.sonne.color.copy(A.c.lerp(C.c,x)); B.sonne.intensity=mix(A.i,C.i,x); S.environmentIntensity=mix(A.e,C.e,x); B.himmel.intensity=mix(A.h,C.h,x); B.himmel.color.copy(A.hc.lerp(C.hc,x)); const n=v=>{const l=Math.hypot(...v); return v.map(q=>q/l)}; const p=n(A.r),q=n(C.r); B.LI.r=p.map((v,i)=>mix(v,q[i],x)); B.AUS.bel=mix(A.bel,C.bel,x)}
// ---------- Kamera ----------
// Kamera der Startseite (K in buch.js) als freie Kamera: so geht es ohne Sprung weiter
export const RUHE={p:11,F:1400,sP:.5,yP:432,Y0:190,x:0,yA:0,zP:-405,blende:1};
export const FLUG=o=>({p:19,F:1150,sP:1.62,yP:560,Y0:330,x:o.x+38,yA:46,zP:o.z+18,blende:3.2}); // letztes Bild der Startseite über dem ersten Ort o
export function ausK(k){const p=k.p*Math.PI/180,D=k.F/k.sP,d=V(0,-Math.sin(p),-Math.cos(p)),up=V(0,Math.cos(p),-Math.sin(p)); const pos=V(k.x,k.yA||0,k.zP).addScaledVector(d,-D).addScaledVector(up,-(k.Y0-k.yP)/k.sP); return{pos,ziel:pos.clone().addScaledVector(d,D),F:k.F,sy:k.Y0-B.SH/2,blende:k.blende||0,roll:0}}
export function stelle(k){Object.assign(B.FREI,{an:true,sx:0,sy:0,roll:0,scharf:null,...k})}
// Kamerafahrt durch Schlüssel [{t,pos,ziel,F,blende,sy,roll}] – weich durch alle Punkte (Hermite mit gemittelter Geschwindigkeit). halt:true = dort steht die Kamera kurz.
export function bahn(ks){const f=(k,n)=>n=='pos'||n=='ziel'?k[n].toArray():[k[n]??0]; const kurve=(n,t)=>{let i=0; while(i<ks.length-2&&t>ks[i+1].t)i++; const a=ks[i],b=ks[i+1],h=b.t-a.t,x=kl((t-a.t)/h),A=f(a,n),C=f(b,n); const v=j=>{if(j<=0||j>=ks.length-1||ks[j].halt)return A.map(()=>0); const p=f(ks[j-1],n),q=f(ks[j+1],n),m=f(ks[j],n),l=ks[j].t-ks[j-1].t,r=ks[j+1].t-ks[j].t; return m.map((c,k)=>((c-p[k])/l*r+(q[k]-c)/r*l)/(l+r))}; const u=v(i),w=v(i+1),x2=x*x,x3=x2*x; return A.map((c,k)=>(2*x3-3*x2+1)*c+(x3-2*x2+x)*h*u[k]+(3*x2-2*x3)*C[k]+(x3-x2)*h*w[k])}; return t=>({pos:V(...kurve('pos',t)),ziel:V(...kurve('ziel',t)),F:Math.exp(kurveF(ks,t)),blende:kurve('blende',t)[0],sy:kurve('sy',t)[0],roll:kurve('roll',t)[0]})}
function kurveF(ks,t){let i=0; while(i<ks.length-2&&t>ks[i+1].t)i++; const a=ks[i],b=ks[i+1],x=sm(a.t,b.t,t); return mix(Math.log(a.F),Math.log(b.F),x)}
