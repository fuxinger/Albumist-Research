"""Python 3.9+. Optionaler Parameter: Pfad zu einer geänderten Ergebnisdatei."""
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import json,sys

def require(test, case):
    if not test:
        raise ValueError(f'Fall {case}')

def check(cases):
    require([c['id'] for c in cases]==list(range(1,26)),0)
    for c in cases:
        i=c['id']
        stamps=[]; dates=set(); offsets=[]
        require(len(c['photos'])==2,i)
        for p in c['photos']:
            require(p['utc'].endswith('Z') and p['place'],i)
            t=datetime.fromisoformat(p['utc'][:-1]+'+00:00')
            local=t.astimezone(ZoneInfo(p['zone']))
            stamps.append(t)
            offsets.append(local.utcoffset())
            m=p['offsetMinutes']
            if i>=24:
                require(m==60 and p['day'] is None and offsets[-1]!=timedelta(hours=m),i)
                continue
            if m is not None:
                require(offsets[-1]==timedelta(minutes=m),i)
                require(str((t+timedelta(minutes=m)).date())==p['day'],i)
            require(str(local.date())==p['day'],i)
            dates.add(p['day'])
        require(stamps[0]<stamps[1],i)
        if 7<=i<=16:
            require(len(dates)==2 and stamps[1]-stamps[0]==timedelta(minutes=1),i)
        if 17<=i<=21:
            require(offsets[0]!=offsets[1] and c['photos'][1]['offsetMinutes'] is None,i)
        unclear=i in (3,4,5,6,24,25)
        require(c['observedLocalDates']==(len(dates) or None),i)
        require(bool(c['question'])==unclear and c['days']==(None if unclear else len(dates)),i)

if __name__=='__main__':
    cases=json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('reisetage-v1.json')).read_text())['cases']
    check(cases)
    cases[0]['photos'][0]['day']='2024-05-02'
    try:
        check(cases)
    except ValueError:
        print('25 Fälle grün, absichtlich falscher Ortskalendertag abgewiesen')
    else:
        raise RuntimeError('Falscher Tag blieb unentdeckt')
