"""Synthetic end-to-end seal/export tests; no external data."""
import hashlib,json,os,tempfile,unittest
from pathlib import Path
from test_compact import make,row,KEY,ForwardOnly
from private_export import scan_and_seal,export,verify_export,FILES
from compact import Invalid,Limit

IK=b'i'*32
PINS=dict(app_commit='a'*40,gazetteer_sha256='b'*64,zone_map_sha256='c'*64,tzdb_version='2024a') # synthetic only
SETTINGS=dict(scope_year=None,trips=True,cities=True,months=False,home_album=False,main_areas=['cities','trips'])

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
        make(self.p/'source',[row(1,uid='a',t='2024-01-01 01:00:00.123456'),row(2,uid='a',t='2024-06-29 01:00:00.123456'),row(3,uid='b',t='2024-01-01 01:00:00.123456'),row(4,uid='b',t='2024-06-29 01:00:00.123455'),row(5,uid='a',t='2024-01-01 01:00:00.123456'),row(6,uid='a',t='2024-02-01 02:00:00',marker=1)])
        self.raw=(self.p/'source').read_bytes();self.h=hashlib.sha256(self.raw).hexdigest();self.s=self.p/'spool';self.o=self.p/'out'
    def seal(self,**kw):return scan_and_seal(ForwardOnly(self.raw),self.s,KEY,IK,0,self.h,len(self.raw),**kw)
    def emit(self,**kw):return export(self.s,self.o,IK,self.h,PINS,SETTINGS,output_cap=kw.pop('output_cap',1024**2),**kw)
    def test_exact_span_order_fields_and_readback(self):
        self.assertEqual(self.seal()['eligible'],5);r=self.emit();self.assertEqual((r['groups'],r['events']),(1,3));self.assertEqual(r,verify_export(self.o,IK,self.h,output_cap=1024**2))
        d=json.loads((self.o/'group-00000000.json').read_text());self.assertEqual(d['data_class'],'synthetic');self.assertEqual(d['source'],'synthetic');self.assertEqual(d['settings'],SETTINGS)
        self.assertEqual([x['camera_time'] for x in d['events']],['2024-01-01T01:00:00.123456']*2+['2024-06-29T01:00:00.123456']);self.assertLess(d['events'][0]['id'],d['events'][1]['id']);self.assertTrue(all(x['timezone'] is None and x['city'] is None and x['country'] is None for x in d['events']))
        self.assertTrue(all(x.stat().st_mode&0o777==0o600 for x in self.o.iterdir()));self.assertEqual(self.o.stat().st_mode&0o777,0o700)
    def test_corrupt_bucket_fails_without_publication(self):
        self.seal();p=next(x for x in self.s.glob('u*.bin') if x.stat().st_size);raw=bytearray(p.read_bytes());raw[-1]^=1;p.write_bytes(raw)
        with self.assertRaises(Invalid):self.emit()
        self.assertFalse(self.o.exists());self.assertFalse(list(self.p.glob('.a140-stage-*')))
    def test_missing_extra_symlink_and_manifest(self):
        self.seal();p=self.s/'manifest.json';original=p.read_bytes();p.write_bytes(original+b' ')
        with self.assertRaises(Invalid):self.emit()
        p.write_bytes(original);(self.s/'extra').write_text('x')
        with self.assertRaises(Invalid):self.emit()
        (self.s/'extra').unlink();p.unlink();p.symlink_to(self.p/'source')
        with self.assertRaises(OSError):self.emit()
        p.unlink()
        with self.assertRaises(Invalid):self.emit()
        self.assertFalse(self.o.exists())
    def test_wrong_key_and_source_pin(self):
        self.seal()
        for k,h in ((b'j'*32,self.h),(IK,'0'*64)):
            with self.assertRaises(Invalid):export(self.s,self.o,k,h,PINS,SETTINGS,output_cap=1024**2)
        self.assertFalse(self.o.exists())
    def test_caps_and_existing_target(self):
        self.seal()
        with self.assertRaises(Limit):self.emit(output_cap=100)
        self.assertFalse(self.o.exists());self.o.mkdir();(self.o/'keep').write_text('keep')
        with self.assertRaises(Invalid):self.emit()
        self.assertEqual((self.o/'keep').read_text(),'keep')
    def test_source_pin_and_independent_keys(self):
        with self.assertRaises(Invalid):scan_and_seal(ForwardOnly(self.raw),self.s,KEY,KEY,0,self.h,len(self.raw))
        with self.assertRaises(Invalid):scan_and_seal(ForwardOnly(self.raw),self.s,KEY,IK,0,'0'*64,len(self.raw))
        self.assertFalse(self.s.exists())
    def test_tampered_output(self):
        self.seal();self.emit();p=self.o/'group-00000000.json';p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(Invalid):verify_export(self.o,IK,self.h,output_cap=1024**2)
    def test_zero_qualified_groups(self):
        make(self.p/'short',[row(1)]);raw=(self.p/'short').read_bytes();self.raw=raw;self.h=hashlib.sha256(raw).hexdigest();self.seal();r=self.emit();self.assertEqual(r['groups'],0);self.assertEqual(verify_export(self.o,IK,self.h,output_cap=1024**2),r)
if __name__=='__main__':unittest.main()
