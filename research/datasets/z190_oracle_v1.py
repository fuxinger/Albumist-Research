"""Independent Z190 single-stop oracle; CPython system TZif, synthetic inputs only."""
import csv, hashlib, io, json, sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, reset_tzpath, _common

ROOT = Path('/usr/share/zoneinfo')
UTC = timezone.utc
DAY = timedelta(days=1)
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
LO, HI = int((datetime(1990,1,1,tzinfo=UTC)-EPOCH).total_seconds()), int((datetime(2041,1,1,tzinfo=UTC)-EPOCH).total_seconds())
reset_tzpath([str(ROOT)])
ZoneInfo.clear_cache()

def instant(s):
    return EPOCH + timedelta(seconds=s)

def valid_local(zone, naive):
    out = set()
    for fold in (0, 1):
        u = naive.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if u.astimezone(zone).replace(tzinfo=None) == naive:
            out.add(u)
    return sorted(out)

def checked(zone, value):
    x = datetime.fromisoformat(value)
    u = x.astimezone(UTC)
    y = u.astimezone(zone)
    assert (x.replace(tzinfo=None), x.utcoffset()) == (y.replace(tzinfo=None), y.utcoffset()), (zone.key, value)
    return u

def expected(zone, start, end):
    assert start <= end
    a, b = start.astimezone(zone), end.astimezone(zone)
    first = a.date()
    last = max(first, b.date() - (DAY if b.hour < 4 else timedelta()))
    days = (last - first).days + 1
    weekend = any((first + timedelta(days=i)).weekday() >= 5 for i in range(days))
    kind = 'dayTrip' if days == 1 else 'vacation' if days > 3 else 'weekendTrip' if weekend else 'shortTrip'
    return days, kind, 1

def row(id, name, start, end):
    z = ZoneInfo(name)
    a,b = checked(z,start),checked(z,end)
    return [id,name,a.isoformat(),b.isoformat(),*expected(z,a,b)]

def targets():
    out=[]
    for name,prefix in [('Europe/Berlin','BER'),('Europe/Rome','ROM')]:
        for i,end in enumerate(['02:30+02:00','02:30+01:00','03:00+01:00','03:30+01:00','03:59+01:00','04:00+01:00']):
            out.append(row(f'{prefix}{i+1:02}',name,'2026-10-24T20:00+02:00','2026-10-25T'+end))
    for i,end in enumerate(['03:29','03:45','04:00']):
        out.append(row(f'LH{i+1:02}','Australia/Lord_Howe','2026-04-04T20:00+11:00','2026-04-05T'+end+'+10:30'))
    for id,start,end in [('SCL01','2026-09-06T10:00-03:00','2026-09-07T12:00-03:00'),('SCL02','2026-09-06T10:00-03:00','2026-09-09T12:00-03:00'),('SCL03','2026-09-05T20:00-04:00','2026-09-06T03:30-03:00'),('SCL04','2026-09-05T20:00-04:00','2026-09-07T03:30-03:00'),('SCL05','2026-09-06T10:00-03:00','2026-09-07T03:30-03:00')]:
        out.append(row(id,'America/Santiago',start,end))
    out.append(row('AZ01','Atlantic/Azores','2026-03-29T10:00+00:00','2026-03-30T12:00+00:00'))
    for id,start,end in [('CTL01','2026-10-17T20:00+02:00','2026-10-18T03:30+02:00'),('CTL02','2026-10-17T20:00+02:00','2026-10-18T04:00+02:00'),('CTL03','2026-03-28T20:00+01:00','2026-03-29T03:30+02:00'),('CTL04','2026-03-28T20:00+01:00','2026-03-29T04:00+02:00'),('CTL05','2026-05-04T10:00+02:00','2026-05-06T12:00+02:00'),('CTL06','2026-05-04T10:00+02:00','2026-05-07T12:00+02:00'),('CTL07','2026-10-25T01:00+02:00','2026-10-25T03:30+01:00')]:
        out.append(row(id,'Europe/Berlin',start,end))
    return out

def offset(z,s):
    return int(instant(s).astimezone(z).utcoffset().total_seconds())

