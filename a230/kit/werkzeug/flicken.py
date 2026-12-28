# baut kit/buch.js aus der Szene des Strangs „Buch als Startseite“ (Argument: deren Ordner) plus freie Kamera, Dunst, endloses Land
import sys; Q=sys.argv[1]; s=open(Q+'/buch.js').read()
def r(a,b,n=1):
    global s
    assert a in s,a[:110]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';","import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';\n// Gemeinsamer Baukasten A230: Buch, Land, Kamera, Licht. Grundlage: Strang „Buch als Startseite“; dazu freie Kamera, endloses Land, Himmel, Dunst, Uhrzeit.\nconst KIT=new URL('.',import.meta.url).href;")
r("const SW=num('sw',402),SH=num('sh',874),W=num('w',402),H=Math.round(W*SH/SW);","export const SW=num('sw',402),SH=num('sh',874),W=num('px',num('w',402)),H=num('py',Math.round(W*SH/SW));")
r("const r=new T.WebGLRenderer","export const r=new T.WebGLRenderer")
r("const L=new T.TextureLoader(),tex=async(u,","export const L=new T.TextureLoader(),tex=async(u,")
r("const t=await L.loadAsync(u);","const t=await L.loadAsync(/^(http|\\.|\\/|data:)/.test(u)?u:KIT+u);")
r("J=async u=>(await fetch(u)).json(),bin=async u=>(await fetch(u)).arrayBuffer();","J=async u=>(await fetch(KIT+u)).json(),bin=async u=>(await fetch(KIT+u)).arrayBuffer();")
r("const ff=new FontFace('Serif4','url(tex/serif.woff2)');","const ff=new FontFace('Serif4',`url(${KIT}tex/serif.woff2)`);")
r("const U={nacht:{value:0},","const U={dunstF:{value:new T.Vector3(.8,.7,.55)},dunstK:{value:1/2600},dunstA:{value:700},dunstS:{value:0},nacht:{value:0},")
r("const kopf='uniform float laubS,hell,nacht;","const kopf='uniform vec3 dunstF; uniform float dunstK,dunstA,dunstS; uniform float laubS,hell,nacht;")
r("*hell;\\n${ende}\\n#include <opaque_fragment>`)}","*hell;\\n${ende}\\n if(dunstS>0.){float du=length(cameraPosition-vO); du=1.-exp(-max(0.,du-dunstA)*dunstK); outgoingLight=mix(outgoingLight,dunstF,du*dunstS);}\\n#include <opaque_fragment>`)}")
r("uniform float ueb,auf,vorn,seiten; ${BLATT}","uniform float ueb,auf,vorn,seiten,kante; ${BLATT}")
r("float saum(vec2 p){return smoothstep(12.,150.,vorn-p.y)*smoothstep(4.,4.+seiten,620.-abs(p.x))*smoothstep(0.,14.,450.-abs(p.y));}","float saum(vec2 p){return mix(1.,smoothstep(12.,150.,vorn-p.y)*smoothstep(4.,4.+seiten,620.-abs(p.x))*smoothstep(0.,14.,450.-abs(p.y)),kante);}")
r("*smoothstep(12.,150.,vorn-p.y)*smoothstep(4.,4.+seiten,620.-abs(p.x))*smoothstep(0.,14.,450.-abs(p.y));}\\n'","*mix(1.,smoothstep(12.,150.,vorn-p.y)*smoothstep(4.,4.+seiten,620.-abs(p.x))*smoothstep(0.,14.,450.-abs(p.y)),kante);}\\n'")
r("const fk='uniform sampler2D hT,mT,cT,wT; uniform float auf,","const fk='uniform sampler2D hT,mT,cT,wT; uniform float kante,auf,")
r("float da=smoothstep(0.,72.,vo)*farb*smoothstep(4.,4.+seiten,620.-abs(p.x));","float da=farb*mix(1.,smoothstep(0.,72.,vo)*smoothstep(4.,4.+seiten,620.-abs(p.x)),kante);")
r("float fo=exp(-p.x*p.x/1300.); k*=1.-.34*fo*(1.-.75*auf*da);","float fo=exp(-p.x*p.x/1300.); k*=1.-.34*fo*(1.-.75*auf*da)*kante;")
r("k*=mix(1.,.62+.38*smoothstep(0.,46.,p.y-zFoto),da);","k*=mix(1.,.62+.38*smoothstep(0.,46.,p.y-zFoto),da*kante);")
r("float falz(float u){return -11.*exp(-u*u/2600.)-5.*exp(-u/90.);}","float falz(float u){return kanteF*(-11.*exp(-u*u/2600.)-5.*exp(-u/90.));}")
r("const BLATT=`uniform float win,kr,art;","const BLATT=`uniform float win,kr,art,kanteF;")
r("seiten:{value:o.seiten??10},","seiten:{value:o.seiten??10},kante:{value:1},kanteF:{value:1},")
r("export function kamera(i=0){","""// Freie Kamera: Ort, Blickpunkt, Brennweite in Punkten (bei 402 pt Bildbreite; 402 = 53 Grad quer, 700 = 32 Grad, 1400 = 16 Grad), Blende (Linsenradius in Buchpunkten), Schaerfepunkt.
export const FREI={an:false,pos:V(0,700,1100),ziel:V(0,0,0),F:700,blende:0,scharf:null,roll:0,sx:0,sy:0,nah:4,weit:16000};
function freieKamera(i){const f=FREI,d=f.ziel.clone().sub(f.pos).normalize(); let re=new T.Vector3().crossVectors(d,V(0,1,0)); if(re.lengthSq()<1e-8)re.set(1,0,0); re.normalize(); let up=new T.Vector3().crossVectors(re,d); if(f.roll){re.applyAxisAngle(d,f.roll);up.applyAxisAngle(d,f.roll)}
 const fz=Math.max(20,f.scharf?f.scharf.clone().sub(f.pos).dot(d):f.ziel.distanceTo(f.pos)),rr=Math.sqrt(hal(i+1,2))*f.blende,th=hal(i+1,3)*6.2832,ox=Math.cos(th)*rr,oy=Math.sin(th)*rr; cam.position.copy(f.pos).addScaledVector(re,ox).addScaledVector(up,oy); cam.up.copy(up); cam.lookAt(cam.position.clone().add(d)); cam.updateMatrixWorld();
 const n=f.nah,k=n/f.F,jx=(hal(i+1,5)-.5)*SW/W+f.sx,jy=(hal(i+1,7)-.5)*SH/H+f.sy,ax=ox*n/fz,ay=oy*n/fz; cam.near=n; cam.far=f.weit; cam.projectionMatrix.makePerspective((-SW/2+jx)*k-ax,(SW/2+jx)*k-ax,(SH/2+jy)*k-ay,(-SH/2+jy)*k-ay,n,cam.far); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}
export function kamera(i=0){if(FREI.an)return freieKamera(i); """)
r("export const AUS={","export const AUS={bel:1,schwarz:0,"); r("uniforms:{a:{value:null},n:{value:0},","uniforms:{bel:{value:1},schwarz:{value:0},a:{value:null},n:{value:0},"); r("uniform float n,vig","uniform float bel,schwarz,n,vig")
import re as _r
m=_r.search(r"c=s\(1\.-exp\(-c\)\);",s); assert m,'Ausgang'; s=s.replace("c=s(1.-exp(-c));","c=s(1.-exp(-c*bel))*(1.-schwarz);",1)
r("aus.uniforms.a.value=r2.texture;","aus.uniforms.a.value=r2.texture; aus.uniforms.bel.value=AUS.bel; aus.uniforms.schwarz.value=AUS.schwarz;")
r("export async function lade(n){ if(reisen[n])return reisen[n];","export async function lade(n,fein=0){ if(reisen[n])return reisen[n];"); r("tex(`tex/${n}-c.jpg`)","tex(`tex/${n}-c${fein?3:''}.jpg`,1,0,false,fein?12:4)")

