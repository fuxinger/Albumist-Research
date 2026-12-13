import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from privacy_review_summary import summarize, pin


class SummaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'ledger.db'
        self.media = [pin(str(i).encode()) for i in range(3)]
        self.maps = {s:{pin((s+h).encode()):dict(media_sha256=h, split='dev', group='g' if i<2 else 'h')
                        for i,h in enumerate(self.media)} for s in ('A','B')}
        self.raw = json.dumps(self.maps).encode()
        self.pins = dict(A='a'*64, B='b'*64, mapping=pin(self.raw))
        self.principals = dict(A='reviewer-a', B='reviewer-b')
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.execute('''CREATE TABLE privacy_v2_decisions (media_sha256 TEXT, principal TEXT,
            slot TEXT, decision TEXT, packet_sha256 TEXT, mapping_sha256 TEXT, submission_sha256 TEXT)''')
        self.db.commit()

    def fill(self, slot, choices=('clear','restricted','uncertain')):
        self.db.executemany('INSERT INTO privacy_v2_decisions VALUES (?,?,?,?,?,?,?)',
            [(h,self.principals[slot],slot,v,self.pins[slot],self.pins['mapping'],'c'*64)
             for h,v in zip(self.media,choices)])
        self.db.commit()

    def result(self):
        return summarize(self.path,self.raw,self.pins,self.principals)

    def test_empty(self):
        r=self.result();self.assertEqual(r['paired_reviews'],0);self.assertEqual(r['dispositions'],{'awaiting_two_reviews':3})

    def test_one_packet(self):
        self.fill('A');r=self.result();self.assertEqual(r['complete_reviewer_packets'],1);self.assertEqual(r['paired_reviews'],0)

    def test_mixed_group_no_clearance(self):
        self.fill('A');self.fill('B');r=self.result()
        self.assertEqual(r['distinct_provisional_groups'],2);self.assertEqual(r['repeated_group_rows'],1)
        self.assertEqual(r['groups_with_mixed_dispositions'],1);self.assertEqual(r['paired_reviews'],3)
        self.assertEqual(r['dispositions'],{'clear_agreement_not_admission':1,'restricted_agreement':1,'needs_adjudication':1})
        self.assertFalse(r['group_clearance_authorized']);self.assertEqual(r['admitted_images'],0)
        self.assertNotIn(self.media[0],json.dumps(r))

    def test_group_spanning_splits_reported(self):
        for slot in ('A','B'):
            self.maps[slot][pin((slot+self.media[1]).encode())]['split']='validation'
        self.raw=json.dumps(self.maps).encode();self.pins['mapping']=pin(self.raw)
        r=self.result();self.assertEqual(r['groups_spanning_splits'],1)
        self.assertFalse(r['statistical_independence_verified'])

    def test_partial_packet_denied(self):
        self.fill('A',('clear',));self.assertRaises(ValueError,self.result)

    def test_mixed_submission_denied(self):
        self.fill('A');self.db.execute('UPDATE privacy_v2_decisions SET submission_sha256=? WHERE media_sha256=?',('d'*64,self.media[0]));self.db.commit();self.assertRaises(ValueError,self.result)

    def test_wrong_principal_denied(self):
        self.fill('A');self.db.execute("UPDATE privacy_v2_decisions SET principal='other'");self.db.commit();self.assertRaises(ValueError,self.result)

    def test_mapping_tamper(self):
        self.raw+=b' ';self.assertRaises(ValueError,self.result)

    def test_cross_slot_metadata_conflict(self):
        next(iter(self.maps['B'].values()))['group']='different'
        self.raw=json.dumps(self.maps).encode();self.pins['mapping']=pin(self.raw);self.assertRaises(ValueError,self.result)

    def test_read_only(self):
        self.fill('A');before=self.path.read_bytes();self.result();self.assertEqual(before,self.path.read_bytes())

    def test_missing_db_not_created(self):
        missing=self.path.with_name('missing.db');self.assertRaises(ValueError,summarize,missing,self.raw,self.pins,self.principals);self.assertFalse(missing.exists())

if __name__=='__main__': unittest.main()
