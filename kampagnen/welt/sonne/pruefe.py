"""NOAA Solar Calculations Day. Winkel in Grad, Zeitbasis UTC."""
import json, sys
from math import sin, cos, tan, asin, atan2, radians as rad, degrees as deg
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def noaa(t, lat, lon):
    u=t.astimezone(timezone.utc)
    jd=u.timestamp()/86400+2440587.5
    T=(jd-2451545)/36525
    L=(280.46646+T*(36000.76983+T*.0003032))%360
    M=rad(357.52911+T*(35999.05029-.0001537*T))
    e=.016708634-T*(.000042037+.0000001267*T)
    C=(sin(M)*(1.914602-T*(.004817+.000014*T))
       +sin(2*M)*(.019993-.000101*T)+sin(3*M)*.000289)
    omega=rad(125.04-1934.136*T)
    lam=rad(L+C-.00569-.00478*sin(omega))
    eps=rad(23+(26+(21.448-T*(46.815+T*(.00059-.001813*T)))/60)/60+.00256*cos(omega))
    decl=asin(sin(eps)*sin(lam))
    y=tan(eps/2)**2
    l=rad(L)
    eq=4*deg(y*sin(2*l)-2*e*sin(M)+4*e*y*sin(M)*cos(2*l)
             -.5*y*y*sin(4*l)-1.25*e*e*sin(2*M))
    minutes=u.hour*60+u.minute+u.second/60
    ha=rad((minutes+eq+4*lon)%1440/4-180)
    phi=rad(lat)
    el=deg(asin(sin(phi)*sin(decl)+cos(phi)*cos(decl)*cos(ha)))
    az=(180+deg(atan2(sin(ha),cos(ha)*sin(phi)-tan(decl)*cos(phi))))%360
    return el,az


def zweit(t,lat,lon):
    import ephem
    o=ephem.Observer()
    o.lat=str(lat)
    o.lon=str(lon)
    o.pressure=0
    o.elevation=0
    o.date=t.astimezone(timezone.utc).replace(tzinfo=None)
    s=ephem.Sun(o)
    return deg(s.alt),deg(s.az)%360


def zeit(r):
    t=datetime.fromisoformat(r['lokal'])
    if t.utcoffset() is None or t.astimezone(ZoneInfo(r['zone'])).isoformat()!=r['lokal']:
        raise ValueError('UTC-Versatz passt nicht zum Ort')
    return t,r['lat'],r['lon']


def diff(a,b):
    return abs(a[0]-b[0]),abs((a[1]-b[1]+180)%360-180)


if __name__=='__main__':
    rows=json.loads(Path(__file__).with_name('daten.json').read_text())['faelle']
    if '--negativ' in sys.argv:
        rows[0]['soll_grad'][1]+=1
    if len({(r['ort'],r['lokal']) for r in rows})!=30 or len(rows)!=30:
        raise SystemExit('Umfang')
    fehler=[]
    for r in rows:
        t=zeit(r)
        a=noaa(*t)
        if [round(a[0],1),round(a[1],1)%360]!=r['soll_grad']:
            raise SystemExit('Abweichender Sollwert '+r['ort'])
        b=r['ephem_grad']
        if '--live' in sys.argv and max(diff(zweit(*t),b))>.00001:
            raise SystemExit('Zweitquelle '+r['ort'])
        fehler.append(diff(a,b))
        if max(fehler[-1])>.1:
            raise SystemExit('Abweichung über 0,1° '+r['ort'])
    print(len(rows),'Fälle. Max |Δ| Höhe, Azimut in Grad:',[round(max(v),5) for v in zip(*fehler)])
