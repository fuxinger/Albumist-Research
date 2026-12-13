import copy
import json
import tempfile
import unittest
from pathlib import Path
from automated_media_evidence import CHECKS, SCHEMA, POLICY, canonical, identity, sha, validate


class Controls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.rows = [dict(id=str(i), sha256=sha(bytes([i])), bytes=1,
                          kind='natural_photo', source='fixture-h' if i == 2 else 'fixture-d',
                          split=s, groups=[str(i)])
                     for i,s in enumerate(('dev','validation','holdout'))]
        self.keys = [identity(x) for x in self.rows]
        self.policy = dict(schema=POLICY, manual_media_review=False,
                           producers={k:[sha(k.encode())] for k in CHECKS})
        self.pp = self.write('policy.json', self.policy)
        checks = {}
        for k in CHECKS:
            producer = self.policy['producers'][k][0]
            a = dict(schema='albumist-automated-producer-receipt-v1', check=k,
                     producer_sha256=producer, passed_identities=self.keys)
            if k == 'privacy':
                a['privacy_basis_by_identity'] = dict.fromkeys(self.keys,'publisher_nonpersonal_scope')
            p = self.write(k+'.json',a)
            checks[k] = dict(status='pass',producer_sha256=producer,
                             artifact_path=p['path'],artifact_sha256=p['sha256'])
            if k == 'privacy': checks[k]['basis']='publisher_nonpersonal_scope'
        self.e = dict(schema=SCHEMA,policy_sha256=self.pp['sha256'],manual_media_review=False,
                      records=[dict(identity_sha256=k,checks=copy.deepcopy(checks)) for k in self.keys])

    def write(self, name, obj):
        raw=canonical(obj);(self.root/name).write_bytes(raw)
        return dict(path=name,sha256=sha(raw))

    def run_gate(self):
        return validate(self.rows,self.root,self.write('evidence.json',self.e),self.pp)

    def reject(self, msg):
        with self.assertRaisesRegex(ValueError,msg): self.run_gate()

    def test_valid(self):
        r=self.run_gate();self.assertEqual(r['rows'],3)
        self.assertFalse(r['model_tests_authorized']);self.assertFalse(r['scientific_admission'])
    def test_missing_row(self):
        self.e['records'].pop();self.reject('coverage')
    def test_duplicate_row(self):
        self.e['records'][1]=self.e['records'][0];self.reject('identity mismatch')
    def test_rebound_media(self):
        self.rows[0]['sha256']='f'*64;self.reject('identity mismatch')
    def test_uncertain_privacy(self):
        self.e['records'][0]['checks']['privacy']['status']='uncertain';self.reject('unresolved')
    def test_detector_silence(self):
        self.e['records'][0]['checks']['privacy']['basis']='no_detections';self.reject('privacy basis')
    def test_privacy_basis_mismatch(self):
        self.e['records'][0]['checks']['privacy']['basis']='verified_consent_scope';self.reject('basis binding')
    def test_untrusted_producer(self):
        self.e['records'][0]['checks']['rights']['producer_sha256']='a'*64;self.reject('untrusted')
    def test_wrong_artifact(self):
        self.e['records'][0]['checks']['rights']['artifact_path']='privacy.json';self.reject('digest')
    def test_modified_artifact(self):
        (self.root/'rights.json').write_text('{}');self.reject('digest')
    def test_wrong_policy(self):
        self.e['policy_sha256']='0'*64;self.reject('scope')
    def test_policy_tamper(self):
        (self.root/'policy.json').write_text('{}');self.reject('digest')
    def test_path_escape(self):
        self.e['records'][0]['checks']['rights']['artifact_path']='../rights.json';self.reject('invalid evidence pin')
    def test_manual_review(self):
        self.e['manual_media_review']=True;self.reject('scope')
    def test_missing_reference(self):
        del self.e['records'][0]['checks']['reference'];self.reject('check coverage')
    def test_artifact_not_bound_to_row(self):
        a=json.loads((self.root/'rights.json').read_text());a['passed_identities']=self.keys[1:]
        p=self.write('rights.json',a)
        for x in self.e['records']:x['checks']['rights']['artifact_sha256']=p['sha256']
        self.reject('receipt binding')

if __name__ == '__main__': unittest.main()
