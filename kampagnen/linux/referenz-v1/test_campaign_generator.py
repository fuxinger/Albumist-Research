"""Local synthetic-only checks. Swift stand-alone probe is not the App export."""
import argparse, json, math, subprocess, tempfile, unittest
from pathlib import Path
import campaign_generator as g

SEEDS=(7,22,116,188395,175182,230,582,967,1667,1830,16314)
# Existing real Swift exports at Research main 89cf96e; remove only provenance pins,
# round coordinates to 1e-8 degree. FNV is a diagnostic checksum, not a byte hash.
EXPORTED={7:'f5a8a8c401af4462',22:'afa1baaeaddbd90b',116:'15a914d29a34242b'}
COUNTS={7:(794,252,7,[11,9,104],18,4),22:(1127,1028,2,[14,15,9],31,4),116:(1053,328,11,[],36,18),188395:(1804,984,10,[],16,3),175182:(2440,2016,6,[737,10],25,2),230:(1432,999,7,[],44,14),582:(2402,2014,9,[729],17,8),967:(1434,1005,8,[14],15,4),1667:(2420,2016,9,[596,24,7,302],43,20),1830:(1524,747,7,[377,21,6,13],29,18),16314:(1433,744,9,[339,279,26],13,10)}
PINS={'app_commit','generator_blob','fixture_blob'}


def normalized(x):
    if isinstance(x,list):return [normalized(v) for v in x]
    if isinstance(x,dict):return {k:math.floor(v*1e8+.5) if k in ('lat','lon') else normalized(v) for k,v in sorted(x.items()) if k not in PINS}
    return x


def fingerprint(x):
    h=14695981039346656037
    for b in g.canonical(normalized(x)):h=((h^b)*1099511628211)&g.MASK
    return f'{h:016x}'


def compare(actual,expected,path='',stats=None):
    if stats is None:stats={'coordinates':0,'nonidentical_coordinates':0,'max_abs_coordinate_delta':0.}
    if path.rsplit('.',1)[-1] in ('lat','lon'):
        delta=abs(actual-expected);stats['coordinates']+=1;stats['nonidentical_coordinates']+=actual!=expected;stats['max_abs_coordinate_delta']=max(stats['max_abs_coordinate_delta'],delta)
        if delta>1e-12:raise AssertionError((path,actual,expected))
    elif isinstance(actual,dict):
        if actual.keys()!=expected.keys():raise AssertionError((path,'keys'))
        for k in actual:compare(actual[k],expected[k],path+'.'+k,stats)
    elif isinstance(actual,list):
        if len(actual)!=len(expected):raise AssertionError((path,'length'))
        for i,(a,b) in enumerate(zip(actual,expected)):compare(a,b,path+f'[{i}]',stats)
    elif type(actual)!=type(expected) or actual!=expected:raise AssertionError((path,actual,expected))
    return stats


class PortTests(unittest.TestCase):
    def test_swift_rng_trace(self):
        r=g.RNG(0);self.assertEqual(r.below(24),21);self.assertTrue(r.boolean());self.assertTrue(r.boolean());self.assertEqual(r.real(80,250,True),245.04993628615085);self.assertEqual(r.real(0,360),287.2887586744326);self.assertEqual(r.shuffled(range(5)),[1,0,4,3,2])
    def test_counts(self):
        for seed,expected in COUNTS.items():
            with self.subTest(seed=seed):
                d=g.generate(seed);s=g.summary(d);self.assertEqual(tuple(s[k] for k in ('assets','home','trips','albums','no_gps','screens')),expected)
    def test_existing_swift_exports(self):
        for s,h in EXPORTED.items():self.assertEqual(fingerprint(g.generate(s)),h)
    def test_repeatable(self):
        for s in SEEDS:self.assertEqual(g.canonical(g.generate(s)),g.canonical(g.generate(s)))
    def test_memberships(self):
        for s in SEEDS:
            d=g.generate(s);ids={a['id'] for a in d['assets']};self.assertEqual(len(ids),len(d['assets']));seen=set(d['truth']['home_assets'])
            for e in d['truth']['episodes']:
                m=set(e['members']);self.assertTrue(m and m<=ids and not seen&m);seen|=m
            for a in d['albums']:self.assertTrue(set(a['members'])<=ids)
    def test_invalid_seed(self):
        for s in (-1,2**63,True,'7'):
            with self.assertRaises(ValueError):g.generate(s)
    def test_standalone_swift(self):
        here=Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            binary=Path(tmp)/'probe';subprocess.run(['swiftc','-O',str(here/'standalone_swift_probe.swift'),'-o',str(binary)],check=True,timeout=60)
            result=subprocess.run([str(binary),*map(str,SEEDS)],check=True,capture_output=True,timeout=90).stdout
        rows=[json.loads(line) for line in result.splitlines()];self.assertEqual([int(d['provenance']['seed']) for d in rows],list(SEEDS))
        total={'coordinates':0,'nonidentical_coordinates':0,'max_abs_coordinate_delta':0.}
        for d in rows:
            p=g.generate(int(d['provenance']['seed']));p['provenance']=d['provenance'];stats=compare(d,p)
            total['coordinates']+=stats['coordinates'];total['nonidentical_coordinates']+=stats['nonidentical_coordinates'];total['max_abs_coordinate_delta']=max(total['max_abs_coordinate_delta'],stats['max_abs_coordinate_delta'])
        print('standalone Swift semantic comparison:',total)


if __name__=='__main__':unittest.main()
