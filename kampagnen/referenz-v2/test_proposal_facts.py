"""F12 independent positive/negative controls, never native execution."""
import unittest
import proposal_facts as f

APP='a'*40
FIX='b'*64
COMP='c'*40


def sample():
    p=dict(schema='a148-proposal-facts-plan/1',data_class='synthetic',app_commit=APP,fixture_sha256=FIX,trip_root='Trips',assets=[],city_truth={'s-town':dict(visits=2,home=False)})
    for i,c in enumerate(('s-land1','s-land1','s-land2','s-land1','s-land1',None,None)):
        p['assets'].append(dict(id='s-a%d'%i,utc_us=(i+1)*1000000,country=c,gps=c is not None,screenshot=i==6))
    def row(id,kind,title,folder,members,optional,city_key=None):
        n=len(members);return dict(id=id,kind=kind,title=title,folder=folder,members=members,optional=optional,city_key=city_key,date_range=[1000000,3000000] if id=='s-trip1' else [4000000,5000000] if id=='s-trip2' else None,cover=members[0],primary_count=n,inferred_count=len(optional))
    rows=[row('s-trip1','trip','Journey 1',['Trips','s-land1'],['s-a0','s-a1','s-a2'],['s-a5']),row('s-trip2','trip','Journey 2',['Trips','s-land1'],['s-a3','s-a4'],[]),row('s-city','city','Town',['Cities'],['s-a0','s-a3'],[],'s-town')]
    return p,dict(schema='a148-proposal-facts-observation/1',data_class='synthetic',app_commit=APP,fixture_sha256=FIX,plan_sha256=f.digest(f.canonical(p)),proposals=rows)


def run(p,o,**overrides):
    p_raw=f.canonical(p);o_raw=f.canonical(o);c=dict(schema='a148-proposal-facts-context/1',data_class='synthetic',plan_sha256=f.digest(p_raw),observation_sha256=f.digest(o_raw),evidence_kind='test_double',flags=dict.fromkeys(f.FLAGS,True));c.update(overrides)
    return f.compare(p_raw,o_raw,f.canonical(c),expected_plan_sha256=f.digest(p_raw),comparison_commit=COMP)


def codes(result,field='findings'):return {x['code'] for x in result[field]}


