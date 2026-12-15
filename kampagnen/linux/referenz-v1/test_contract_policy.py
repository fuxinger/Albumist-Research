import unittest
from datetime import date, datetime, timedelta, timezone
from contract_policy import home_days, home_observations, separated, aliased_home_keys, minimum_hours, leg_possible


def episode(start='2024-01-01', end='2024-01-04', city='s-X', purpose='vacation', answer='none', members=()):
    return dict(start=start, end=end, destination={'city': city}, purpose=purpose, answer=answer,members=list(members))


def asset(id, t, lat=0, lon=0):
    return dict(id=id,captured_at=t,kind='photo',subtypes=[],location=dict(lat=lat,lon=lon))


class ContractTests(unittest.TestCase):
    def test_strict_gap(self):
        a, b = episode(members=['a']), episode('2024-01-07', '2024-01-10', members=['b'])
        assets={'a':asset('a','2024-01-04T12:00:00Z'),'b':asset('b','2024-01-07T12:00:00Z')}
        for days, result in [(set(), False), ({date(2024,1,4)}, False), ({date(2024,1,7)}, False), ({date(2024,1,5)}, True)]:
            with self.subTest(days=days):
                evidence=[(d,asset('h',d.isoformat()+'T12:00:00Z')) for d in days]
                self.assertEqual(separated(a,b,evidence,assets),result)
                self.assertEqual(separated(b,a,evidence,assets),result)
    def test_home_evidence(self):
        a = asset('s-p','2024-01-05T12:00:00Z')
        d = {'assets':[a], 'truth':{'home_assets':['s-p']}}
        dates={'s-p':date(2024,1,5)}
        self.assertEqual(home_days(d,dates,{'s-p'}),set(dates.values()))
        self.assertEqual(home_days(d,dates,set()),set())
        self.assertEqual(home_observations(d,dates,{'s-p'}),[(date(2024,1,5),a)])
        for mutation in ({'kind':'video'},{'subtypes':['screenshot']},{'location':None}):
            d['assets']=[a|mutation]
            self.assertEqual(home_days(d,dates,{'s-p'}),set())
    def test_alias_only_random_profile_and_away(self):
        d={'provenance':{'profile':'random-library'},'truth':{'home_cities':['s-X'], 'episodes':[episode()]}}
        self.assertEqual(aliased_home_keys(d),{'s-X'})
        for profile in ('handwritten','z207-stratified'):
            d['provenance']['profile']=profile
            self.assertEqual(aliased_home_keys(d),set())
        d['provenance']['profile']='random-library'
        d['truth']['episodes']=[episode(city='s-Y'),episode(purpose='everyday'),episode(answer='home')]
        self.assertEqual(aliased_home_keys(d),set())
    def test_leg_boundaries(self):
        a=asset('a','2024-01-01T00:00:00Z'); b=asset('b','2024-01-01T00:00:00Z',0,1)
        for lon in (1,150):
            b['location']['lon']=lon
            h=minimum_hours(a['location'],b['location'])
            for shift, ok in [(-1,False),(1,True)]:
                b['captured_at']=(datetime(2024,1,1,tzinfo=timezone.utc)+timedelta(hours=h,seconds=shift)).isoformat().replace('+00:00','Z')
                self.assertEqual(leg_possible(a,b),ok)
        self.assertFalse(leg_possible(b,a))
    def test_both_legs_and_tie(self):
        a=episode(end='2024-01-04',members=['a']);b=episode('2024-01-06','2024-01-10',members=['b'])
        h=asset('h','2024-01-05T18:00:00Z'); ev=[(date(2024,1,5),h)]
        assets={'a':asset('a','2024-01-04T23:59:00Z'),'b':asset('b','2024-01-06T09:00:00Z',0,150)}
        self.assertFalse(separated(a,b,ev,assets))
        assets['b']['captured_at']='2024-01-06T18:00:00Z';self.assertTrue(separated(a,b,ev,assets))
        assets['a']=asset('a','2024-01-04T23:59:00Z',0,179);self.assertFalse(separated(a,b,ev,assets))
        assets['a']=asset('a','2024-01-04T23:59:00Z');assets['tie']=asset('tie','2024-01-06T18:00:00Z',0,179)
        b['members'].append('tie');self.assertTrue(separated(a,b,ev,assets))
        assets['b']['captured_at']=assets['tie']['captured_at']='2024-01-06T14:00:00Z';self.assertFalse(separated(a,b,ev,assets))
    def test_three_original_witnesses(self):
        # Endpoint and home coordinates/times projected directly from pinned synthetic fixtures.
        cases=[('2024-03-09T18:15:00Z',40.8518862378728,14.267884092930116,'2024-03-11T18:00:00Z',52.51992615882142,13.40488130474434,'2024-03-12T09:00:00Z',-33.86884257994969,151.20942982690548),
               ('2024-11-11T16:24:00Z',64.1466743801653,-21.942363922173758,'2024-11-13T18:00:00Z',47.377111282788356,8.541726265916491,'2024-11-14T09:00:00Z',-33.868854437657205,151.20910136483468),
               ('2025-04-10T13:56:00Z',48.44109698514599,5.938408409895013,'2025-04-12T18:00:00Z',47.376985698886095,8.54144052458255,'2025-04-13T09:00:00Z',-33.86860057491915,151.2089929593686)]
        for ta,xa,ya,th,xh,yh,tb,xb,yb in cases:
            a,h,b=asset('a',ta,xa,ya),asset('h',th,xh,yh),asset('b',tb,xb,yb)
            self.assertTrue(leg_possible(a,h));self.assertFalse(leg_possible(h,b))
            self.assertFalse(separated(episode(ta[:10],ta[:10],members=['a']),episode(tb[:10],tb[:10],members=['b']),[(date.fromisoformat(th[:10]),h)],{'a':a,'b':b}))

if __name__ == '__main__': unittest.main()
