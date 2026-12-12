import copy
import unittest
from verified_controls import encode, pin, sha, mac, verify_release, release_dependencies

KEYS = dict(worker=b'w'*32, reviewer=b'r'*32, publisher=b'p'*32)
ATTEMPT = 'a'*32


def signed(role, body):
    return dict(body=body, mac=mac(role,body,KEYS[role]))


def fixture(rows=None):
    config = dict(schema='synthetic-control-ids-v1',controls=['first','second'])
    spec = dict(id='parent',purpose='fixture',code='a'*64,input='b'*64,config=pin(config),deps=[],scope='synthetic-technical-only')
    ident = dict(task=spec['id'],attempt=ATTEMPT,spec=pin(spec))
    rows = rows if rows is not None else [dict(id=i,outcome='PASS') for i in config['controls']]
    raw = encode(dict(ident,schema='synthetic-control-results-v1',controls=rows))
    worker = signed('worker',dict(ident,artifact=sha(raw),outcome='PASS' if all(r['outcome']=='PASS' for r in rows) else 'FAIL'))
    reviewer = signed('reviewer',dict(ident,worker=pin(worker),artifact=sha(raw),decision='ACCEPT'))
    publisher = signed('publisher',dict(ident,worker=pin(worker),reviewer=pin(reviewer),artifact=sha(raw),status='READBACK_MATCH'))
    return [spec,ATTEMPT,config,raw,worker,reviewer,publisher,KEYS]


class Controls(unittest.TestCase):
    def reject(self, args):
        with self.assertRaises((ValueError,TypeError)): verify_release(*args)
    def test_valid(self):
        self.assertEqual(verify_release(*fixture())['outcome'],'PASS')
    def test_failure_retained(self):
        a=fixture([dict(id='first',outcome='PASS'),dict(id='second',outcome='FAIL')]); self.assertEqual(verify_release(*a)['outcome'],'FAIL')
    def test_shortened(self): self.reject(fixture([dict(id='first',outcome='PASS')]))
    def test_duplicate(self): self.reject(fixture([dict(id='first',outcome='PASS')]*2))
    def test_foreign(self): self.reject(fixture([dict(id='first',outcome='PASS'),dict(id='foreign',outcome='PASS')]))
    def test_invalid_outcome(self): self.reject(fixture([dict(id='first',outcome='PASS'),dict(id='second',outcome='OK')]))
    def test_wrong_config(self):
        a=fixture(); a[2]['controls'].reverse(); self.reject(a)
    def test_attempt_replay(self):
        a=fixture(); a[1]='b'*32; self.reject(a)
    def test_spec_replay(self):
        a=fixture(); a[0]['input']='c'*64; self.reject(a)
    def test_raw_tamper(self):
        a=fixture(); a[3]+=b' '; self.reject(a)
    def test_duplicate_json(self):
        a=fixture(); a[3]=b'{"schema":"a","schema":"b"}'; self.reject(a)
    def test_worker_mac(self):
        a=fixture(); a[4]['mac']='0'*64; self.reject(a)
    def test_reviewer_mac(self):
        a=fixture(); a[5]['mac']='0'*64; self.reject(a)
    def test_publisher_mac(self):
        a=fixture(); a[6]['mac']='0'*64; self.reject(a)
    def test_role_swap(self):
        a=fixture(); a[5]['mac']=mac('worker',a[5]['body'],KEYS['worker']); self.reject(a)
    def test_shared_keys(self):
        a=fixture(); a[7]=dict(KEYS,reviewer=KEYS['worker']); self.reject(a)
    def test_valid_mac_wrong_review(self):
        a=fixture(); a[5]=signed('reviewer',dict(a[5]['body'],decision='REJECT')); self.reject(a)
    def test_valid_mac_wrong_readback(self):
        a=fixture(); a[6]=signed('publisher',dict(a[6]['body'],artifact='0'*64)); self.reject(a)
    def test_valid_mac_false_pass(self):
        a=fixture([dict(id='first',outcome='FAIL'),dict(id='second',outcome='PASS')]); a[4]=signed('worker',dict(a[4]['body'],outcome='PASS')); self.reject(a)
    def test_dependency_gate(self):
        a=fixture(); exp={'parent':tuple(a[:3])}; proof={'parent':tuple(a[3:7])}; child=dict(deps=['parent'])
        self.assertTrue(release_dependencies(child,exp,proof,KEYS))
        self.assertFalse(release_dependencies(child,exp,{},KEYS))
        self.assertTrue(release_dependencies(dict(deps=[]),exp,{},KEYS))
    def test_dependency_tamper_after_verification(self):
        a=fixture(); exp={'parent':tuple(a[:3])}; proof={'parent':tuple(a[3:7])}; child=dict(deps=['parent'])
        self.assertTrue(release_dependencies(child,exp,proof,KEYS)); proof['parent'][2]['mac']='0'*64
        self.assertFalse(release_dependencies(child,exp,proof,KEYS))
    def test_failed_dependency(self):
        a=fixture([dict(id='first',outcome='FAIL'),dict(id='second',outcome='PASS')]); self.assertFalse(release_dependencies(dict(deps=['parent']),{'parent':tuple(a[:3])},{'parent':tuple(a[3:7])},KEYS))
    def test_wrong_parent(self):
        a=fixture(); self.assertFalse(release_dependencies(dict(deps=['other']),{'other':tuple(a[:3])},{'other':tuple(a[3:7])},KEYS))


if __name__=='__main__': unittest.main()
