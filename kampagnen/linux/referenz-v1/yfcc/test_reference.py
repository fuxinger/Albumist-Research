import unittest
from copy import deepcopy
from reference import *

def timeline(events):
    return dict(schema="a140-timeline/1",data_class="synthetic",user="a"*64,source="synthetic",app_commit="b"*40,gazetteer_sha256="c"*64,zone_map_sha256="d"*64,tzdb_version="2026a",settings=dict(scope_year=None,trips=True,cities=True,months=True,home_album=False,main_areas=["trips","cities","months"]),events=events)
def event(i,day,lat=0,lon=0,city="s-away",tz="UTC",clock="12:00:00"):
    return dict(id="s-"+str(i),camera_time=day+"T"+clock,lat=lat,lon=lon,accuracy=16,source="synthetic",timezone=tz,city=city,country="s-country")
def result(lib):
    return dict(schema="a140-observation/1",fixture_sha256=digest(lib),app_commit="b"*40,producer="swift",analysis_complete=True,proposal_ids=[],trips=[],city_albums=[],month_albums=[],questions=[])
def trip(ids,start,end=None):return dict(members=ids,start=start,end=end or start)
class Test(unittest.TestCase):
    def compare(self,lib,o,p=None,w=None):
        return inspect(lib,encode(o),encode(o if p is None else p),w)
    def green(self,r,rule):self.assertGreater(r["checks"].get(rule,0),0);self.assertNotIn(rule,r["findings"])
    def red(self,r,rule):self.assertGreater(r["findings"].get(rule,0),0)
    def test_repeat_disjoint(self):
        lib,_=convert(encode(timeline([event(1,"2022-01-01"),event(2,"2022-01-02")])))
        o=result(lib);o["proposal_ids"]=["one"];o["trips"]=[trip(["s-1","s-2"],"2022-01-01","2022-01-02")]
        r=self.compare(lib,o);self.green(r,"TRIP_DISJOINT");self.green(r,"SECOND_ANALYSIS_IDS")
        p=deepcopy(o);p["proposal_ids"]=["other"];p["trips"].append(trip(["s-1"],"2022-01-01"))
        r=self.compare(lib,o,p);self.red(r,"TRIP_DISJOINT");self.red(r,"SECOND_ANALYSIS_IDS");self.red(r,"SECOND_ANALYSIS_GROUPS")
        self.assertIn("CONFIRMED_HOME",r["unknowns"])
    def test_date_boundary_dst(self):
        events=[event(1,"2022-02-01",tz="Pacific/Kiritimati",clock="00:30:00"),event(2,"2022-10-30",tz="Europe/Berlin",clock="02:30:00"),event(3,"2022-03-27",tz="Europe/Berlin",clock="02:30:00")]
        lib,count=convert(encode(timeline(events)));self.assertEqual(count["accepted"],1)
        self.assertEqual(strict(lib)["assets"][0]["captured_at"],"2022-01-31T10:30:00Z")
        o=result(lib);o["month_albums"]=[dict(key="2022-02",members=["s-1"])]
        self.green(self.compare(lib,o),"LOCAL_MONTH")
        o["month_albums"][0]["key"]="2022-01";self.red(self.compare(lib,o),"LOCAL_MONTH")
    def test_short_routine(self):
        lib,_=convert(encode(timeline([event(0,"2022-01-01",lon=1,city="s-home"),event(1,"2022-02-01"),event(2,"2022-03-01"),event(3,"2022-04-01")])))
        w=dict(home=["s-0"],visits=[["s-1"],["s-2"],["s-3"]]);o=result(lib);o["city_albums"]=[dict(key="s-away",members=["s-1","s-2","s-3"])]
        self.green(self.compare(lib,o,w=w),"E30-50")
        o["city_albums"]=[];o["trips"]=[trip(["s-1"],"2022-02-01")];self.red(self.compare(lib,o,w=w),"E30-50")
        self.assertIn("E30-50",self.compare(lib,o)["unknowns"])
    def test_reach_home(self):
        lib,_=convert(encode(timeline([event(1,"2022-01-01"),event(2,"2022-01-02",lon=1,city="s-home"),event(3,"2022-01-03")])))
        w=dict(home=["s-2"],visits=[["s-1"],["s-3"]]);o=result(lib);o["trips"]=[trip(["s-1"],"2022-01-01"),trip(["s-3"],"2022-01-03")]
        r=self.compare(lib,o,w=w);self.green(r,"CONFIRMED_HOME");self.green(r,"R3_REACHABILITY")
        o["trips"]=[trip(["s-1","s-2","s-3"],"2022-01-01","2022-01-03")]
        r=self.compare(lib,o,w=w);self.red(r,"CONFIRMED_HOME");self.red(r,"R3_REACHABILITY")
    def test_vacations(self):
        es=[event(0,"2022-01-01",lon=1,city="s-home")];v=[]
        for i,m in enumerate(("02","03","04","05")):
            es += [event(2*i+1,"2022-"+m+"-01"),event(2*i+2,"2022-"+m+"-06")]
            v.append(["s-"+str(2*i+1),"s-"+str(2*i+2)])
        lib,_=convert(encode(timeline(es)));w=dict(home=["s-0"],visits=v);o=result(lib)
        o["trips"]=[trip(ids,"2022-"+m+"-01","2022-"+m+"-06") for ids,m in zip(v,("02","03","04","05"))];o["questions"]=[dict(members=v[0])]
        self.green(self.compare(lib,o,w=w),"E30-52/53")
        o["questions"]=[];o["trips"].pop();self.red(self.compare(lib,o,w=w),"E30-52/53")
    def test_provenance(self):
        d=timeline([event(1,"2022-01-01")]);raw=encode(d);lib,c=convert(raw);self.assertIsNone(strict(lib)["truth"]);self.assertEqual(lib,convert(raw)[0])
        o=result(lib);o["fixture_sha256"]="0"*64
        with self.assertRaises(ValueError):self.compare(lib,o)
        d["data_class"]="public_metadata_private";d["source"]="yfcc100m";d["events"][0]["source"]="yfcc100m"
        lib,_=convert(encode(d));o=result(lib)
        with self.assertRaises(ValueError):self.compare(lib,o,w=dict(home=["s-1"],visits=[]))
if __name__=="__main__":unittest.main()
