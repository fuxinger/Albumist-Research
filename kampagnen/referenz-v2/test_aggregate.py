import copy
import unittest
import aggregate as a

APP = 'a'*40
COMP = 'b'*40
FIX = 'c'*64
TRUTH = 'd'*64


def plan(n=2):
    return a.canonical(dict(schema='a148-block-plan/1', data_class='synthetic', app_commit=APP,
                            comparison_commit=COMP, cases=[dict(seed=str(i), fixture_sha256=FIX,
                            truth_canonical_sha256=TRUTH if i==2 else None) for i in range(1,n+1)]))


def row(i, **kw):
    d = dict(schema='a148-diff/2', seed=str(i), app_commit=APP, fixture_sha256=FIX,
             observation_canonical_sha256='e'*64, status='NO_SPECIFIED_DIFFERENCE',
             checks=3, findings={}, unknown={}, not_a_gate=True)
    if i==2: d['truth_canonical_sha256']=TRUTH
    d.update(kw)
    return d


def run(rows, p=None, pin=COMP):
    return a.aggregate(plan() if p is None else p, map(a.canonical, rows), comparison_commit=pin)


class Aggregation(unittest.TestCase):
    def test_complete_order_independent(self):
        x=run([row(1),row(2)])
        self.assertEqual(x,run([row(2),row(1)]))
        self.assertTrue(x['transport_complete']); self.assertEqual(x['compared'],2)
        self.assertEqual(x['checks'],6)

    def test_findings_and_unknown_distinct(self):
        x=run([row(1,status='FINDING',findings={'V2_RULE':2},unknown={'OTHER':1}),
               row(2,status='INCOMPLETE_OBSERVATION',unknown={'OTHER':2})])
        self.assertTrue(x['transport_complete']);self.assertEqual(x['findings'],{'V2_RULE':2})
        self.assertEqual(x['unknown'],{'OTHER':3});self.assertEqual(x['statuses'],{'FINDING':1,'INCOMPLETE_OBSERVATION':1})

    def test_missing_and_failed(self):
        x=run([dict(schema='a148-execution-failure/1',seed='1',app_commit=APP,fixture_sha256=FIX,reason='TIMEOUT')])
        self.assertFalse(x['transport_complete']);self.assertEqual(x['missing_seeds'],['2']);self.assertEqual(x['compared'],0)
        self.assertEqual(x['failures'],{'TIMEOUT':1})

    def test_duplicate_and_foreign(self):
        for rows in ([row(1),row(1)],[row(3)]):
            with self.assertRaises(ValueError):run(rows)

    def test_mixed_pins(self):
        for bad in (row(1,app_commit='f'*40),row(1,fixture_sha256='f'*64),row(2,truth_canonical_sha256='f'*64)):
            with self.assertRaises(ValueError):run([bad])
        with self.assertRaises(ValueError):run([],pin='f'*40)

    def test_invalid_claims(self):
        for bad in (row(1,findings={'X':1}),row(1,checks=True),row(1,not_a_gate=False),row(1,unknown={'X':0})):
            with self.assertRaises(ValueError):run([bad])

    def test_malformed_and_duplicate_keys(self):
        for raw in (b'{"seed":1,"seed":2}',b'{"x":NaN}',b' '*65537):
            with self.assertRaises(ValueError):a.aggregate(plan(),[raw],comparison_commit=COMP)

    def test_duplicate_plan(self):
        p=a.parse(plan(),a.MAX_MANIFEST);p['cases'].append(copy.deepcopy(p['cases'][0]))
        with self.assertRaises(ValueError):run([],p=a.canonical(p))

    def test_twenty_thousand_synthetic_records(self):
        x=run((row(i) for i in range(1,20001)),p=plan(20000))
        self.assertEqual(x['compared'],20000);self.assertEqual(x['checks'],60000)
        self.assertTrue(x['transport_complete'])


    def test_seed_string_contract_and_numeric_order(self):
        p=a.parse(plan(),a.MAX_MANIFEST)
        p['cases']=[dict(seed=s,fixture_sha256=FIX,truth_canonical_sha256=None)
                    for s in ('10','2','0','18446744073709551615')]
        self.assertEqual(run([],p=a.canonical(p))['missing_seeds'],
                         ['0','2','10','18446744073709551615'])
        for bad in (1,True,'01','-1','18446744073709551616','1.0'):
            with self.assertRaises(ValueError):run([row(1,seed=bad)])

    def test_slash_rule_code_preserved(self):
        x=run([row(1,status='FINDING',findings={'V1:E30-52/53':1}),row(2)])
        self.assertEqual(x['findings'],{'V1:E30-52/53':1})

    def test_full_manifest_with_truth_pins(self):
        p=a.parse(plan(20000),a.MAX_MANIFEST)
        for i,c in enumerate(p['cases']):
            c.update(seed=str(2**64-1-i),truth_canonical_sha256=TRUTH)
        raw=a.canonical(p)
        self.assertLessEqual(len(raw),a.MAX_MANIFEST)
        self.assertEqual(len(a.manifest(raw)[1]),20000)


if __name__=='__main__':unittest.main()