FELD="""uniform float feld; vec2 fh2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))); return fract(sin(p)*43758.5453);}
vec3 felder(vec2 p,vec3 c,float weg){ if(feld*weg<=.01)return c; vec2 q=p/27.+vec2(sin(p.y/61.),cos(p.x/71.))*.35,i=floor(q),f=fract(q); float d1=9.,d2=9.; vec2 id=i; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(float(x),float(y)),r=g+fh2(i+g)*.8+.1-f; float a=(fh2(i+g+4.7).x-.5)*.9; r=vec2(r.x*cos(a)-r.y*sin(a),r.x*sin(a)+r.y*cos(a)); float d=max(abs(r.x),abs(r.y)*1.25); if(d<d1){d2=d1;d1=d;id=i+g;}else if(d<d2)d2=d;}
 vec2 h=fh2(id+7.3); float a=h.x*3.1416,cl=dot(c,vec3(.3,.6,.1)); vec2 di=vec2(cos(a),sin(a)); vec3 t=h.y<.22?vec3(1.34,1.10,.62):h.y<.42?vec3(.80,1.08,.52):h.y<.58?vec3(1.30,.88,.60):h.y<.80?vec3(.92,1.12,.60):vec3(.74,.96,.54); float fu=sin(dot(p,di)*2.4); vec3 k=mix(c,vec3(cl)*t*1.05,.80); k*=1.+.13*fu*step(.30,h.x)*step(h.y,.72); k*=mix(.60,1.,smoothstep(.0,.10,d2-d1)); {float ko=texture2D(papier,p/17.).a*.55+texture2D(papier,p/5.3+.37).a*.45; k*=.70+.60*ko;} return mix(c,k,feld*weg);}
"""
r("const kopf='uniform vec3 dunstF;","const FELD=`"+FELD.replace("\n"," ")+"`;\nexport {FELD};\nconst kopf='uniform vec3 dunstF;")
r("const U={dunstF:","const U={feld:{value:0},dunstF:")
r("const landF=`{vec2 p=vS,","const landF=`{vec2 p=vS,") 
r("c*=landH; wasser=see*da;","c*=landH; {float e3=3.; float sl=length(vec2(hochF(p+vec2(e3,0.))-hochF(p-vec2(e3,0.)),hochF(p+vec2(0.,e3))-hochF(p-vec2(0.,e3))))/(2.*e3); c=felder(p,c,(1.-see)*(1.-.75*smoothstep(.45,1.1,sl)));} wasser=see*da;")
r(" float hochF(vec2 p){return"," '+FELD+' float hochF(vec2 p){return")

r("vec4 tc=texture2D(tiT,ts)*step(0.,min(min(ts.x,1.-ts.x),min(ts.y,1.-ts.y)))*tiA;","vec4 tc=vec4(0.); if(tiA>0.)tc=texture2D(tiT,ts)*step(0.,min(min(ts.x,1.-ts.x),min(ts.y,1.-ts.y)))*tiA;")
r("float g=texture2D(rT,p/900.).r*.65+texture2D(rT,p/310.+.3).r*.35;","float g=.5; if(kante>.001)g=texture2D(rT,p/900.).r*.65+texture2D(rT,p/310.+.3).r*.35;")
r("vec2 w=texture2D(wT,uv).rg;","vec2 w=vec2(1.); if(wegAn>0.)w=texture2D(wT,uv).rg;")
r("const fotoLicht=`{vec3 nW","const fotoLicht=`if(fotoL>0.){vec3 nW")
open('/tmp/h/kit/buch.js','w').write(s); print('ok',len(s))
