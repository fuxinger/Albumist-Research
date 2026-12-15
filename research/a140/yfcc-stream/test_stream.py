import datetime as dt, hashlib, io, os, sqlite3, tempfile, unittest
from pathlib import Path
from contextlib import closing
from stream import COLS, scan, mac, Invalid
KEY=b'x'*32

def make(path,rows,ps=1024):
    db=sqlite3.connect(path);db.execute(f'PRAGMA page_size={ps}')
    db.execute('CREATE TABLE yfcc100m_dataset ('+', '.join(c+(' INTEGER PRIMARY KEY' if c=='photoid' else ' INTEGER' if c in ('accuracy','serverid','farmid','marker') else ' TEXT') for c in COLS)+')')
    db.executemany('INSERT INTO yfcc100m_dataset VALUES ('+','.join('?'*len(COLS))+')',rows);db.commit();db.close()

def row(i,uid='u',desc='',marker=0,lon='2.5',lat='1.5',acc=16):
    return (i,uid,None,'2024-01-02 12:00:00',None,None,None,desc,None,None,lon,lat,acc,None,None,None,None,None,None,None,None,None,marker)

class ForwardOnly(io.BytesIO):
    def seek(self,*a):raise AssertionError('no random access')

class ShortRead(ForwardOnly):
    def read(self,n=-1): return super().read(min(n,37) if n>=0 else n)

class Tests(unittest.TestCase):
    def test_short_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"source";s=Path(d)/"spool";make(p,[row(1)])
            raw=p.read_bytes();self.assertEqual(scan(ShortRead(raw),s,KEY,0)["eligible"],1)
    def run_case(self,rows,ps=1024):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source';s=Path(d)/'spool';make(p,rows,ps);raw=p.read_bytes()
            result=scan(ForwardOnly(raw),s,KEY,0,hashlib.sha256(raw).hexdigest(),len(raw))
            with closing(sqlite3.connect(s)) as db:actual=db.execute('SELECT user,id,t,lat,lon,accuracy FROM event ORDER BY id').fetchall()
            with closing(sqlite3.connect(p)) as db:expected=db.execute('SELECT uid,photoid,datetaken,latitude,longitude,accuracy FROM yfcc100m_dataset WHERE marker=0 AND uid IS NOT NULL AND longitude IS NOT NULL AND latitude IS NOT NULL AND accuracy BETWEEN 1 AND 16').fetchall()
            self.assertEqual(os.stat(s).st_mode&0o777,0o600)
            return result,actual,expected
    def test_sqlite_equivalence(self):
        for ps in (512,1024,4096,65536):
            r,a,e=self.run_case([row(i,uid=f'u{i%13}') for i in range(1,501)]+[row(501,marker=1),row(502,lon=None)],ps)
            expected=sorted((mac(KEY,b'user',uid),'s-'+mac(KEY,b'event',i)[:40],t.replace(' ','T'),float(lat),float(lon),acc) for uid,i,t,lat,lon,acc in e)
            self.assertEqual(sorted(a),expected);self.assertEqual(r['rows'],502);self.assertEqual(r['filtered'],2);self.assertEqual(r['overflow_needed'],0)
    def test_overflow(self):
        r,a,e=self.run_case([row(1),row(2,desc='x'*3000)])
        self.assertEqual(r['rows'],2);self.assertEqual(r['overflow_needed'],1);self.assertEqual(len(a),1);self.assertEqual(len(e),2)
    def test_deleted_pages(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source';s=Path(d)/'spool';make(p,[row(i) for i in range(1,1001)])
            with closing(sqlite3.connect(p)) as db:
                db.execute('DELETE FROM yfcc100m_dataset WHERE photoid>20');db.commit()
            with p.open('rb') as f:r=scan(f,s,KEY,0)
            self.assertEqual(r['rows'],20)
    def test_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source';s=Path(d)/'spool';make(p,[row(1)]);raw=bytearray(p.read_bytes());raw[1024]=0
            with self.assertRaises(Invalid):scan(ForwardOnly(raw),s,KEY,0)
            self.assertFalse(s.exists())
            with self.assertRaises(Invalid):scan(ForwardOnly(raw[:-1]),s,KEY,0)
            self.assertFalse(s.exists())
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source';s=Path(d)/'spool';make(p,[row(1)])
            with p.open('rb') as f:
                with self.assertRaises(Invalid):scan(f,s,KEY,0,'0'*64)
            self.assertFalse(s.exists())

if __name__=='__main__':unittest.main()
