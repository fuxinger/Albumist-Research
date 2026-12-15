"""One forward scan of a pinned SQLite rowid-table snapshot; no full database copy.
Synthetic validation first. Raw uid, title, description, etc. never enter the spool.
This module is not a general SQLite implementation or a network downloader.
"""
import datetime as dt, hashlib, hmac, json, math, os, re, sqlite3, struct
from pathlib import Path

COLS=('photoid','uid','unickname','datetaken','dateuploaded','capturedevice','title','description','usertags','machinetags','longitude','latitude','accuracy','pageurl','downloadurl','licensename','licenseurl','serverid','farmid','secret','secretoriginal','ext','marker')
NEEDED=(1,3,10,11,12,22)
class Invalid(ValueError): pass
class OverflowNeeded(Exception): pass

def require(ok):
    if not ok: raise Invalid('invalid or unsupported SQLite snapshot')

def u16(buf,i):
    require(i>=0 and i+2<=len(buf)); return int.from_bytes(buf[i:i+2],'big')
def u32(buf,i):
    require(i>=0 and i+4<=len(buf)); return int.from_bytes(buf[i:i+4],'big')
def varint(buf,i):
    v=0
    for k in range(9):
        require(i+k<len(buf)); b=buf[i+k]
        if k==8: return (v<<8)|b,i+9
        v=(v<<7)|(b&127)
        if b<128:return v,i+k+1
    raise Invalid('varint')
def size(s):
    if s<10:return (0,1,2,3,4,6,8,8,0,0)[s]
    require(s>=12); return (s-12)//2

def value(buf,off,s):
    n=size(s)
    if off+n>len(buf):raise OverflowNeeded()
    v=buf[off:off+n]
    if s==0:return None
    if s==8:return 0
    if s==9:return 1
    if 1<=s<=6:return int.from_bytes(v,'big',signed=True)
    if s==7:return struct.unpack('>d',v)[0]
    if s>=13 and s%2:return v.decode('utf-8','strict')
    raise Invalid('unexpected type in selected field')

def project(local,total):
    # Header may itself overflow. Only the six selected field values are decoded.
    if not local: raise OverflowNeeded()
    try: h,i=varint(local,0)
    except Invalid:
        if len(local)<total:raise OverflowNeeded()
        raise
    require(i<=h<=total)
    if h>len(local):raise OverflowNeeded()
    serial=[]
    while i<h:
        s,i=varint(local,i);serial.append(s)
    require(i==h and len(serial)==len(COLS) and serial[0]==0)
    offset=h; out=[]
    for k,s in enumerate(serial):
        n=size(s); require(offset+n<=total)
        if k in NEEDED:out.append(value(local,offset,s))
        offset+=n
    require(offset==total)
    return out

def mac(key,domain,v):return hmac.new(key,domain+b'\0'+str(v).encode(),hashlib.sha256).hexdigest()

def cleaned(fields,rowid,key,photo_marker):
    uid,t,lon,lat,acc,marker=fields
    if marker!=photo_marker or not isinstance(uid,str) or not uid or not isinstance(t,str) or type(acc) is not int or not 1<=acc<=16:return None
    try:
        when=dt.datetime.fromisoformat(t.replace(' ','T',1)); lon=float(lon);lat=float(lat)
    except (ValueError,TypeError,OverflowError):return None
    if when.tzinfo is not None or not math.isfinite(lon) or not math.isfinite(lat) or not -180<=lon<=180 or not -90<=lat<=90:return None
    return (mac(key,b'user',uid),'s-'+mac(key,b'event',rowid)[:40],when.isoformat(),lat,lon,acc)

def parse_page(buf,number,u,page_count,key,photo_marker):
    typ=buf[0]
    if typ not in (5,13):return None
    count=u16(buf,3); header=12 if typ==5 else 8
    area=u16(buf,5) or 65536; require(header+2*count<=area<=u)
    children=[]; rows=[]; skipped=0; invalid=0; intervals=[]
    def child(p):require(2<=p<=page_count and p!=number);children.append(p)
    if typ==5:child(u32(buf,8))
    for i in range(count):
        start=u16(buf,header+2*i);require(area<=start<u)
        if typ==5:
            child(u32(buf,start));_,end=varint(buf,start+4);require(end<=u);intervals.append((start,end));continue
        total,j=varint(buf,start);rid,j=varint(buf,j);require(total>0 and j<=u)
        if rid>=1<<63:rid-=1<<64
        maxlocal=u-35;minlocal=((u-12)*32//255)-23
        local=total if total<=maxlocal else minlocal+(total-minlocal)%(u-4)
        if local>maxlocal:local=minlocal
        end=j+local+(4 if total>local else 0);require(end<=u)
        intervals.append((start,end))
        if total>local:
            overflow=u32(buf,j+local);require(2<=overflow<=page_count and overflow!=number)
        try: fields=project(buf[j:j+local],total)
        except OverflowNeeded:skipped+=1;continue
        row=cleaned(fields,rid,key,photo_marker)
        if row is None:invalid+=1
        else:rows.append(row)
    intervals.sort();require(all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:])))
    require(len(set(children))==len(children))
    return typ,children,rows,count if typ==13 else 0,skipped,invalid

def exact(source,n):
    parts=[]; remaining=n
    while remaining:
        chunk=source.read(remaining)
        require(bool(chunk) and len(chunk)<=remaining);parts.append(chunk);remaining-=len(chunk)
    return b"".join(parts)

