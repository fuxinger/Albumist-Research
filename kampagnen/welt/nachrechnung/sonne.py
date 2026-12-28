"""Zweiter Rechenweg für die 30 Sonnenstände: Näherung des Astronomical Almanac, Drehung über die Sternzeit, ohne Zeitgleichung."""
import json,math,sys
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
R=json.load(open(Path(__file__).parents[1]/'sonne'/'daten.json'))['faelle']
if '--negativ' in sys.argv: R[0]['soll_grad'][0]+=1
m=[0,0]
for r in R:
    t=datetime.fromisoformat(r['lokal']); z=t.astimezone(ZoneInfo(r['zone'])); assert z.utcoffset()==t.utcoffset(),r
    u=t.astimezone(timezone.utc); n=(u-datetime(2000,1,1,12,tzinfo=timezone.utc)).total_seconds()/86400
    nt=n+69.2/86400 # TT
    L=280.460+.9856474*nt; g=math.radians(357.528+.9856003*nt)
    lam=math.radians(L+1.915*math.sin(g)+.020*math.sin(2*g)); eps=math.radians(23.439-.0000004*nt)
    x,y,z3=math.cos(lam),math.cos(eps)*math.sin(lam),math.sin(eps)*math.sin(lam)
    th=math.radians((280.46061837+360.98564736629*n+r['lon'])%360); c,s=math.cos(th),math.sin(th)
    X,Y=x*c+y*s,-x*s+y*c; p=math.radians(r['lat'])
    N=-math.sin(p)*X+math.cos(p)*z3; U=math.cos(p)*X+math.sin(p)*z3
    el=math.degrees(math.asin(U)); az=math.degrees(math.atan2(Y,N))%360
    a,b=abs(el-r['soll_grad'][0]),abs((az-r['soll_grad'][1]+180)%360-180); m=[max(m[0],a),max(m[1],b)]
print(len(R),'Fälle, größte Abweichung in Grad (Höhe, Richtung):',[round(x,3) for x in m])
if max(m)>.11: raise SystemExit('Abweichung über 0,11 Grad')
