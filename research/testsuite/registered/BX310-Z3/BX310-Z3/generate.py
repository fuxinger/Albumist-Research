import json,datetime as d,zoneinfo
from pathlib import Path
D=Path(__file__).parent
rows=[]
for name in ['Europe/Zurich','America/New_York','Australia/Lord_Howe','UTC']:
 z=zoneinfo.ZoneInfo(name)
 for year in range(2024,2027):
  days=[d.date(year,1,1)+d.timedelta(days=i) for i in range((d.date(year+1,1,1)-d.date(year,1,1)).days)]
  change=[x for x in days if d.datetime.combine(x,d.time(12),z).utcoffset()!=d.datetime.combine(x-d.timedelta(days=1),d.time(12),z).utcoffset()]
  if not change:change=[d.date(year,3,15),d.date(year,10,15)]
  for t in change:
   delta=(d.datetime.combine(t,d.time(12),z).utcoffset()-d.datetime.combine(t-d.timedelta(days=1),d.time(12),z).utcoffset()).total_seconds()
   for off in [-1,0,1]:
    day=t+d.timedelta(days=off); start=d.datetime.combine(day-d.timedelta(days=1),d.time(20),z)
    base=d.datetime.combine(day,d.time(0),z).timestamp()
    for minute in range(-120,600,15):
     end=d.datetime.fromtimestamp(base+minute*60,z)
     if end.date()!=day or end.hour>=6:continue
     rows.append(dict(id=len(rows),zone=name,start=start.timestamp(),end=end.timestamp(),local=end.isoformat(),fold=end.fold,transition=delta if off==0 else 0,dayTrip=end.hour<4))
(D/'cases.json').write_text(json.dumps(rows,indent=1)); print(len(rows))
