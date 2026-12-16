"""Synthetic regression tests for M-1/M-2; no real source."""
from datetime import datetime,timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import hashlib, io, json
from compact import scan_compact, iter_groups, selection_counts, Limit
from private_export import scan_and_seal, export, verify_export
from test_compact import make,row,KEY
from test_private_export import IK,PINS,SETTINGS

class SelectionTests(TestCase):
    def test_heavy_user_does_not_block_light(self):
        start=datetime(2024,1,1)
        with TemporaryDirectory() as tmp:
            p=Path(tmp);source=p/'source';spool=p/'spool';target=p/'out'
            def rows():
                for i in range(100001):yield row(i+1,uid='heavy',t=(start+timedelta(minutes=3*i)).isoformat())
                for i in range(300):yield row(100002+i,uid='light',t=(start+timedelta(days=i)).isoformat())
                yield row(100302,uid='short')
            make(source,rows());raw=source.read_bytes();pin=hashlib.sha256(raw).hexdigest()
            stats=scan_and_seal(io.BytesIO(raw),spool,KEY,IK,0,pin,len(raw))
            self.assertEqual(stats['eligible'],100302)
            counts=selection_counts();groups=list(iter_groups(spool,counts=counts));self.assertEqual([len(g) for _,g in groups],[300])
            self.assertEqual((counts['oversized_groups'],counts['oversized_events'],counts['short_groups'],counts['short_events']),(1,100001,1,1))
            with self.assertRaisesRegex(Limit,'selection counters required'):list(iter_groups(spool))
            result=export(spool,target,IK,pin,PINS,SETTINGS,output_cap=1024**2)
            self.assertEqual(result['selection'],counts);self.assertEqual((result['groups'],result['events']),(1,300))
            self.assertEqual(result,verify_export(target,IK,pin,output_cap=1024**2))
    def test_bucket_fails_before_full_source_read(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);source=p/'source';spool=p/'spool'
            make(source,[row(i,uid='same') for i in range(1,10001)])
            raw=source.read_bytes();f=io.BytesIO(raw)
            with self.assertRaisesRegex(Limit,'bucket budget exceeded during write'):scan_compact(f,spool,KEY,0,bucket_cap=81*10)
            self.assertLess(f.tell(),len(raw));self.assertFalse(spool.exists())
    def test_json_limit_is_explicit(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);source=p/'source';spool=p/'spool';target=p/'out'
            make(source,[row(i,t=(datetime(2024,1,1)+timedelta(days=i)).isoformat()) for i in range(1,201)])
            raw=source.read_bytes();pin=hashlib.sha256(raw).hexdigest();scan_and_seal(io.BytesIO(raw),spool,KEY,IK,0,pin,len(raw))
            with patch('private_export.MAX_JSON',1000):result=export(spool,target,IK,pin,PINS,SETTINGS,output_cap=1024**2)
            self.assertEqual((result['groups'],result['events']),(0,0));self.assertEqual((result['selection']['json_limit_groups'],result['selection']['json_limit_events']),(1,200))
            self.assertEqual(result,verify_export(target,IK,pin,output_cap=1024**2))
if __name__=='__main__':main()
