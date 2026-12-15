from contextlib import closing
import datetime as dt
import hashlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from stream import COLS, mac, Invalid
from compact import scan_compact, iter_groups, Limit, ROW, pack_row, unpack_row

KEY = b'x'*32

def row(i, uid='u', t='2024-01-02 12:00:00', desc='', marker=0, lon='2.5', lat='1.5', acc=16):
    return (i,uid,None,t,None,None,None,desc,None,None,lon,lat,acc,None,None,None,None,None,None,None,None,None,marker)

def make(p, rows, ps=1024):
    with closing(sqlite3.connect(p)) as db, db:
        db.execute(f'PRAGMA page_size={ps}')
        db.execute('CREATE TABLE yfcc100m_dataset ('+', '.join(c+(' INTEGER PRIMARY KEY' if c=='photoid' else ' INTEGER' if c in ('accuracy','serverid','farmid','marker') else ' TEXT') for c in COLS)+')')
        db.executemany('INSERT INTO yfcc100m_dataset VALUES ('+','.join('?'*len(COLS))+')',rows)

class ForwardOnly(io.BytesIO):
    def seek(self,*args):raise AssertionError('no random access')
    def read(self,n=-1):return super().read(min(n,37) if n>=0 else n)

class Tests(unittest.TestCase):
    def test_roundtrip_precision(self):
        r=(mac(KEY,b'user','u'),'s-'+mac(KEY,b'event',1)[:40],'1901-02-03T04:05:06.123456',48.12345678901234,-179.12345678912345,16)
        self.assertEqual(ROW.size,81);self.assertEqual(unpack_row(pack_row(7,r)),(7,r))
    def test_sqlite_equivalence(self):
        for ps in (512,1024,4096,65536):
            with self.subTest(ps=ps), tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'source';s=Path(tmp)/'spool'
                rows=[row(i,uid=f'u{i%13}',t='2024-01-02 12:00:00.123456' if i<=250 else '2024-12-01 03:04:05',lon='2.12345678901234',lat='-1.98765432109876') for i in range(1,501)]
                rows += [row(501,marker=1),row(502,lon=None)]
                make(p,rows,ps);raw=p.read_bytes()
                stats=scan_compact(ForwardOnly(raw),s,KEY,0,hashlib.sha256(raw).hexdigest(),len(raw))
                self.assertEqual((stats['rows'],stats['eligible'],stats['filtered'],stats['overflow_needed']),(502,500,2,0))
                actual=[v for uid,group in iter_groups(s) for v in group]
                with closing(sqlite3.connect(p)) as db, db:expected=db.execute('SELECT uid,photoid,datetaken,latitude,longitude,accuracy FROM yfcc100m_dataset WHERE marker=0 AND longitude IS NOT NULL').fetchall()
                exp=sorted((mac(KEY,b'user',uid),'s-'+mac(KEY,b'event',i)[:40],dt.datetime.fromisoformat(t).isoformat(),float(lat),float(lon),a) for uid,i,t,lat,lon,a in expected)
                self.assertEqual(sorted(actual),exp)
                self.assertEqual(s.stat().st_mode&0o777,0o700)
                self.assertTrue(all(f.stat().st_mode&0o777==0o600 for f in s.iterdir()))
    def test_overflow_deleted_and_short_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';s=Path(tmp)/'spool'
            make(p,[row(1),row(2,t='2025-01-01 00:00:00'),row(3,desc='x'*3000)]+[row(i,uid='short') for i in range(4,1001)])
            with closing(sqlite3.connect(p)) as db, db:db.execute('DELETE FROM yfcc100m_dataset WHERE photoid>20')
            with p.open('rb') as f:stats=scan_compact(f,s,KEY,0)
            self.assertEqual((stats['rows'],stats['overflow_needed'],stats['eligible']),(20,1,19))
            self.assertEqual([len(g) for _,g in iter_groups(s)],[2])
    def test_corruption_pin_and_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';s=Path(tmp)/'spool';make(p,[row(1)]);raw=p.read_bytes();bad=bytearray(raw);bad[1024]=0
            for data,kw,error in [(bad,{},Invalid),(raw[:-1],{},Invalid),(raw,{'expected_sha256':'0'*64},Invalid),(raw,{'cap':1},Limit),(raw,{'cap':100},Limit),(raw,{'bucket_cap':1},Limit)]:
                with self.assertRaises(error):scan_compact(ForwardOnly(data),s,KEY,0,**kw)
                self.assertFalse(s.exists())
    def test_existing_directory_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';s=Path(tmp)/'spool';make(p,[row(1)]);s.mkdir();(s/'keep').write_text('keep')
            with self.assertRaises(FileExistsError):scan_compact(ForwardOnly(p.read_bytes()),s,KEY,0)
            self.assertEqual((s/'keep').read_text(),'keep')
    def test_id_collision_rejected(self):
        from unittest.mock import patch
        import compact
        real=compact.parse_page
        def duplicate(*a):
            typ,children,rows,n,s,f=real(*a)
            return typ,children,[(uid,'s-'+'0'*40,t,lat,lon,acc) for uid,e,t,lat,lon,acc in rows],n,s,f
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';s=Path(tmp)/'spool';make(p,[row(1,uid='a'),row(2,uid='b')])
            with patch('compact.parse_page',duplicate),self.assertRaises(Invalid):scan_compact(ForwardOnly(p.read_bytes()),s,KEY,0)
            self.assertFalse(s.exists())
if __name__=='__main__':unittest.main()
