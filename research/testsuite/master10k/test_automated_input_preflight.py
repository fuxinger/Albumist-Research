import copy
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from automated_media_evidence import CHECKS, SCHEMA as EVIDENCE, POLICY, identity, canonical, sha
from automated_input_preflight import SCHEMA, CONTRACT, STATUS, verify


class Controls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        stream = io.BytesIO()
        Image.new('RGB', (12, 9), (200, 80, 20)).save(stream, 'PNG')
        self.raw = stream.getvalue()
        (self.root/'image.png').write_bytes(self.raw)
        self.rows = [dict(id='fixture', sha256=sha(self.raw), bytes=len(self.raw),
                          kind='synthetic', source='fixture-source', split='dev',
                          groups=['fixture-group'], path='image.png')]
        self.policy = dict(schema=POLICY, manual_media_review=False,
                           producers={k:[sha(k.encode())] for k in CHECKS})

    def write(self, name, obj):
        raw = canonical(obj)
        (self.root/name).write_bytes(raw)
        return dict(path=name, sha256=sha(raw))

    def inputs(self):
        keys = [identity(r) for r in self.rows]
        pp = self.write('policy.json', self.policy)
        checks = {}
        for name in CHECKS:
            producer = self.policy['producers'][name][0]
            a = dict(schema='albumist-automated-producer-receipt-v1', check=name,
                     producer_sha256=producer, passed_identities=keys)
            if name == 'privacy':
                a['privacy_basis_by_identity'] = dict.fromkeys(keys, 'publisher_nonpersonal_scope')
            p = self.write(name+'.json', a)
            checks[name] = dict(status='pass', producer_sha256=producer,
                                artifact_path=p['path'], artifact_sha256=p['sha256'])
            if name == 'privacy': checks[name]['basis'] = 'publisher_nonpersonal_scope'
        e = self.write('evidence.json', dict(schema=EVIDENCE, policy_sha256=pp['sha256'],
                       manual_media_review=False, records=[dict(identity_sha256=k,
                       checks=copy.deepcopy(checks)) for k in keys]))
        raw = canonical(dict(schema=SCHEMA, frozen=True, rows=self.rows))
        c = canonical(dict(schema=CONTRACT, scope='development-only',
                           manifest_sha256=sha(raw), evidence=e, policy=pp))
        return raw, c, sha(c)

    def run_gate(self):
        m, c, pin = self.inputs()
        return verify(m, self.root, c, pin)

    def test_valid(self):
        r = self.run_gate()
        self.assertEqual((r['status'], r['decoded']), (STATUS, 1))
        self.assertFalse(r['model_tests_authorized'])
        self.assertFalse(r['scientific_admission'])

    def test_zip(self):
        z = self.root/'archive.zip'
        with zipfile.ZipFile(z, 'w') as f: f.writestr('image.png', self.raw)
        self.rows[0].update(archive_path='archive.zip', member='image.png', archive_sha256=sha(z.read_bytes()))
        self.assertEqual(self.run_gate()['decoded'], 1)

    def test_contract_pin(self):
        m,c,_ = self.inputs()
        with self.assertRaisesRegex(ValueError, 'contract digest'): verify(m,self.root,c,'0'*64)

    def test_manifest_pin(self):
        m,c,p = self.inputs()
        with self.assertRaisesRegex(ValueError, 'contract scope'): verify(m+b' ',self.root,c,p)

    def test_holdout_no_read(self):
        self.rows[0]['split']='holdout'
        with patch('automated_input_preflight.FrozenMediaReader') as reader:
            with self.assertRaisesRegex(ValueError,'holdout prohibited'): self.run_gate()
            reader.assert_not_called()

    def test_video_no_read(self):
        self.rows[0]['kind']='video'
        with patch('automated_input_preflight.FrozenMediaReader') as reader:
            with self.assertRaisesRegex(ValueError,'decoder not supported'): self.run_gate()
            reader.assert_not_called()

    def test_wrong_bytes(self):
        (self.root/'image.png').write_bytes(b'x'*len(self.raw))
        with self.assertRaisesRegex(ValueError,'bytes/hash mismatch'): self.run_gate()

    def test_undecodable_even_with_matching_hash(self):
        raw=b'not an image';(self.root/'image.png').write_bytes(raw)
        self.rows[0].update(sha256=sha(raw),bytes=len(raw))
        with self.assertRaises(OSError): self.run_gate()

    def test_tampered_receipt(self):
        m,c,p=self.inputs();(self.root/'rights.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'evidence digest'): verify(m,self.root,c,p)

    def test_pixel_limit(self):
        with patch('automated_input_preflight.MAX_PIXELS',10):
            with self.assertRaisesRegex(ValueError,'pixel limit'): self.run_gate()

    def test_path_escape(self):
        self.rows[0]['path']='../outside.png'
        with self.assertRaisesRegex(ValueError,'outside corpus'): self.run_gate()

    def test_pdf_no_read(self):
        self.rows[0]['kind']='pdf'
        with patch('automated_input_preflight.FrozenMediaReader') as reader:
            with self.assertRaisesRegex(ValueError,'decoder not supported'): self.run_gate()
            reader.assert_not_called()

    def test_multiframe(self):
        s=io.BytesIO();a=Image.new('RGB',(12,9),'red');b=Image.new('RGB',(12,9),'blue')
        a.save(s,'GIF',save_all=True,append_images=[b],duration=100)
        raw=s.getvalue();(self.root/'image.png').write_bytes(raw)
        self.rows[0].update(sha256=sha(raw),bytes=len(raw))
        with self.assertRaisesRegex(ValueError,'multiframe unsupported'): self.run_gate()


if __name__ == '__main__': unittest.main()
