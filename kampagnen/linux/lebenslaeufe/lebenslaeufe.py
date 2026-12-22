"""Erzeugt acht rein synthetische Eingaben. Aufruf in einem leeren Ausgabeordner."""
from datetime import date,timedelta
from pathlib import Path
import json, hashlib

src = Path(__file__).read_bytes()
blob = hashlib.sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()
start = date(2022,1,1)

def place(k):
    if k=='S':
        return dict(lat=30.123,lon=12.45,city=None,country=None)
    return dict(lat=30.123 if k=='A' else 28.123,lon=10.456+1.6*(ord(k)-65),city='s-'+k,
                country='s-X' if k=='A' else 's-Y')

def build(n,name,legs):
    home=[]; assets=[]; episodes=[]
    for k,days,purpose in legs:
        ids=[]
        for day in days:
            stamp=str(start+timedelta(days=day))
            for j in range(16 if k=='X' else 4):
                ident=f's-{n}-{len(assets)+1:03}'
                loc = None if k=='X' else place('S' if n==3 and day in [34,35,38] else ('C' if n==3 and day in [36,37] else k))
                assets.append(dict(id=ident,kind='photo',subtypes=[],captured_at=stamp+f'T{7+j:02}:00:00Z',
                                   offset_minutes=0,location=loc,ignored=False,excluded=False))
                ids.append(ident)
        if k=='A':
            home.extend(ids)
        elif k!='X':
            episodes.append(dict(id=f's-e{len(episodes)+1}',start=str(start+timedelta(days=days[0])),
                end=stamp,destination=place(k),members=ids,purpose=purpose,answer='none'))
    assets.sort(key=lambda a:a['captured_at'])
    library=dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',
        provenance=dict(seed=str(n),app_commit='4bb228f23dc83957234c5ac0bbdfb03aedfa0e54',generator_blob=blob,fixture_blob=blob,profile='handwritten'),
        settings=dict(scope_year=None,trips=True,cities=True,months=False,home_album=False,main_areas=['trips','cities']),
        assets=assets,albums=[],truth=dict(home_assets=home,confirmed_home_assets=home,
        home_cities=['s-A'] if home else [],home_country='s-X' if home else None,episodes=episodes))
    Path(name+'.json').write_text(json.dumps(library,separators=(',',':'))+'\n')

def home(a,b,step=1):
    return ('A',range(a,b,step),'everyday')

build(1,'wohnmobil',[(k,range(i*8,i*8+8),'unknown') for i,k in enumerate('BCDEB')])
build(2,'saison',[home(0,20),('B',range(30,151,5),'everyday'),home(160,180)])
build(3,'schiff',[home(0,16),('B',range(32,41),'vacation'),home(52,68)])
build(4,'crew',[v for i in range(8) for v in (home(i*7,i*7+3),('BC'[i%2],[i*7+4],'everyday'))])
build(5,'pendeln',[v for i in range(7) for v in (home(i*7+2,i*7+6),('B',[i*7+7,i*7+8],'everyday'))])
build(6,'austausch',[home(0,20),('B',range(31,396,10),'everyday'),home(396,416)])
build(7,'winter',[home(0,200,12),('B',range(220,310,7),'unknown'),home(320,555,14),
                   ('B',range(585,675,7),'unknown'),home(690,730,6)])
build(8,'scans',[home(0,14),('B',range(22,28),'vacation'),home(40,54),('X',[1816],'unknown')])
