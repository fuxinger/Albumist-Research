"""A141 synthetic metadata generator. No media or external I/O beyond explicit output."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from collections import defaultdict
import argparse, hashlib, json

MASK=(1<<64)-1
BASE=date(2024,1,1); N=366
APP='e1522fad5e9c8d5c33b9af464c5bd230269feb61'
# Synthetic city-centre anchors, microdegrees; never real user locations.
# lat, lon, country key, clock regime. Clock rules are fixed for 2024.
PLACES=((48137100,11575400,'de','EU'),(48500000,12000000,'de','EU'),(47500000,10500000,'de','EU'),(52520000,13405000,'de','EU'),(41898600,12476900,'it','EU'),(48856600,2352200,'fr','EU'),(40712800,-74006000,'us','NY'),(-33868800,151209300,'au','SYD'),(35676200,139650300,'jp','JST'),(21000000,-157000000,'us','HST'),(1870000,-157400000,'ki','KIR'),(48208200,16373800,'at','EU'))
NAMES=('sparse','commuter','family','world','semester','retired','move','archive','large','repeat')
# home min/max events, travel min/max, inactive-home %, missing GPS %, burst %, screenshot %, video %, live %
PARAM=((1,2,1,4,80,40,5,5,2,5),(1,4,5,12,25,10,8,5,3,7),(2,8,8,25,20,10,20,5,5,10),(1,4,8,30,30,15,12,3,8,10),(1,5,6,18,35,20,10,8,4,10),(1,4,5,18,40,10,8,5,3,7),(1,6,5,15,30,15,10,8,4,10),(3,12,6,20,20,45,10,25,5,10),(100,120,100,120,0,5,25,3,2,5),(1,5,5,16,30,10,15,5,4,10))

class RNG:
    def __init__(self,seed):self.state=seed&MASK
    def next(self):
        self.state=(self.state+0x9E3779B97F4A7C15)&MASK;z=self.state
        z=((z^(z>>30))*0xBF58476D1CE4E5B9)&MASK;z=((z^(z>>27))*0x94D049BB133111EB)&MASK
        return z^(z>>31)
    def below(self,n):
        if not 0<n<=1<<64:raise ValueError('bound')
        limit=(1<<64)-((1<<64)%n)
        while True:
            x=self.next()
            if x<limit:return x%n
    def integer(self,a,b):return a+self.below(b-a+1)
    def chance(self,p):return self.below(100)<p


def clock(place,d):
    z=PLACES[place][3]
    if z=='EU':return 120 if date(2024,3,31)<=d<date(2024,10,27) else 60
    if z=='NY':return -240 if date(2024,3,10)<=d<date(2024,11,3) else -300
    if z=='SYD':return 660 if d<date(2024,4,7) or d>=date(2024,10,6) else 600
    return {'JST':540,'HST':-600,'KIR':840}[z]


def loc(p,dx=0,dy=0):
    lat,lon,c,_=PLACES[p]
    return dict(lat=(lat+dx)/1000000,lon=(lon+dy)/1000000,city=f's-p{p}',country='s-'+c)


def stamp(day,seconds,p):
    d=BASE+timedelta(days=day);off=clock(p,d)
    t=datetime.combine(d,datetime.min.time(),timezone.utc)+timedelta(seconds=seconds,minutes=-off)
    return t.isoformat().replace('+00:00','Z'),off


def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
def sha(x):return hashlib.sha256(x).hexdigest()
def blob(x):return hashlib.sha1(f'blob {len(x)}\0'.encode()+x).hexdigest()
def iso(d):return (BASE+timedelta(days=d)).isoformat()


def generate(seed,spec_pin):
    if type(seed) is not int or not 0<=seed<=MASK:raise ValueError('seed')
    if len(spec_pin)!=40 or any(c not in '0123456789abcdef' for c in spec_pin):raise ValueError('spec pin')
    r=RNG(seed);persona=seed%10;shift=r.below(4);home=[0]*N;plans=[];actions=[]
    from plan_r3 import plans_for
    plans,actions=plans_for(r,persona,seed,home)
    # at least two photo-free calendar days around transitions except deliberate close trips
    occupied={};blank=set()
    for i,e in enumerate(plans):
        for d in range(e['start'],e['start']+e['days']):
            if d in occupied or not 0<=d<N:raise AssertionError('overlap')
            occupied[d]=i
        blank.update(range(e['start']-2,e['start']));blank.update(range(e['start']+e['days'],e['start']+e['days']+2))
    for d in range(1,N):
        if home[d]!=home[d-1]:blank.update(range(d-2,d+2))
    blank.difference_update(occupied) # close-trip gap days remain photo-free
    hmin,hmax,tmin,tmax,inactive,gps,burst,screens,vid,live=PARAM[persona]
    assets=[];events=[];homeids=[];episode_ids=defaultdict(list);eligible=defaultdict(set);clean=defaultdict(list);live_possible=defaultdict(set)
    def event(d,p,episode,sec,forced=False,context='home',mode=None):
        eid=f's-b{len(events)}';members=[]
        typ='photo' if forced else ('screenshot' if r.chance(screens) else 'video' if r.chance(vid) else 'live' if r.chance(live) else 'photo')
        capture=mode or ('burst' if typ=='photo' and not forced and r.chance(burst) else 'rapid' if typ=='photo' and not forced and r.chance(5) else 'single')
        count=3 if mode=='burst' else 2 if mode=='rapid' else r.integer(2,4) if capture!='single' else 1
        missing=not forced and (typ=='screenshot' or r.chance(gps))
        absent_time=not forced and persona==7 and r.chance(4)
        ignored=not forced and r.chance(1);excluded=not forced and r.chance(1)
        for j in range(count):
            k=f's-a{len(assets)}';ts,off=stamp(d,sec+j,p)
            position=None if missing else loc(p,r.integer(-700,700),r.integer(-700,700))
            a=dict(id=k,kind='video' if typ=='video' else 'photo',subtypes=[typ] if typ in ('screenshot','live') else [],captured_at=None if absent_time else ts,offset_minutes=None if absent_time else off,location=position,ignored=ignored,excluded=excluded)
            assets.append(a);members.append(k)
            if episode is not None:
                episode_ids[episode].append(k)
                if position and not absent_time and not ignored and not excluded and typ=='photo':clean[episode].append(k);eligible[episode].add(k if capture=='rapid' else eid)
                if position and not absent_time and not ignored and not excluded and typ=='live':live_possible[episode].add(eid)
            elif context=='home':homeids.append(k)
        events.append(dict(id=eid,day=iso(d),place=p,episode=episode,context=context,capture_kind=capture,members=members))
    for d in range(N):
        if d in blank:continue
        idx=occupied.get(d);e=plans[idx] if idx is not None else None
        if e and e['force'] is not None:
            count=e['force']//e['days']+int(d-e['start']<e['force']%e['days'])
            first=d==e['start'] and idx==0
            mode='burst' if first and e['force']==4 else 'rapid' if first and e['force']==5 else None
            if mode=='rapid':count-=1
            for k in range(count):event(d,e['place'],idx,36000+k*1800,True,'travel',mode if k==0 else None)
            continue
        if e:count=r.integer(tmin,tmax);p=e['place']
        else:
            if r.chance(inactive):continue
            p=home[d];count=r.integer(hmin,hmax)
            if (BASE+timedelta(days=d)).weekday()>=5 and persona!=8:count+=r.below(3)
        for k in range(count):
            # mixture morning, daytime and evening, no photos in ambiguous DST hour
            band=r.below(3);lo,hi=((21600,35999),(36000,61199),(61200,82790))[band]
            commute=e is None and persona==1 and (BASE+timedelta(days=d)).weekday()<5 and k%2==1
            if commute:lo,hi=39600,57599 # 11:00–15:59, separated from home windows
            elif e is None and persona==1 and (BASE+timedelta(days=d)).weekday()<5:
                lo,hi=(21600,32399) if band==0 else (68400,82790) # 06–08:59 or 19–22:59
            # 3% night events, except commute windows. Avoid DST transition hour 02:00.
            if not commute and r.chance(3):lo,hi=((82800,86390) if r.chance(50) else (0,7190))
            event(d,1 if commute else p,idx,r.integer(lo,hi),False,'travel' if e else 'commute' if commute else 'home')
    # Independent truth: short trips at identical place, 365-day window (one year);
    # explicit distinct place anchors >5 km. No ambiguity at distance/year edges in this panel.
    grouped=defaultdict(list);short=defaultdict(list)
    for i,e in enumerate(plans):
        grouped[e['place']].append(i)
        if e['days']<=3:short[e['place']].append(i)
    routine={i for p,ii in short.items() if len(ii)>=3 for i in ii}
    grouped_capture=defaultdict(set)
    clean_set={i:set(v) for i,v in clean.items()}
    for ev in events:
        i=ev['episode']
        if i is not None and any(k in clean_set.get(i,()) for k in ev['members']):grouped_capture[i].add(ev['id'])
    expects=[];v1=[]
    for i,e in enumerate(plans):
        n=len(eligible[i]);possible=n+len(live_possible[i]);p=e['place'];group=grouped[p]
        if i in routine:
            pooled=sum(len(eligible[j]) for j in short[p]);decision='routine_city' if pooled>=10 else 'routine_city_threshold_unresolved'
        else:decision='own_trip' if n>=5 else 'no_own_trip' if possible<5 else 'live_eligibility_unresolved'
        q='required' if i not in routine and len(group)>=4 and sum(len(eligible[j]) for j in group)>=10 else 'unspecified' if len(group)>=4 else 'not_required'
        alt=len(grouped_capture[i]);alt_possible=alt+len(live_possible[i])
        if i in routine:alt_decision='routine_city' if sum(len(grouped_capture[j]) for j in short[p])>=10 else 'routine_city_threshold_unresolved'
        else:alt_decision='own_trip' if alt>=5 else 'no_own_trip' if alt_possible<5 else 'live_eligibility_unresolved'
        alt_q='required' if i not in routine and len(group)>=4 and sum(len(grouped_capture[j]) for j in group)>=10 else 'unspecified' if len(group)>=4 else 'not_required'
        expects.append(dict(alternative_grouped_capture=dict(independent_gps=alt,possible_with_live=alt_possible,decision=alt_decision,question=alt_q),episode=e['id'],independent_gps=n,possible_with_live=possible,eligible_event_ids=sorted(eligible[i]),required_clean_members=sorted(clean[i]),decision=decision,question=q))
        if clean[i]:v1.append(dict(id=e['id'],start=iso(e['start']),end=iso(e['start']+e['days']-1),destination=loc(p),members=sorted(clean[i]),purpose='vacation',answer='none'))
    intervals=[];start=0
    for d in range(1,N+1):
        if d==N or home[d]!=home[start]:intervals.append(dict(start=iso(start),end=iso(d-1),place=home[start]));start=d
    albums=[]
    for i,e in enumerate(plans):
        if episode_ids[i] and r.chance(25):albums.append(dict(id=f's-u{len(albums)}',owner='user',members=sorted(episode_ids[i][::2])))
    distinct_home=set(home)
    library=dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',provenance=dict(seed=str(seed),app_commit=APP,generator_blob=blob(Path(__file__).read_bytes()),fixture_blob=spec_pin,profile='handwritten'),settings=dict(scope_year=None,trips=True,cities=True,months=False,home_album=False,main_areas=['cities','trips']),assets=assets,albums=albums,truth=dict(home_assets=sorted(homeids),home_cities=[loc(p)['city'] for p in sorted(distinct_home)] if len(distinct_home)==1 else [],home_country=loc(home[0])['country'] if len(distinct_home)==1 else None,confirmed_home_assets=[],episodes=v1))
    truth=dict(schema='a141-truth/4',data_class='synthetic',seed=str(seed),persona=NAMES[persona],plan_blob=blob(Path(__file__).with_name('plan_r3.py').read_bytes()),library_sha256=sha(canonical(library)),home_intervals=intervals,events=events,episodes=[dict(id=e['id'],start=iso(e['start']),end=iso(e['start']+e['days']-1),destination=loc(e['place']),members=episode_ids[i]) for i,e in enumerate(plans)],expected=expects,answer_events=[dict(date=iso(a['day']),place=a['place'],action=a['action']) for a in actions],v1_limits=['burst_group_not_in_schema','answer_history_not_in_schema','home_intervals_not_in_schema','only_clean_gps_members_projected','live_photo_threshold_uncertain'],state_expectations=([{'action':'travel','expected':'visible_and_retractable','place':3},{'action':'revoke','expected':'no_silent_new_home_answer','place':3},{'action':'move','expected':'no_automatic_move_question_in_1_0','place':3}] if persona==6 else []))
    return library,truth


def observations(library,truth):
    # Input extension contains observable native burst IDs only; no episode or truth labels.
    ids={a['id']:None for a in library['assets']}
    for ev in truth['events']:
        if ev['capture_kind']=='burst':
            for k in ev['members']:ids[k]=ev['id']
    return dict(schema='a141-burst-observations/1',library_sha256=sha(canonical(library)),burst_ids=ids)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('seed',type=int);p.add_argument('--spec-pin',required=True);p.add_argument('--out',required=True,type=Path);a=p.parse_args();d,t=generate(a.seed,a.spec_pin);a.out.mkdir(parents=True,exist_ok=True)
    for name,obj in [('library',d),('truth',t),('observations',observations(d,t))]:
        raw=canonical(obj);(a.out/f'{a.seed}.{name}.json').write_bytes(raw);print(name,len(raw),sha(raw))
if __name__=='__main__':main()