class Facts(unittest.TestCase):
    def test_controlled_positive(self):
        p,o=sample();r=run(p,o);self.assertEqual((r['status'],r['checks']),('PASS',23));self.assertTrue(r['not_a_gate']);self.assertEqual(r['evidence_kind'],'test_double')

    def test_same_folder_name_collision(self):
        p,o=sample();o['proposals'][1]['title']='Journey 1';self.assertIn('F12_NAME_COLLISION',codes(run(p,o)))
        o['proposals'][1]['folder']=['Trips','s-land2'];self.assertNotIn('F12_NAME_COLLISION',codes(run(p,o)))

    def test_trip_folder_shape_even_if_country_unmeasured(self):
        for folder in ([],['Wrong','s-land1'],['Trips'],['Trips','s-land1','extra']):
            p,o=sample();o['proposals'][0]['folder']=folder;flags=dict.fromkeys(f.FLAGS,True);flags['geo_truth_controlled']=False
            self.assertIn('F12_TRIP_ROOT',codes(run(p,o,flags=flags)))

    def test_tied_countries_require_reliable_chronology(self):
        p,o=sample()
        p['assets'][4]['country']='s-land2'
        row=o['proposals'][1]
        row['members'].reverse()
        row['folder']=['Trips','s-land2']
        code='F12_TRIP_COUNTRY_FOLDER'
        o['plan_sha256']=f.digest(f.canonical(p))
        self.assertIn(code,codes(run(p,o)))
        flags=dict.fromkeys(f.FLAGS,True)
        flags['exact_trip_dates']=False
        self.assertIn(code,codes(run(p,o,flags=flags),'unknown'))
        for time in (None,p['assets'][3]['utc_us']):
            p['assets'][4]['utc_us']=time
            o['plan_sha256']=f.digest(f.canonical(p))
            self.assertIn(code,codes(run(p,o),'unknown'))

    def test_country_unique_max(self):
        p,o=sample();o['proposals'][0]['folder']=['Trips','s-land2'];self.assertIn('F12_TRIP_COUNTRY_FOLDER',codes(run(p,o)))
        p['assets'][1]['country']='s-land2';o['plan_sha256']=f.digest(f.canonical(p));self.assertNotIn('F12_TRIP_COUNTRY_FOLDER',codes(run(p,o)))
        p['assets'][1]['country']=None;o['plan_sha256']=f.digest(f.canonical(p));r=run(p,o);self.assertIn('F12_TRIP_COUNTRY_FOLDER',codes(r,'unknown'));self.assertNotIn('F12_TRIP_COUNTRY_FOLDER',codes(r))

    def test_city_two_visits_and_not_home(self):
        p,o=sample();p['city_truth']['s-town'].update(visits=1,home=True);o['plan_sha256']=f.digest(f.canonical(p));self.assertTrue({'F12_CITY_TWO_VISITS','F12_CITY_NOT_HOME'}<=codes(run(p,o)))

    def test_date_both_edges_and_missing(self):
        for d in ([999999,3000000],[1000000,3000001],[1000001,3000000]):
            p,o=sample();o['proposals'][0]['date_range']=d;self.assertIn('F12_TRIP_DATE_RANGE',codes(run(p,o)))
        p,o=sample();o['proposals'][0]['date_range']=None;r=run(p,o);self.assertIn('F12_TRIP_DATE_RANGE',codes(r,'unknown'));self.assertEqual(r['status'],'UNMEASURED')

    def test_cover_and_reason(self):
        p,o=sample();o['proposals'][0].update(cover='s-a5',primary_count=4,inferred_count=0);self.assertTrue({'F12_COVER_MEMBER','F12_TRIP_REASON_COUNT','F12_INFERRED_REASON_COUNT'}<=codes(run(p,o)))

    def test_inferred_reason_absence_is_not_missing_projection(self):
        code='F12_INFERRED_REASON_COUNT'
        p,o=sample();o['proposals'][1]['inferred_count']=None
        r=run(p,o);self.assertEqual((r['status'],r['checks']),('PASS',23))
        o['proposals'][1]['inferred_count']=1
        self.assertIn(code,codes(run(p,o)))
        p,o=sample();o['proposals'][0]['inferred_count']=None
        r=run(p,o);self.assertIn(code,codes(r,'unknown'));self.assertNotIn(code,codes(r))
        p,o=sample();o['proposals'][1].update(optional=None,inferred_count=None)
        r=run(p,o);self.assertIn(code,codes(r,'unknown'));self.assertNotIn(code,codes(r))
        for flag in ('reason_projection_complete','optional_projection_complete'):
            p,o=sample();o['proposals'][1]['inferred_count']=None
            flags=dict.fromkeys(f.FLAGS,True);flags[flag]=False
            r=run(p,o,flags=flags);self.assertIn(code,codes(r,'unknown'));self.assertNotIn(code,codes(r))

    def test_optional_screenshot_and_duplicate(self):
        p,o=sample();o['proposals'][1].update(optional=['s-a5','s-a6'],inferred_count=2);self.assertTrue({'F12_OPTIONAL_NO_SCREENSHOT','F12_NO_GPS_AT_MOST_ONE_TRIP'}<=codes(run(p,o)))

    def test_required_gps(self):
        p,o=sample();o['proposals'][0].update(members=['s-a0','s-a1','s-a2','s-a5'],optional=[],primary_count=4,inferred_count=0);self.assertIn('F12_TRIP_REQUIRED_GPS',codes(run(p,o)))

    def test_missing_optional_not_empty(self):
        p,o=sample();o['proposals'][0]['optional']=None;r=run(p,o);self.assertTrue({'F12_OPTIONAL_NO_SCREENSHOT','F12_NO_GPS_AT_MOST_ONE_TRIP'}<=codes(r,'unknown'));self.assertEqual(r['status'],'UNMEASURED')

    def test_uncontrolled_and_missing_witnesses(self):
        p,o=sample();flags=dict.fromkeys(f.FLAGS,True);flags['build_verified']=False;r=run(p,o,flags=flags);self.assertEqual((r['checks'],r['status']),(0,'UNMEASURED'))
        for value in (None,[]):
            o['proposals']=value;self.assertEqual(run(p,o)['status'],'UNMEASURED')

    def test_reject_bad_bindings_and_members(self):
        for value in (['foreign'],['s-a0','s-a0']):
            p,o=sample();o['proposals'][0]['members']=value
            with self.assertRaises(ValueError):run(p,o)
        p,o=sample();o['app_commit']='d'*40
        with self.assertRaises(ValueError):run(p,o)
        p,o=sample()
        with self.assertRaises(ValueError):run(p,o,observation_sha256='0'*64)

    def test_reject_boolean_count_and_overlapping_optional(self):
        p,o=sample();o['proposals'][0]['primary_count']=True
        with self.assertRaises(ValueError):run(p,o)
        p,o=sample();o['proposals'][0]['optional']=['s-a0']
        with self.assertRaises(ValueError):run(p,o)


if __name__=='__main__':unittest.main()
