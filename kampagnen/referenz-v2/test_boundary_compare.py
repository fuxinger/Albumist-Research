import copy
import tempfile
import unittest
from pathlib import Path
from hashlib import sha256
import boundary_compare as b
import prepare_panel as p
import reference as ref
from contract_v2 import canonical

PINS=dict(app_commit='a'*40,generator_blob='b'*40,spec_blob='c'*40)
COMP='d'*40


class Boundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        cls.root=Path(cls.tmp.name)/'panel';cls.root.mkdir()
        for name in b.FIELDS:(cls.root/name).mkdir()
        cls.files,cls.manifest=p.build(**PINS)
        for name,raw in cls.files.items():(cls.root/name).write_bytes(raw)
        cls.raw=canonical(cls.manifest)+b'\n';(cls.root/'manifest.json').write_bytes(cls.raw)
        cls.sha=sha256(cls.raw).hexdigest();cls.rows={r['case']:r for r in cls.manifest['cases']}

    def setUp(self):
        self.out=tempfile.TemporaryDirectory();self.addCleanup(self.out.cleanup)
        self.obs=Path(self.out.name)/'obs';self.ctx=Path(self.out.name)/'ctx';self.obs.mkdir();self.ctx.mkdir()

    def double(self,case):
        # Explicit test double, NOT an independent Swift observation.
        row=self.rows[case];d=ref.load(self.files['reference/'+case+'.json']);t=ref.strict_json(self.files['truth/'+case+'.json'])
        return dict(schema='a148-core-observation/1',data_class='synthetic',app_commit=PINS['app_commit'],fixture_sha256=row['fixture_sha256'],core_trips=t['expected_core_trips'],home_ids=d['truth']['home_assets'],place_proposals=[],trip_proposals=t['expected_trip_proposals'] if t['expected_trip_proposals'] is not None else [])

    def write(self,case,o=None,**flags):
        if o is None:o=self.double(case)
        raw=canonical(o);(self.obs/(case+'.json')).write_bytes(raw);r=self.rows[case]
        context=dict(schema='a148-boundary-context/1',data_class='synthetic',case=case,app_commit=PINS['app_commit'],input_sha256=r['input_sha256'],actions_sha256=r['actions_sha256'],observation_sha256=b.digest(raw),evidence_kind='test_double',flags=dict(dict.fromkeys(b.CONTEXT.split(),True),**flags))
        (self.ctx/(case+'.json')).write_bytes(canonical(context))

    def run_panel(self):return b.compare_panel(self.root,self.obs,self.ctx,manifest_sha256=self.sha,comparison_commit=COMP)
    def record(self,case):return next(r for r in self.run_panel()['records'] if r['case']==case)

    def test_missing_exports_are_failures(self):
        x=self.run_panel();self.assertEqual(x['summary']['failures'],{'MISSING_EXPORT':18});self.assertEqual(x['summary']['checks'],0)

    def test_complete_double_not_native(self):
        for case in self.rows:self.write(case)
        x=self.run_panel();self.assertEqual(x['summary']['evidence_kinds'],{'test_double':18});self.assertFalse(x['summary']['findings']);self.assertGreater(x['summary']['checks'],0)
        self.assertEqual(x['summary']['statuses'],{'UNMEASURED':8,'PASS':10});self.assertEqual(x,self.run_panel())

    def test_unnamed_extra_split_merge(self):
        c='unnamed-three';o=self.double(c);o['trip_proposals']=[sum(o['trip_proposals'],[])];o['place_proposals']=[o['trip_proposals'][0]];self.write(c,o)
        self.assertEqual(set(self.record(c)['findings']),{'EXACT_TRAVEL_PROPOSALS_DIFFER','UNNAMED_PLACE_ALBUM'})

    def test_core_boundary_independent_of_proposals(self):
        for case in ('four','five'):
            o=self.double(case);d=ref.load(self.files['reference/'+case+'.json']);o['core_trips']=[d['truth']['episodes'][0]['members']] if case=='four' else []
            self.write(case,o);self.assertEqual(self.record(case)['findings'],['CORE_FOUR_FIVE_BOUNDARY'])
            self.write(case,o,core_config_five=False);self.assertEqual(self.record(case)['status'],'UNMEASURED')

    def test_sparse_home_wrong_classification(self):
        c='sparse-home';o=self.double(c);d=ref.load(self.files['reference/'+c+'.json']);o['home_ids'].append(d['truth']['episodes'][0]['members'][0]);self.write(c,o)
        self.assertIn('TRAVEL_PHOTO_CLASSIFIED_HOME',self.record(c)['findings'])
        self.write(c,o,classification_complete=False);self.assertEqual(self.record(c)['status'],'UNMEASURED')

    def test_r2_and_missing_scope_not_pass(self):
        self.write('gap-three',r2_active=False);r=self.record('gap-three');self.assertEqual(r['status'],'UNMEASURED');self.assertFalse(r['findings']);self.assertIn('EXACT_TRAVEL_PROPOSALS_DIFFER_UNMEASURED',r['unknown'])
        self.write('gap-three');(self.ctx/'gap-three.json').unlink();self.assertEqual(self.record('gap-three')['unknown'],['CONTEXT_MISSING'])

    def test_shared_membership_projection_only(self):
        c='multi-target';o=self.double(c);t=ref.strict_json(self.files['truth/'+c+'.json']);k=next(k for k,e in t['events'].items() if e['role']=='shared');o['trip_proposals'][0].append(k);self.write(c,o);self.assertEqual(self.record(c)['status'],'PASS')
        o['trip_proposals'].append([k]);self.write(c,o);self.assertEqual(self.record(c)['unknown'],['SHARED_ONLY_GROUP_UNSPECIFIED'])
        o['trip_proposals'][0].append(o['home_ids'][0]);self.write(c,o);self.assertIn('HOME_PHOTO_IN_TRIP_ALBUM',self.record(c)['findings'])

    def test_action_plan_is_not_execution(self):
        self.write('lifecycle');self.assertEqual(self.record('lifecycle')['unknown'],['NATIVE_ACTION_TRACE_REQUIRED'])

    def test_binding_and_foreign_ids(self):
        c='gap-home';self.write(c);o=self.double(c);o['home_ids']=[];(self.obs/(c+'.json')).write_bytes(canonical(o));self.assertEqual(self.record(c)['reason'],'INVALID_CONTEXT')
        o['home_ids']=['s-foreign'];self.write(c,o);self.assertEqual(self.record(c)['reason'],'INVALID_EXPORT')

    def test_plan_and_file_tampering(self):
        with self.assertRaises(ValueError):b.load_plan(self.root,'f'*64)
        path=self.root/'input/four.json';old=path.read_bytes()
        try:
            path.write_bytes(old+b' ')
            with self.assertRaises(ValueError):self.run_panel()
        finally:path.write_bytes(old)


if __name__=='__main__':unittest.main()
