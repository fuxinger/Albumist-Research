import os
import tempfile
import unittest
from pathlib import Path
from hashlib import sha256
import aggregate as a
import reference as ref
import block_compare as b
from test_native_bridge import APP, COMP, read_pinned


class Block(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
        for p in ('fixtures','exports'): (self.root/p).mkdir()
        raw=read_pinned(os.environ['A148_ORIGINAL_LIBRARY'],'83c889a1afaa6795ad9c1dacb7a3d0839c0de199')
        base=ref.strict_json(read_pinned(os.environ['A148_ORIGINAL_RESULT'],'7a875b39275e904e74bf18cf5f56f645b3aaec0b'))
        self.fixture=self.root/'fixtures/2.json';self.fixture.write_bytes(raw)
        self.export=self.root/'exports/2.json';self.obs=dict(schema='a148-observation/2',data_class='synthetic',app_commit=APP,base=base,trip_details=None,question_details=None,country_folders=None,ring_ids=None)
        self.export.write_bytes(a.canonical(self.obs));self.plan=dict(schema='a148-block-plan/1',data_class='synthetic',app_commit=APP,comparison_commit=COMP,cases=[dict(seed='2',fixture_sha256=sha256(raw).hexdigest(),truth_canonical_sha256=None)])

    def run_block(self):return b.compare_block(a.canonical(self.plan),self.root,comparison_commit=COMP)[1]

    def test_original_real_stack(self):
        x=self.run_block();self.assertTrue(x['transport_complete']);self.assertEqual(x['findings'],{'V1:E30-50':3});self.assertEqual(x['compared'],1)

    def test_missing_export_not_pass(self):
        self.export.unlink();x=self.run_block();self.assertFalse(x['transport_complete']);self.assertEqual(x['failures'],{'MISSING_EXPORT':1})

    def test_invalid_export_not_pass(self):
        for raw in (b'{"schema":1,"schema":2}',b'{}',a.canonical(dict(self.obs,app_commit='f'*40))):
            self.export.write_bytes(raw);x=self.run_block();self.assertFalse(x['transport_complete']);self.assertEqual(x['failures'],{'INVALID_EXPORT':1})

    def test_plan_input_tamper_aborts(self):
        self.fixture.write_bytes(self.fixture.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.run_block()

    def test_mixed_comparison_pin(self):
        self.plan['comparison_commit']='f'*40
        with self.assertRaises(ValueError):self.run_block()

if __name__=='__main__':unittest.main()
