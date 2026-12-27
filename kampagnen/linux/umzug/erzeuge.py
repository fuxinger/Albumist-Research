"""Deterministische Testmediatheken. Aufruf: python3 erzeuge.py LEERES_ZIEL."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
OUT.mkdir(exist_ok=True)
if any(OUT.iterdir()):
    raise SystemExit("Leeren Zielordner verwenden")
source = Path(__file__).read_bytes()
blob = hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()
cities = {c['de']: c for c in (x['city'] for x in json.loads(
    (ROOT.parent/'orte/orte-v1.json').read_text(encoding="utf-8"))['destinations'])}
day = timedelta(days=1)
cases = []


def location(name):
    c = cities[name]
    return dict(lat=c['lat'], lon=c['lon'], city=f"s-{c['id']}", country='s-'+c['code'])


def save(name, value, pretty=False):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False,
        **({'indent': 2} if pretty else {'separators': (',', ':')}))+'\n', encoding='utf-8')


class Life:
    def __init__(self, key, title, home, **meta):
        self.key, self.current = key, home
        self.expect = dict(id=key, fall=title, zuhause=home, **meta, zeiten=[])
        self.assets, self.home, self.trips = [], [], []

    def period(self, name, first, last, step=1, count=1, travel=False, **extra):
        first, last = map(date.fromisoformat, (first, last))
        stamp = first
        ids = []
        dest = location(name)
        while stamp <= last:
            for j in range(count):
                local = datetime(stamp.year, stamp.month, stamp.day, 10+j, 15,
                                 tzinfo=ZoneInfo(cities[name]['tz']))
                ident = f's-{self.key}-{len(self.assets)+1:04d}'
                self.assets.append(dict(id=ident, kind='photo', subtypes=[],
                    captured_at=local.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                    offset_minutes=int(local.utcoffset().total_seconds()//60),
                    location=dest, ignored=False, excluded=False))
                ids.append(ident)
            stamp += step*day
        if travel:
            self.trips.append(dict(id=f's-e{len(self.trips)+1}', start=str(first), end=str(last),
                destination=dest, members=ids, purpose='unknown' if self.key[0]=='B' else 'vacation',
                answer='none'))
        else:
            self.home.extend(ids)
        self.expect['zeiten'].append(dict(von=str(first), bis=str(last), ort=name,
            biografie='Reise' if travel else 'Alltag', erstes=ids[0], letztes=ids[-1], **extra))

    def finish(self):
        save(self.key+'.json', dict(schema='a137-library/1', data_class='synthetic',
            provenance=dict(seed=str(len(cases)+1), app_commit='70f30aae8430f0c32fe211a3cc2aaf790eeade41',
                generator_blob=blob, fixture_blob=blob, profile='handwritten'),
            calendar='gregorian', settings=dict(scope_year=None, trips=True, cities=True,
                months=False, home_album=False, main_areas=['trips','cities']),
            assets=self.assets, albums=[], truth=dict(home_assets=self.home,
                confirmed_home_assets=[], home_cities=[location(self.current)['city']],
                home_country=location(self.current)['country'], episodes=self.trips)))
        cases.append(self.expect)


# A: Ortswechsel. Der Takt beginnt nach jeder Abwesenheit mit dem Rückkehrtag.
for i, (a,b,step,length,years) in enumerate([
    ('Konstanz','Wien',3,3,1), ('Genf','Prag',5,4,2),
    ('Wien','Straßburg',7,7,3), ('Prag','Basel',10,10,3),
    ('Maastricht','Salzburg',3,14,2), ('Straßburg','Rom',5,21,3),
    ('Salzburg','Segovia',7,3,2), ('Rom','Konstanz',10,21,1),
    ('Basel','Maastricht',5,5,3), ('Genf','Wien',10,12,2)], 1):
    x = Life(f'A{i:02}', 'Dauerhafter Umzug', b, vorher=a, takt=step,
             seit='2023-07', regel='E30-83' if i==10 else 'E30-91 R9')
    if i == 10:
        x.period(b,'2021-01-01','2021-06-30',7)
    x.period(a,'2021-07-01' if i==10 else '2022-07-01','2023-06-30',7)
    trips = [(date(2024,5,3),9,'Istanbul'), (date(2025,8,2),12,'Kapstadt')]
    for year in range(2026-years,2026):
        trips.append((date(year,12,25)-timedelta(days=length//2),length,a))
    start = date(2023,7,1)
    for begin, duration, target in sorted(trips):
        x.period(b,str(start),str(begin-day),step)
        start = begin+duration*day
        x.period(target,str(begin),str(start-day),count=3,travel=True,
                 art='Besuch' if target==a else 'Urlaub')
    x.period(b,str(start),'2026-03-31',step)
    x.finish()

# B: keine bestätigte weitere Wohnung. Weihnachten unterbricht das Semester.
for i, (title,city,stays) in enumerate([
    ('Auslandssemester','Wien',[('2024-09-01','2024-12-19'),('2025-01-06','2025-02-28')]),
    ('Rückkehr nach fünf Monaten','Rom',[('2024-08-01','2024-12-31')]),
    ('Winter im Süden','Segovia',[('2024-12-01','2025-02-28')]),
    ('Zwei Monate Montage','Prag',[('2024-10-01','2024-11-30')])],1):
    x = Life(f'B{i:02}',title,'Konstanz',seit='2023-01',regel='E30-77/83')
    start='2023-01-01'
    for first,last in stays:
        x.period('Konstanz',start,str(date.fromisoformat(first)-day),7)
        x.period(city,first,last,count=1,travel=True)
        start=str(date.fromisoformat(last)+day)
    x.period('Konstanz',start,'2025-10-31',7)
    x.finish()

# C: beobachtbare Fototage, keine behaupteten Ereignisse in den Lücken.
for i in range(6):
    n = 6 if i<4 else i-3
    x = Life(f'C{i+1:02}', 'Sechs Länder' if n==6 else 'Ein Urlaub' if n==1 else
             'Ausgewählte Fotos', 'Konstanz', heimtage=i if i<4 else 0,
             regel='E30-91 R10 oder Änderung Z609', zugriff='Auswahl' if i==5 else 'alle')
    for j in range(n):
        year = 2026-n+j
        if i<4 and j >= n-i:
            x.period('Konstanz',f'{year}-03-15',f'{year}-03-15',
                     r10='offen',immerReise='Alltag')
        x.period(['Wien','Rom','Segovia','Kyōto','Seoul','Kapstadt'][j],
                 f'{year}-07-08',f'{year}-07-17',count=4,travel=True,
                 r10='Alltag' if j==n-1 else 'Reise',immerReise='Reise')
    x.finish()

# D: ein Urlaubsort dominiert die Zahl belegter Kalendermonate.
for i,(city,count,visits) in enumerate([('Rom',1,2),('Wien',2,3),
                                        ('Prag',3,4),('Segovia',1,6)],1):
    x = Life(f'D{i:02}', 'Wiederkehrender Urlaub', 'Konstanz', automatisch=city,
             spaeter='2025-08',regel='E30-91 R10, E30-89')
    for j in range(visits):
        year=2026-visits+j
        if j<count:
            x.period('Konstanz',f'{year}-03-12',f'{year}-03-12',
                     r10='offen',korrigiert='Alltag')
        x.period(city,f'{year}-08-02',f'{year}-08-15',count=5,travel=True,
                 r10='Alltag',korrigiert='Reise')
    x.finish()
save('soll-v1.json',cases,True)
