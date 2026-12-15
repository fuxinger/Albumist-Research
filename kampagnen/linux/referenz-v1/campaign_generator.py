"""Synthetic port of RandomLibraryTests.library at App 398df90; Swift 6.2.1 RNG.
No App analysis, real media, or external jobs. Canonical Python JSON is not Swift JSONEncoder bytes.
"""
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
import argparse, hashlib, json, math
from pathlib import Path

MASK=(1<<64)-1
APP='398df90a321d01e622640f4dcf0b2e09e34871c5'
GEN='7d0a97b61b8c4b35c7fb3d5204f425da44807ca0'
FIX='1757408fe5b371283720d2483d988cae54657941' # ReferenceExportV1Tests.swift, not Fixtures.swift
START=date(2023,6,1); END=date(2026,3,31); BASE=date(2024,1,5)
HOMES=((48.1371,11.5754),(53.5511,9.9937),(48.2082,16.3738),(47.3769,8.5417),(52.52,13.405))
DEST=((41.8986,12.4769),(43.7696,11.2558),(40.8518,14.2681),(45.6389,10.7203),(-33.8688,151.2093),(48.8566,2.3522),(41.3874,2.1686),(38.7223,-9.1393),(40.7128,-74.006),(35.6762,139.6503),(64.1466,-21.9426),(37.9838,23.7275))
GEOCODER=((HOMES[0],'de'),(DEST[0],'it'),((47.5903,7.5893),'ch'),(DEST[3],'it'))

class RNG:
    def __init__(self,state): self.state=state&MASK
    def next(self):
        self.state=(self.state+0x9E3779B97F4A7C15)&MASK
        z=self.state;z=((z^(z>>30))*0xBF58476D1CE4E5B9)&MASK;z=((z^(z>>27))*0x94D049BB133111EB)&MASK
        return z^(z>>31)
    def below(self,n):
        if not 0<n<=MASK: raise ValueError('bad bound')
        t=((1<<64)-n)%n
        while True:
            m=self.next()*n
            if (m&MASK)>=t:return m>>64
    def integer(self,lo,hi): return lo+self.below(hi-lo+1)
    def boolean(self):return ((self.next()>>17)&1)==0
    def real(self,lo,hi,closed=False):
        while True:
            x=self.below((1<<53)+1) if closed else self.next()&((1<<53)-1)
            v=(hi-lo)*(x/(1<<53))+lo
            if closed or v!=hi:return v
    def shuffled(self,values):
        a=list(values)
        for i in range(len(a)-1):
            j=i+self.below(len(a)-i);a[i],a[j]=a[j],a[i]
        return a


def rad(x):return x*math.pi/180
@lru_cache(maxsize=4096)
def distance(a,b):
    p,q=rad(a[0]),rad(b[0]);dy=q-p;dx=rad(b[1]-a[1]);s=math.sin(dy/2);t=math.sin(dx/2)
    return 2*6371008.8*math.asin(min(1,math.sqrt(s*s+math.cos(p)*math.cos(q)*t*t)))
def offset(c,km,bearing):
    r=rad(bearing);return c[0]+km/111*math.cos(r),c[1]+km/(111*math.cos(rad(c[0])))*math.sin(r)
def jitter(c,n):
    a=((n*2654435761)%1000)/1000-.5;b=((n*40503+17)%1000)/1000-.5
    return c[0]+a*60/111320,c[1]+b*60/(111320*math.cos(rad(c[0])))
def loc(c):
    i=min(range(4),key=lambda j:distance(c,GEOCODER[j][0]))
    return dict(lat=c[0],lon=c[1],city=f's-c{i+1}',country='s-l'+GEOCODER[i][1])


def generate(seed):
    if type(seed) is not int or not 0<=seed<=2**63-1:raise ValueError('Swift nonnegative Int seed required')
    r=RNG(seed*0x2545F4914F6CDD1D);home=HOMES[r.below(len(HOMES))];far=[d for d in DEST if distance(d,home)>400000]
    n=r.integer(0,6);months=sorted(r.shuffled(range(24))[:n]);plans=[]
    for month in months:
        start=BASE+timedelta(days=month*30+r.below(10))
        near=r.boolean() and r.boolean()
        dest=offset(home,r.real(80,250,True),r.real(0,360)) if near else far[r.below(len(far))]
        days=r.integer(2,9);plans.append((start,days,dest,r.integer(3,25)))
        if r.boolean():
            other=[d for d in far if distance(d,dest)>400000]
            if other:
                d=other[r.below(len(other))];plans.append((start+timedelta(days=days+2),r.integer(2,6),d,r.integer(5,25)))
    hpd=r.integer(1,3);nth=r.integer(1,4);assets=[];episodes=[];albums=[]
    def photo(d,mins,c,screen=False):
        k=f's-a{len(assets)}';ts=datetime.combine(d,datetime.min.time(),timezone.utc)+timedelta(minutes=mins)
        assets.append(dict(id=k,kind='photo',subtypes=['screenshot'] if screen else [],captured_at=ts.isoformat().replace('+00:00','Z'),offset_minutes=0,location=loc(jitter(c,len(assets)+1)) if c else None,ignored=False,excluded=False))
        return k
    blocked={d+timedelta(days=j) for d,n,c,p in plans for j in range(n)}
    home_ids=[]
    for i in range(0,(END-START).days+1,nth):
        day=START+timedelta(days=i)
        if day not in blocked:
            for j in range(hpd):home_ids.append(photo(day,1080+j*37,home))
    trip_lists=[]
    for i,(start,days,dest,pd) in enumerate(plans):
        ids=[photo(start+timedelta(days=j),540+k*37,dest) for j in range(days) for k in range(pd)]
        trip_lists.append(ids)
        episodes.append(dict(id=f's-e{i}',start=start.isoformat(),end=(start+timedelta(days=days-1)).isoformat(),destination=loc(dest),members=sorted(ids),purpose='vacation',answer='none'))
    for _ in range(r.integer(0,30)):photo(START+timedelta(days=r.below(1000)),0,None)
    for _ in range(r.integer(0,20)):photo(START+timedelta(days=r.below(1000)),0,None,True)
    for i in range(r.integer(0,4)):
        source=[a['id'] for a in assets] if not trip_lists or r.boolean() else trip_lists[r.below(len(trip_lists))]
        shuffled=r.shuffled(source);count=r.integer(1,max(1,len(source)//2));albums.append(dict(id=f's-u{i}',owner='user',members=sorted(shuffled[:count])))
    h=loc(home)
    return dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',provenance=dict(seed=str(seed),app_commit=APP,generator_blob=GEN,fixture_blob=FIX,profile='random-library'),settings=dict(scope_year=None,trips=True,cities=True,months=False,home_album=False,main_areas=['cities','trips']),assets=assets,albums=albums,truth=dict(home_assets=sorted(home_ids),home_cities=[h['city']],home_country=h['country'],confirmed_home_assets=[],episodes=episodes))


def canonical(d):return json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def summary(d):
    return dict(seed=int(d['provenance']['seed']),assets=len(d['assets']),home=len(d['truth']['home_assets']),trips=len(d['truth']['episodes']),albums=[len(x['members']) for x in d['albums']],no_gps=sum(x['location'] is None for x in d['assets']),screens=sum('screenshot' in x['subtypes'] for x in d['assets']))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('seed',type=int);p.add_argument('--out',type=Path);a=p.parse_args();d=generate(a.seed);raw=canonical(d)
    if a.out:a.out.write_bytes(raw)
    print(json.dumps(dict(**summary(d),sha256=hashlib.sha256(raw).hexdigest())))
if __name__=='__main__':main()
