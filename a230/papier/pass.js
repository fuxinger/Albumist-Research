// Passseite (gezeichnet) und Stempelgerät (gedrechselt)
import * as B from '../kit/buch.js'; import * as G from '../kit/dinge.js'; const {T,S,mach}=B;
// Seite 172 x 245: links das Passbild (die gefaltete Reise), daneben die Angaben
export function passSeite(d){return G.vonLeinwand(172,245,(x,w,h)=>{x.clearRect(0,0,w,h);
 x.save(); x.globalAlpha=.30; x.lineWidth=.32; for(let k=0;k<34;k++){x.strokeStyle=k%2?'#7fa39a':'#b79a6b'; x.beginPath(); for(let i=0;i<=86;i++){const u=i*2,v=8+k*7+Math.sin(u/13+k*.35)*5.2+Math.sin(u/5.1+k*.9)*1.5; i?x.lineTo(u,v):x.moveTo(u,v)} x.stroke()} x.restore();
 x.save(); x.globalAlpha=.20; x.strokeStyle='#5d8379'; x.lineWidth=.35; for(let k=0;k<22;k++){x.beginPath(); for(let i=0;i<=120;i++){const a=i/120*6.2832,r=30+16*Math.sin(5*a+k*.285); const X=122+r*Math.cos(a),Y=176+r*Math.sin(a); i?x.lineTo(X,Y):x.moveTo(X,Y)} x.stroke()} x.restore();
 const t=(s,X,Y,g,f='#2a2019',a='left',gw=600)=>{x.font=`${gw} ${g}px Serif4`; x.fillStyle=f; x.textAlign=a; x.fillText(s,X,Y)};
 x.letterSpacing='.9px'; t('REISE '+d.nr,12,17,6.2,'#6d5842'); t('REISEPASS',160.9,17,6.2,'#6d5842','right'); x.letterSpacing='0px'; x.strokeStyle='#8f7a5c'; x.lineWidth=.4; x.beginPath(); x.moveTo(12,21.5); x.lineTo(160,21.5); x.stroke();
 // Platz des Passbilds: feine Ecken
 const [X0,Y0,b,ho]=[12,32,64,96]; x.strokeStyle='#8f7a5c'; x.lineWidth=.45; for(const [a,c,u,v] of [[X0-2,Y0-2,1,1],[X0+b+2,Y0-2,-1,1],[X0-2,Y0+ho+2,1,-1],[X0+b+2,Y0+ho+2,-1,-1]]){x.beginPath(); x.moveTo(a+u*7,c); x.lineTo(a,c); x.lineTo(a,c+v*7); x.stroke()}
 t(d.name,12,156,25,'#241b14','left',650); let y=171; t(d.zeit,12,y,9.4,'#4b3b2c'); const z=[[d.tage,'Tage'],[d.orte,'Orte'],[d.fotos,'Fotos'],[d.km,'km']].filter(q=>q[0]); x.beginPath(); x.moveTo(12,184); x.lineTo(160,184); x.stroke(); z.forEach((q,i)=>{const X=12+i*39.5; t(q[0],X,206,17,'#241b14','left',650); t(q[1],X,216.5,7.4,'#6d5842')});
 t(d.seite,160,235,6.2,'#6d5842','right')},7)}
// Stempel: Griff aus Holz, Messingring, dunkle Platte; Unterkante bei y=0
export function stempelGeraet(r=33){const g=new T.Group(); S.add(g); const lathe=(p,m)=>{const o=new T.Mesh(new T.LatheGeometry(p.map(q=>new T.Vector2(...q)),72),m); o.castShadow=o.receiveShadow=true; g.add(o); return o};
 const holz=mach(new T.MeshStandardMaterial({roughness:.38,envMapIntensity:.9}),{farbe:'{float a=atan(vL.z,vL.x); float m=texture2D(holz,vec2(vL.y/210.,a*.16)).r; diffuseColor.rgb=mix(vec3(.040,.014,.007),vec3(.20,.072,.026),pow(m,.8));}'},'stempelholz'),messing=mach(new T.MeshStandardMaterial({color:0xd9a441,roughness:.26,metalness:1,envMapIntensity:3.2}),{},'messing'),gummi=mach(new T.MeshStandardMaterial({color:0x2a1512,roughness:.8}),{},'gummi');
 lathe([[0,0],[r,0],[r,3.2],[0,3.2]],gummi); lathe([[r+1.2,3.2],[r+1.8,4],[r+1.8,9],[r+1,10],[r-3,10.4]],messing); lathe([[r-1,10],[r-1.6,12.6],[r*.84,15.6],[r*.50,19],[r*.25,25],[r*.165,35],[r*.17,48],[r*.25,60],[r*.375,72],[r*.445,83],[r*.43,93],[r*.33,101],[r*.17,106],[0,107.6]],holz); return g}
