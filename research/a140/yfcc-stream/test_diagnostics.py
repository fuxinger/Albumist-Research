from contextlib import closing
import io,sqlite3,tempfile,unittest,hashlib
from pathlib import Path
from compact import scan_compact,header_preflight,Invalid
from test_compact import make,row,KEY
from test_private_export import IK,PINS,SETTINGS
from private_export import scan_and_seal,export,verify_export
from selection_diagnostics import diagnostics

class Tests(unittest.TestCase):
    def test_header_matches_sqlite_with_deleted_pages(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'db';make(p,[row(i,desc='x'*300) for i in range(1,1001)])
            with closing(sqlite3.connect(p)) as db:
                db.execute('PRAGMA secure_delete=OFF');db.execute('DELETE FROM yfcc100m_dataset WHERE photoid>10');db.commit()
                expected=db.execute('PRAGMA freelist_count').fetchone()[0]
            raw=p.read_bytes();h=header_preflight(raw[:100],len(raw));self.assertEqual(h['freelist_pages'],expected);self.assertGreater(expected,0)
            s=scan_compact(io.BytesIO(raw),Path(t)/'spool',KEY,0)
            self.assertEqual(s['eligible'],10);self.assertEqual(s['freelist_pages'],expected);self.assertEqual(s['candidate_rows'],s['eligible']+s['unreachable_candidate_rows'])
    def test_all_non_header_pages_can_be_free(self):
        # A header preflight is not a full YFCC schema validation.
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'db'
            with closing(sqlite3.connect(p)) as db:
                db.execute('CREATE TABLE t(x)');db.execute('DROP TABLE t');db.commit()
                self.assertEqual(db.execute('PRAGMA page_count').fetchone()[0],2)
                self.assertEqual(db.execute('PRAGMA freelist_count').fetchone()[0],1)
            raw=p.read_bytes()
            self.assertEqual(header_preflight(raw[:100],len(raw))['freelist_pages'],1)
            for n,off in [(2,36),(1,32),(3,32)]:
                bad=bytearray(raw[:100]);bad[off:off+4]=n.to_bytes(4,'big')
                with self.assertRaises(Invalid):header_preflight(bytes(bad),len(raw))
    def test_invalid_freelist(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'db';make(p,[row(1)]);raw=bytearray(p.read_bytes()[:100]);raw[36:40]=(99999).to_bytes(4,'big')
            with self.assertRaises(Invalid):header_preflight(bytes(raw))
    def test_export_and_empty_denominator(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);make(p/'db',[row(1)]);raw=(p/'db').read_bytes();h=hashlib.sha256(raw).hexdigest();s=scan_and_seal(io.BytesIO(raw),p/'spool',KEY,IK,0,h,len(raw));export(p/'spool',p/'out',IK,h,PINS,SETTINGS,output_cap=1024**2)
            v=verify_export(p/'out',IK,h,output_cap=1024**2);d=diagnostics(s,v);self.assertTrue(d['no_qualified_groups']);self.assertIsNone(d['excluded_qualified_events']['fraction']);self.assertEqual(d['short_events']['fraction'],1.)
    def test_exclusion_threshold_and_inconsistent_totals(self):
        from compact import selection_counts
        c=selection_counts();c.update(eligible_events=10000,exported_groups=99,exported_events=9900,oversized_groups=1,oversized_events=100)
        s=dict(eligible=10000,pages=1000,freelist_pages=10,candidate_rows=10100,unreachable_candidate_rows=100)
        v=dict(selection=c,groups=99,events=9900);d=diagnostics(s,v);self.assertTrue(d['excluded_qualified_events']['review']);self.assertTrue(d['excluded_qualified_groups']['review']);self.assertFalse(d['unreachable_candidates']['review']);self.assertTrue(d['freelist_pages']['review'])
        c['eligible_events']+=1
        with self.assertRaises(Invalid):diagnostics(s,v)
if __name__=='__main__':unittest.main()