def changes(name):
    z=ZoneInfo(name)
    with (ROOT/name).open('rb') as f:
        _, stamps, *_ = _common.load_data(f)
    raw={s for s in stamps if LO <= s < HI}
    # Explicit TZif transitions; scan only the POSIX tail beyond the last explicit stamp.
    a=max(LO-1,stamps[-1] if stamps else LO-1)
    prev=offset(z,a)
    while a < HI-1:
        b=min(a+86400,HI-1); new=offset(z,b)
        if new != prev:
            l,r=a,b
            while r-l>1:
                m=(l+r)//2
                if offset(z,m)==prev:l=m
                else:r=m
            raw.add(r)
        a,prev=b,new
    return [s for s in sorted(raw) if offset(z,s-1)!=offset(z,s)]

def csv_bytes(header,rows):
    buf=io.StringIO(newline='');w=csv.writer(buf,lineterminator='\n');w.writerow(header);w.writerows(rows)
    return buf.getvalue().encode('utf-8')

HEADER=['id','zone','start_utc','end_utc','expected_days','expected_kind','expected_stops']

def main():
    out=Path(sys.argv[1] if len(sys.argv)>1 else '.');out.mkdir(parents=True,exist_ok=True)
    version=(ROOT/'tzdata.zi').read_text().splitlines()[0].split()[-1]
    names=sorted({line.split('\t')[2] for line in (ROOT/'zone1970.tab').read_text().splitlines() if line and not line.startswith('#')})
    target=targets(); assert len(target)==len({r[0] for r in target})
    sigs={};count=0
    for name in names:
        z=ZoneInfo(name)
        for s in changes(name):
            count+=1
            before=instant(s-1).astimezone(z);after=instant(s).astimezone(z)
            key=(offset(z,s-1),offset(z,s),before.weekday(),before.hour,before.minute,before.second,after.weekday(),after.hour,after.minute,after.second,(after.date()-before.date()).days)
            sigs.setdefault(key,(name,s))
    reps=[];grid=[];skipped=0
    for i,(key,(name,s)) in enumerate(sorted(sigs.items()),1):
        z=ZoneInfo(name); d=instant(s).astimezone(z).date()
        reps.append([i,name,instant(s).isoformat(),*key])
        # 12 start/end-day pairs (6 starts * 2 end days), 24 end hours; add :30, :59 and both folds.
        for delta in (-3,-2,-1):
            for sh in (10,20):
                starts=valid_local(z,datetime.combine(d+delta*DAY,time(sh)))
                for ed in (0,1):
                    for eh in range(24):
                        for em in (0,30,59):
                            ends=valid_local(z,datetime.combine(d+ed*DAY,time(eh,em)))
                            if not starts or not ends: skipped+=1
                            for a in starts:
                                for b in ends:
                                    if a>b: continue
                                    grid.append([f'K{i:04}-{delta}-{sh}-{ed}-{eh:02}{em:02}-{a.timestamp():.0f}-{b.timestamp():.0f}',name,a.isoformat(),b.isoformat(),*expected(z,a,b)])
    assert len(grid)==len({r[0] for r in grid})
    files={'targets.csv':csv_bytes(HEADER,target),'signatures.csv':csv_bytes(['id','zone','transition_utc','offset_before','offset_after','weekday_before','hour_before','minute_before','second_before','weekday_after','hour_after','minute_after','second_after','date_delta'],reps),'k1.csv':csv_bytes(HEADER,grid)}
    for n,b in files.items():(out/n).write_bytes(b)
    meta={'version':'Z190-ORACLE-v1','python':sys.version.split()[0],'tzdata':version,'zones':len(names),'transitions':count,'signatures_with_weekday':len(reps),'signatures_without_weekday':len({k[:2]+k[3:6]+k[7:] for k in sigs}),'targets':len(target),'grid_rows':len(grid),'skipped_nonexistent_slots':skipped,'sha256':{n:hashlib.sha256(b).hexdigest() for n,b in files.items()}}
    print(json.dumps(meta,sort_keys=True));print(files['targets.csv'].decode(),end='')

if __name__=='__main__':main()
