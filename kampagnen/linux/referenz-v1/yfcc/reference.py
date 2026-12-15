"""A140 truth-free adapter and partial oracle. Private input, aggregate output."""
from __future__ import annotations
import hashlib, json, math, re, sys, itertools
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import Counter
from pathlib import Path
UTC = timezone.utc
MAX_BYTES = 16 * 1024 * 1024
MAX_ASSETS = 100000

def need(ok):
    if not ok: raise ValueError("invalid or unresolved input")
def digest(raw): return hashlib.sha256(raw).hexdigest()
def encode(x): return (json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n").encode()
def strict(raw):
    need(type(raw) is bytes and len(raw)<=MAX_BYTES)
    def pairs(xs):
        d={}
        for k,v in xs:
            need(k not in d); d[k]=v
        return d
    def bad(_): raise ValueError("nonfinite")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad)
def fields(x, keys): need(type(x) is dict and set(x)==set(keys.split()))
def hexpin(x,n=64): need(type(x) is str and re.fullmatch("[0-9a-f]{%d}"%n,x))
def ident(x): need(type(x) is str and re.fullmatch(r"s-[a-zA-Z0-9_-]{1,63}",x))
def number(x,lo,hi): need(type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi)
def local_to_utc(text,tz):
    # Unique round-trip only. DST folds/gaps and missing zone are unresolved.
    need(type(text) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?",text))
    naive=datetime.fromisoformat(text)
    if tz is None: return None
    need(type(tz) is str and len(tz)<=100 and not tz.startswith("/") and ".." not in tz)
    zone=ZoneInfo(tz); candidates={}
    for fold in (0,1):
        a=naive.replace(tzinfo=zone,fold=fold)
        u=a.astimezone(UTC)
        if u.astimezone(zone).replace(tzinfo=None)==naive:
            offset=a.utcoffset().total_seconds()
            if offset%60==0 and -840<=offset/60<=840: candidates[u]=int(offset/60)
    if len(candidates)!=1: return None
    u,offset=next(iter(candidates.items()))
    return u.isoformat().replace("+00:00","Z"),offset
def local_day(a):
    return (datetime.fromisoformat(a["captured_at"].replace("Z","+00:00"))+timedelta(minutes=a["offset_minutes"])).date()
def km(a,b):
    x,y=math.radians(a["lat"]),math.radians(b["lat"])
    z=math.sin((y-x)/2)**2+math.cos(x)*math.cos(y)*math.sin(math.radians(b["lon"]-a["lon"])/2)**2
    return 6371*2*math.asin(math.sqrt(max(0,min(1,z))))
def hours(a,b):
    return (datetime.fromisoformat(b["captured_at"].replace("Z","+00:00"))-datetime.fromisoformat(a["captured_at"].replace("Z","+00:00"))).total_seconds()/3600
def feasible(a,b):
    d=km(a["location"],b["location"])
    return hours(a,b)>=min(d/250,0.5+d/900)
def convert(raw):
    d=strict(raw); fields(d,"schema data_class user source app_commit gazetteer_sha256 zone_map_sha256 tzdb_version settings events")
    need(d["schema"]=="a140-timeline/1" and d["data_class"] in ("synthetic","public_metadata_private"))
    hexpin(d["user"]); hexpin(d["app_commit"],40); hexpin(d["gazetteer_sha256"]); hexpin(d["zone_map_sha256"])
    need(type(d["tzdb_version"]) is str and re.fullmatch(r"\d{4}[a-z]",d["tzdb_version"]))
    need(d["source"] in ("yfcc100m","synthetic") and (d["source"]=="synthetic")== (d["data_class"]=="synthetic"))
    s=d["settings"]; fields(s,"scope_year trips cities months home_album main_areas")
    need(s["scope_year"] is None or type(s["scope_year"]) is int and 1<=s["scope_year"]<=9999)
    need(all(type(s[k]) is bool for k in ("trips","cities","months","home_album")))
    need(type(s["main_areas"]) is list and all(x in ("trips","cities","months","other") for x in s["main_areas"]) and len(set(s["main_areas"]))==len(s["main_areas"]))
    need(type(d["events"]) is list and len(d["events"])<=MAX_ASSETS)
    seen=set(); assets=[]; rejected=Counter()
    for e in d["events"]:
        fields(e,"id camera_time lat lon accuracy source timezone city country")
        ident(e["id"]);need(e["id"] not in seen);seen.add(e["id"])
        need(e["source"]==d["source"])
        number(e["lat"],-90,90);number(e["lon"],-180,180)
        need(e["accuracy"] is None or type(e["accuracy"]) is int and 1<=e["accuracy"]<=16)
        for k in ("city","country"):
            if e[k] is not None: ident(e[k])
        # Only street-level Flickr precision 16 admitted for geometry. Not metres.
        if e["accuracy"]!=16: rejected["accuracy_unknown_or_coarse"]+=1;continue
        instant=local_to_utc(e["camera_time"],e["timezone"])
        if instant is None: rejected["ambiguous_or_missing_timezone"]+=1;continue
        assets.append(dict(id=e["id"],kind="photo",subtypes=[],captured_at=instant[0],offset_minutes=instant[1],location={k:e[k] for k in ("lat","lon","city","country")},ignored=False,excluded=False))
    out=dict(schema="a137-library/1",data_class="a140_truth_free_private",provenance=dict(profile="a140-yfcc",timeline_sha256=digest(raw),app_commit=d["app_commit"],gazetteer_sha256=d["gazetteer_sha256"],zone_map_sha256=d["zone_map_sha256"],tzdb_version=d["tzdb_version"],input_class=d["data_class"]),calendar="gregorian",settings=s,assets=sorted(assets,key=lambda x:x["id"]),albums=[],truth=None)
    return encode(out),dict(input=len(seen),accepted=len(assets),excluded=dict(sorted(rejected.items())))
def inspect(library, first, again, witness=None):
    """first/again are private a140-observation/1 envelopes. Witness synthetic only."""
    d=strict(library); fields(d,"schema data_class provenance calendar settings assets albums truth")
    need(d["schema"]=="a137-library/1" and d["data_class"]=="a140_truth_free_private" and d["truth"] is None)
    a={x["id"]:x for x in d["assets"]};need(len(a)==len(d["assets"]))
    dates={k:local_day(v) for k,v in a.items()}
    s=d["settings"]; scoped={k for k in a if s["scope_year"] is None or dates[k].year==s["scope_year"]}
    checks=Counter(); fails=Counter(); unknown=Counter()
    def check(rule,ok):
        checks[rule]+=1
        if not ok: fails[rule]+=1
    def members(xs):
        need(type(xs) is list and xs and all(type(k) is str and k in a for k in xs) and len(set(xs))==len(xs))
        return set(xs)
    def obs(raw,verify):
        o=strict(raw);fields(o,"schema fixture_sha256 app_commit producer analysis_complete proposal_ids trips city_albums month_albums questions")
        need(o["schema"]=="a140-observation/1" and o["fixture_sha256"]==digest(library) and o["app_commit"]==d["provenance"]["app_commit"] and o["producer"]=="swift")
        need(o["analysis_complete"] is True)
        ids=o["proposal_ids"];need(type(ids) is list and all(type(x) is str and 0<len(x)<=256 for x in ids) and len(set(ids))==len(ids))
        groups={}; used=set()
        for field in ("trips","city_albums","month_albums","questions"):
            need(type(o[field]) is list and len(o[field])<=MAX_ASSETS)
            values=[]
            for x in o[field]:
                fields(x,"members start end" if field=="trips" else "members key" if field in ("city_albums","month_albums") else "members")
                m=members(x["members"])
                if verify: check("SCOPE",m<=scoped)
                if field=="trips":
                    start,end=x["start"],x["end"]
                    need(type(start) is str and type(end) is str and re.fullmatch(r"\d{4}-\d\d-\d\d",start) and re.fullmatch(r"\d{4}-\d\d-\d\d",end))
                    from datetime import date
                    need(date.fromisoformat(start)<=date.fromisoformat(end))
                    if verify:
                        check("TRIP_DISJOINT",not used&m)
                        check("LOCAL_TRIP_DATES",all(start<=dates[k].isoformat()<=end for k in m))
                    used|=m
                elif field=="city_albums": ident(x["key"])
                elif field=="month_albums":
                    need(type(x["key"]) is str and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",x["key"]))
                    if verify: check("LOCAL_MONTH",all(dates[k].isoformat()[:7]==x["key"] for k in m))
                values.append(encode({**x,"members":sorted(m)}))
            need(len(values)==len(set(values)))
            if field in ("city_albums","month_albums"):
                need(len({x["key"] for x in o[field]})==len(values))
            groups[field]=set(values)
        if verify:
            check("CITY_SWITCH",s["cities"] or not groups["city_albums"])
            check("MONTH_SWITCH",s["months"] or not groups["month_albums"])
        return o,groups,used
    o,x,used=obs(first,True);p,y,_=obs(again,True)
    check("SECOND_ANALYSIS_IDS",set(o["proposal_ids"])==set(p["proposal_ids"]))
    check("SECOND_ANALYSIS_GROUPS",x==y)
    # No truth => no inferred home/visit assertions. Only synthetic witness tests may enable them.
    for rule in ("E30-50","E30-52/53","CONFIRMED_HOME","R3_REACHABILITY"):unknown[rule]+=1
    if witness is not None:
        need(d["provenance"]["input_class"]=="synthetic")
        fields(witness,"home visits")
        home=members(witness["home"]);check("CONFIRMED_HOME",not home&used);unknown.pop("CONFIRMED_HOME")
        visits=[members(v) for v in witness["visits"]];need(len(visits)<=10 and all(not v&home for v in visits))
        need(sum(map(len,visits))==len(set().union(*visits)))
        ordered=sorted(visits,key=lambda v:min(dates[k] for k in v))
        starts=[min(dates[k] for k in v) for v in ordered];ends=[max(dates[k] for k in v) for v in ordered]
        tripsets=[set(t["members"]) for t in o["trips"]]
        for i,j in itertools.combinations(range(len(ordered)),2):
            left,right=ordered[i],ordered[j]
            last=max(a[k]["captured_at"] for k in left);begin=min(a[k]["captured_at"] for k in right)
            # compare parsed UTC instants (fractional seconds may differ lexically)
            instant=lambda k: datetime.fromisoformat(a[k]["captured_at"].replace("Z","+00:00"))
            tail=[a[k] for k in left if instant(k)==max(map(instant,left))]
            head=[a[k] for k in right if instant(k)==min(map(instant,right))]
            if any(ends[i]<dates[k]<starts[j] and all(feasible(v,a[k]) for v in tail) and all(feasible(a[k],v) for v in head) for k in home):
                check("R3_REACHABILITY",not any(t&left and t&right for t in tripsets));unknown.pop("R3_REACHABILITY",None)
        for idx in itertools.combinations(range(len(ordered)),3):
            sets=[ordered[i] for i in idx]; allm=set().union(*sets)
            if (all((ends[i]-starts[i]).days<3 for i in idx) and all(ends[i]<starts[j] for i,j in zip(idx,idx[1:])) and (ends[idx[-1]]-starts[idx[0]]).days<365 and all(km(a[k]["location"],a[l]["location"])<4.99 for k,l in itertools.combinations(allm,2))):
                cities={a[k]["location"]["city"] for k in allm}
                if len(cities)==1 and None not in cities and s["cities"]:
                    city=next(iter(cities));check("E30-50",not allm&used and any(t["key"]==city and allm<=set(t["members"]) for t in o["city_albums"]));unknown.pop("E30-50",None)
        # Long independent vacation witnesses are supplied ONLY by synthetic fixture authors.
        long=[v for i,v in enumerate(ordered) if (ends[i]-starts[i]).days>=3]
        if long and s["trips"]:
            check("E30-52/53",all(any(v<=t for t in tripsets) for v in long))
            if len(long)>=4 and (max(ends)-min(starts)).days<365 and all(km(a[k]["location"],a[l]["location"])<4.99 for k,l in itertools.combinations(set().union(*long),2)):
                check("E30-52/53",any(set(q["members"])&set().union(*long) for q in o["questions"]))
            unknown.pop("E30-52/53",None)
    agreement={}
    for k in x:
        union=x[k]|y[k];agreement[k]={"matching":len(x[k]&y[k]),"union":len(union),"jaccard":len(x[k]&y[k])/len(union) if union else None}
    return dict(schema="a140-diff/1",fixture_sha256=digest(library),status="FINDING" if fails else "NO_SPECIFIED_DIFFERENCE",checks=dict(sorted(checks.items())),findings=dict(sorted(fails.items())),unknowns=dict(sorted(unknown.items())),repeat_agreement=agreement,not_a_gate=True)
def main():
    # Raw converted library is intentionally private. No row or error text printed.
    import argparse
    p=argparse.ArgumentParser();p.add_argument("timeline",type=Path);p.add_argument("--private-output",type=Path,required=True);p.add_argument("--first",type=Path);p.add_argument("--again",type=Path);z=p.parse_args()
    try:
        need(bool(z.first)==bool(z.again));need(not z.private_output.exists())
        raw=z.timeline.read_bytes();lib,count=convert(raw)
        import os
        fd=os.open(z.private_output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as f:f.write(lib)
        result=inspect(lib,z.first.read_bytes(),z.again.read_bytes()) if z.first else None
        print(json.dumps({"conversion":count,"fixture_sha256":digest(lib),"comparison":result},sort_keys=True));return int(result is not None and result["status"]=="FINDING")
    except (ValueError,TypeError,KeyError,OSError,OverflowError): print('{"status":"INVALID_OR_UNRESOLVED"}',file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
