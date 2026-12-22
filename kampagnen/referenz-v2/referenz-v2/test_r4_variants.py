import tempfile
import unittest
from pathlib import Path
import r4_variants as r
import boundary_compare as b
import reference as ref
from contract_v2 import canonical

PINS=dict(app_commit='a'*40,generator_blob='b'*40,spec_blob='c'*40)


class Variants(unittest.TestCase):
    def test_all_profiles_and_sizes(self):
        totals=[]
        for i,case in enumerate(r.PROFILES):
            raw,side=r.generate(case,i,**PINS);x=r.verify(raw,side);totals.append(x['assets'])
            self.assertEqual(x['travel'],'PASS')
        self.assertEqual(totals,[33,46,41,14,12,12,3,11,12,3000,50000,148,292,29])

    def test_determinism_and_seed_range(self):
        for seed in (0,1,2**64-1):
            a=r.generate('gap-1',seed,**PINS);self.assertEqual(a,r.generate('gap-1',seed,**PINS));r.verify(*a)
        self.assertNotEqual(r.generate('gap-1',0,**PINS),r.generate('gap-1',1,**PINS))
        for seed in (-1,True,2**64):
            with self.assertRaises(ValueError):r.generate('gap-1',seed,**PINS)

    def test_wrong_expected_group_and_actor(self):
        raw,s=r.generate('gap-0',3,**PINS);t=ref.strict_json(s);t['expected_trip_proposals']=[]
        with self.assertRaises(ValueError):r.verify(raw,canonical(t))
        t=ref.strict_json(s);k=next(iter(t['assignment']));t['assignment'][k]['actor']='s-shared'
        with self.assertRaises(ValueError):r.verify(raw,canonical(t))

    def test_invalid_confirmation_and_duplicate_capture(self):
        raw,s=r.generate('shots-9',7,**PINS);d=ref.load(raw);t=ref.strict_json(s);d['truth']['confirmed_home_assets']=[]
        changed=canonical(d);t['library_sha256']=r.digest(changed)
        with self.assertRaises(ValueError):r.verify(changed,canonical(t))
        d=ref.load(raw);t=ref.strict_json(s);d['assets'][1]['captured_at']=d['assets'][0]['captured_at'];changed=canonical(d);t['library_sha256']=r.digest(changed)
        with self.assertRaises(ValueError):r.verify(changed,canonical(t))

    def test_prepared_variant_and_actual_comparator(self):
        # All supplied observations are test doubles, never native evidence.
        for profile in ('shots-1','shots-10','gap-2'):
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);files,m=r.build(profile,2**64-1,**PINS)
                for name in ('reference','truth','input','actions','obs','ctx'):(root/name).mkdir()
                for name,raw in files.items():(root/name).write_bytes(raw)
                mr=canonical(m)+b'\n';(root/'manifest.json').write_bytes(mr);row=m['cases'][0]
                inp=ref.strict_json(files['input/'+profile+'.json']);ref.obj(inp,'schema data_class test_clock assets albums settings burst_ids')
                d=ref.load(files['reference/'+profile+'.json']);t=ref.strict_json(files['truth/'+profile+'.json'])
                obs=dict(schema='a148-core-observation/1',data_class='synthetic',app_commit=PINS['app_commit'],fixture_sha256=row['fixture_sha256'],core_trips=t['expected_core_trips'],home_ids=d['truth']['home_assets'],place_proposals=[],trip_proposals=t['expected_trip_proposals'] if t['expected_trip_proposals'] is not None else [])
                def compare():
                    raw=canonical(obs);(root/'obs'/(profile+'.json')).write_bytes(raw)
                    c=dict(schema='a148-boundary-context/1',data_class='synthetic',case=profile,app_commit=PINS['app_commit'],input_sha256=row['input_sha256'],actions_sha256=row['actions_sha256'],observation_sha256=r.digest(raw),evidence_kind='test_double',flags=dict.fromkeys(b.CONTEXT.split(),True))
                    (root/'ctx'/(profile+'.json')).write_bytes(canonical(c))
                    return b.compare_panel(root,root/'obs',root/'ctx',manifest_sha256=r.digest(mr),comparison_commit='d'*40)['summary']
                self.assertEqual(compare()['statuses'],{'PASS':1})
                if profile.startswith('shots-'):obs['core_trips']=[d['truth']['episodes'][0]['members']] if profile=='shots-1' else []
                else:obs['trip_proposals']=[]
                self.assertEqual(compare()['statuses'],{'FINDING':1})


if __name__=='__main__':unittest.main()