def scan(source,spool,key,photo_marker,expected_sha256=None,expected_bytes=None):
    """source is binary forward-only stream. Spool is a NEW private SQLite DB.
    Only reachable table pages are used; non-tree/freelist false candidates ignored.
    Required fields crossing local payload are explicitly skipped, not guessed.
    Caller must independently pin schema/root=2/photo marker and immutable source.
    """
    require(isinstance(key,bytes) and len(key)>=32 and type(photo_marker) is int)
    first=exact(source,100);require(first[:16]==b'SQLite format 3\0')
    ps=u16(first,16);ps=65536 if ps==1 else ps
    require(512<=ps<=65536 and ps&(ps-1)==0 and first[18:20]==b'\1\1' and u32(first,56)==1 and u32(first,52)==0)
    require(u32(first,24)==u32(first,92))
    u=ps-first[20];require(u>=480)
    pages=u32(first,28);require(pages>=2)
    if expected_bytes is not None:require(pages*ps==expected_bytes)
    fd=os.open(spool,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    db=sqlite3.connect(spool);h=hashlib.sha256();h.update(first)
    try:
        db.executescript('PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA temp_store=FILE; CREATE TABLE p(id INTEGER PRIMARY KEY,typ INTEGER,total INTEGER,skipped INTEGER,invalid INTEGER); CREATE TABLE edge(parent INTEGER,child INTEGER); CREATE TABLE event(page INTEGER,user TEXT,id TEXT,t TEXT,lat REAL,lon REAL,accuracy INTEGER);')
        tail=exact(source,ps-100);h.update(tail)
        for number in range(2,pages+1):
            buf=exact(source,ps);h.update(buf)
            if buf[0] not in (5,13):continue
            try:r=parse_page(buf,number,u,pages,key,photo_marker)
            except (Invalid,UnicodeError):
                db.execute('INSERT INTO p VALUES(?,0,0,0,0)',(number,));continue
            typ,children,rows,total,skip,invalid=r
            db.execute('INSERT INTO p VALUES(?,?,?,?,?)',(number,typ,total,skip,invalid))
            db.executemany('INSERT INTO edge VALUES(?,?)',((number,c) for c in children))
            db.executemany('INSERT INTO event VALUES(?,?,?,?,?,?,?)',((number,*row) for row in rows))
        require(not source.read(1));digest=h.hexdigest()
        if expected_sha256 is not None:require(digest==expected_sha256)
        # Prove membership from root 2. UNION dedup prevents recursion on cycles;
        # each reachable non-root page must have exactly one incoming edge.
        db.executescript('CREATE INDEX ep ON edge(parent); CREATE TABLE reach(id INTEGER PRIMARY KEY); INSERT INTO reach WITH RECURSIVE tree(id) AS (SELECT 2 UNION SELECT edge.child FROM edge JOIN tree ON edge.parent=tree.id) SELECT id FROM tree;')
        require(db.execute('SELECT count(*) FROM reach LEFT JOIN p USING(id) WHERE p.typ IS NULL OR p.typ NOT IN (5,13)').fetchone()[0]==0)
        require(db.execute('SELECT count(*) FROM (SELECT e.child,count(*) n FROM edge e JOIN reach r ON r.id=e.parent GROUP BY e.child HAVING e.child=2 OR n<>1)').fetchone()[0]==0)
        totals=db.execute('SELECT coalesce(sum(total),0),coalesce(sum(skipped),0),coalesce(sum(invalid),0) FROM p JOIN reach USING(id)').fetchone()
        db.executescript('DELETE FROM event WHERE page NOT IN (SELECT id FROM reach); CREATE UNIQUE INDEX eid ON event(id); CREATE INDEX eu ON event(user,t);')
        count=db.execute('SELECT count(*) FROM event').fetchone()[0]
        require(count+totals[1]+totals[2]==totals[0]);db.commit()
        return {'bytes':pages*ps,'page_size':ps,'rows':totals[0],'overflow_needed':totals[1],'filtered':totals[2],'eligible':count,'input_sha256':digest}
    except Exception:
        db.close();Path(spool).unlink(missing_ok=True);raise
    finally:db.close()

def timelines(spool,out,key_pins,settings,min_days=180):
    """Private-only export after source/licence/route approval and complete scan.
    Timezone/city/country remain null pending the shared offline enrichment.
    Pins must be genuine, externally verified files, never placeholder truth.
    """
    out=Path(out);require(out.is_dir() and out.stat().st_mode&0o077==0)
    for k,n in [('app_commit',40),('gazetteer_sha256',64),('zone_map_sha256',64)]:
        require(bool(re.fullmatch('[a-f0-9]{'+str(n)+'}',key_pins.get(k,''))))
    require(bool(key_pins.get('tzdb_version')) and min_days>=180)
    db=sqlite3.connect(f'file:{Path(spool).resolve()}?mode=ro',uri=True)
    written=0
    try:
        groups=db.execute('SELECT user FROM event GROUP BY user HAVING julianday(max(t))-julianday(min(t))>=?',(min_days,))
        for (uid,) in groups:
            ev=[dict(id=i,camera_time=t,lat=lat,lon=lon,accuracy=a,source='yfcc100m',timezone=None,city=None,country=None) for i,t,lat,lon,a in db.execute('SELECT id,t,lat,lon,accuracy FROM event WHERE user=? ORDER BY t,id',(uid,))]
            require(len(ev)<=100000)
            d=dict(schema='a140-timeline/1',data_class='public_metadata_private',user=uid,source='yfcc100m',settings=settings,events=ev,**key_pins)
            raw=json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n';require(len(raw)<=16*1024**2)
            fd=os.open(out/f'group-{written:06}.json',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            with os.fdopen(fd,'wb') as f:f.write(raw)
            written+=1
        return written
    finally:db.close()
