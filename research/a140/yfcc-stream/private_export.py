"""A140 sealed spool and private timeline output; no downloader or automatic real run.
Integrity, not encryption. Exclusive trusted process on an independently approved
private encrypted filesystem is required for real data. No individual IDs in logs.
"""
import hashlib, hmac, json, os, re, shutil, stat, tempfile
from pathlib import Path
from itertools import groupby
from compact import ROW, U32, BUCKET_CAP, DEFAULT_CAP, Limit, marked, unpack_row, scan_compact, selection_counts, select_group
from stream import require

SEAL_MAX=65536
MAX_JSON=16*1024**2
FILES=['manifest.json','reachable.bin']+[f'u{i:02x}.bin' for i in range(256)]


def encode(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def hexpin(x,n=64):return type(x) is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',x) is not None

def private_dir(p):
    p=Path(p);s=p.lstat();require(stat.S_ISDIR(s.st_mode) and s.st_uid==os.getuid() and s.st_mode&0o077==0)
    return p


def read_private(p,limit):
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as f:
        s=os.fstat(f.fileno());require(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and s.st_mode&0o077==0 and s.st_nlink==1)
        require(s.st_size<=limit);raw=f.read(limit+1);require(len(raw)==s.st_size)
        return raw


def write_new(p,raw):
    with os.fdopen(os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as f:
        require(f.write(raw)==len(raw))


def signed(body,key,domain):
    require(isinstance(key,bytes) and len(key)>=32)
    return encode({'body':body,'mac':hmac.new(key,domain+b'\0'+encode(body),hashlib.sha256).hexdigest()})


def authenticate(raw,key,domain):
    doc=json.loads(raw);require(set(doc)=={'body','mac'})
    require(hmac.compare_digest(raw,signed(doc['body'],key,domain)))
    return doc['body']


def scan_and_seal(source,directory,user_key,integrity_key,photo_marker,source_sha256,source_bytes,*,data_class='synthetic',cap=DEFAULT_CAP,bucket_cap=BUCKET_CAP):
    """Seal only in the trusted scan process, never bless an existing untrusted spool."""
    require(hexpin(source_sha256) and type(source_bytes) is int and source_bytes>0)
    require(data_class in ('synthetic','public_metadata_private'))
    require(isinstance(integrity_key,bytes) and len(integrity_key)>=32 and integrity_key!=user_key)
    require(type(cap) is int and cap>SEAL_MAX)
    directory=Path(directory);private_dir(directory.parent)
    stats=scan_compact(source,directory,user_key,photo_marker,source_sha256,source_bytes,cap-SEAL_MAX,bucket_cap)
    try:
        require(set(p.name for p in directory.iterdir())==set(FILES))
        hashes={}
        for name in FILES:
            limit=SEAL_MAX if name=='manifest.json' else (source_bytes//stats['page_size']+8)//8 if name=='reachable.bin' else bucket_cap
            raw=read_private(directory/name,limit);hashes[name]={'size':len(raw),'sha256':sha(raw)}
        body=dict(schema='a140-spool-seal/1',source_sha256=source_sha256,source_bytes=source_bytes,data_class=data_class,files=hashes)
        seal=signed(body,integrity_key,b'spool-v1');require(len(seal)<=SEAL_MAX)
        write_new(directory/'seal.json',seal)
        return stats
    except BaseException:
        shutil.rmtree(directory);raise


def sealed_groups(directory,key,source_sha256,bucket_cap):
    directory=private_dir(directory)
    require(set(p.name for p in directory.iterdir())==set(FILES)|{'seal.json'})
    body=authenticate(read_private(directory/'seal.json',SEAL_MAX),key,b'spool-v1')
    require(body['schema']=='a140-spool-seal/1' and body['source_sha256']==source_sha256 and set(body['files'])==set(FILES))
    require(body['data_class'] in ('synthetic','public_metadata_private'))
    def checked(name,limit):
        raw=read_private(directory/name,limit);require(body['files'][name]=={'size':len(raw),'sha256':sha(raw)});return raw
    meta=json.loads(checked('manifest.json',SEAL_MAX));require(meta['input_sha256']==source_sha256 and meta['bytes']==body['source_bytes'] and meta['row_bytes']==ROW.size)
    pages=meta['bytes']//meta['page_size'];bits=checked('reachable.bin',(pages+8)//8);require(len(bits)==(pages+8)//8)
    counts=selection_counts()
    def groups():
        for i in range(256):
            raw=checked(f'u{i:02x}.bin',min(bucket_cap,meta['bucket_cap']));require(len(raw)%ROW.size==0)
            rows=[]
            for p,uid,eid,us,lat,lon,acc in ROW.iter_unpack(raw):
                require(2<=p<=pages and uid[0]==i)
                if marked(bits,p):rows.append((uid,us,eid,p,lat,lon,acc))
            rows.sort()
            for uid,group in groupby(rows,key=lambda x:x[0]):
                vals=list(group)
                if select_group(len(vals),vals[-1][1]-vals[0][1],counts)!='exported':continue
                yield uid.hex(),[unpack_row(ROW.pack(p,u,e,t,lat,lon,a))[1] for u,t,e,p,lat,lon,a in vals]
        require(counts['eligible_events']==meta['eligible'])
    return body['data_class'],groups(),counts


def validate_pins(pins,settings):
    require(set(pins)=={'app_commit','gazetteer_sha256','zone_map_sha256','tzdb_version'})
    require(hexpin(pins['app_commit'],40) and hexpin(pins['gazetteer_sha256']) and hexpin(pins['zone_map_sha256']))
    require(type(pins['tzdb_version']) is str and re.fullmatch(r'\d{4}[a-z]',pins['tzdb_version']))
    require(set(settings)=={'scope_year','trips','cities','months','home_album','main_areas'})
    y=settings['scope_year'];require(y is None or type(y) is int and 1<=y<=9999)
    require(all(type(settings[k]) is bool for k in ('trips','cities','months','home_album')))
    a=settings['main_areas'];require(type(a) is list and all(x in ('trips','cities','months','other') for x in a) and len(set(a))==len(a))


def export(directory,target,key,source_sha256,pins,settings,*,output_cap,bucket_cap=BUCKET_CAP):
    """Private atomic publication after every source bucket is authenticated.
    Caller must verify real mapping pins and encrypted route independently. Zones/places
    are deliberately null pending enrichment. No replacement of existing output.
    """
    require(hexpin(source_sha256) and type(output_cap) is int and output_cap>0)
    validate_pins(pins,settings);target=Path(target);parent=private_dir(target.parent)
    require(target.name not in ('','.','..'))
    lock=parent/('.'+target.name+'.lock');fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
    stage=None
    try:
        require(not os.path.lexists(target));stage=Path(tempfile.mkdtemp(prefix='.a140-stage-',dir=parent))
        data_class,groups,counts=sealed_groups(directory,key,source_sha256,bucket_cap);src='synthetic' if data_class=='synthetic' else 'yfcc100m'
        used=events=count=0;idx=hashlib.sha256()
        def charge(n):
            nonlocal used
            if used+n>output_cap:raise Limit('private output budget exceeded')
            used+=n
        with os.fdopen(os.open(stage/'receipts.jsonl',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as receipts:
            for uid,group in groups:
                ev=[dict(id=i,camera_time=t,lat=lat,lon=lon,accuracy=a,source=src,timezone=None,city=None,country=None) for _,i,t,lat,lon,a in group]
                raw=encode(dict(schema='a140-timeline/1',data_class=data_class,user=uid,source=src,settings=settings,events=ev,**pins))
                if len(raw)>MAX_JSON:
                    counts['exported_groups']-=1;counts['exported_events']-=len(ev)
                    counts['json_limit_groups']+=1;counts['json_limit_events']+=len(ev)
                    continue
                name=f'group-{count:08d}.json';line=encode(dict(name=name,size=len(raw),sha256=sha(raw)))
                charge(len(raw)+len(line));write_new(stage/name,raw);require(receipts.write(line)==len(line));idx.update(line)
                count+=1;events+=len(ev)
        body=dict(schema='a140-export-receipt/2',selection=counts,source_sha256=source_sha256,data_class=data_class,groups=count,events=events,receipts_sha256=idx.hexdigest(),payload_bytes=used)
        complete=signed(body,key,b'export-v2');charge(len(complete));write_new(stage/'COMPLETE.json',complete)
        require(not os.path.lexists(target));os.rename(stage,target);stage=None
        return dict(groups=count,events=events,output_bytes=used,selection=counts)
    finally:
        if stage is not None:shutil.rmtree(stage)
        lock.unlink()


def verify_export(directory,key,source_sha256,*,output_cap):
    """Independent readback of all private bytes; no partial success on corruption."""
    directory=private_dir(directory);require(hexpin(source_sha256) and type(output_cap) is int and output_cap>0)
    complete=read_private(directory/'COMPLETE.json',SEAL_MAX);body=authenticate(complete,key,b'export-v2')
    require(body['schema']=='a140-export-receipt/2' and body['source_sha256']==source_sha256)
    count=events=payload=0;digest=hashlib.sha256()
    with os.fdopen(os.open(directory/'receipts.jsonl',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as f:
        s=os.fstat(f.fileno());require(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and s.st_mode&0o077==0 and s.st_nlink==1 and s.st_size<=output_cap)
        while line:=f.readline(1024):
            require(line.endswith(b'\n'));r=json.loads(line);name=f'group-{count:08d}.json'
            require(set(r)=={'name','size','sha256'} and r['name']==name and type(r['size']) is int and 0<r['size']<=MAX_JSON and hexpin(r['sha256']))
            raw=read_private(directory/name,r['size']);require(len(raw)==r['size'] and sha(raw)==r['sha256'])
            d=json.loads(raw);require(d['schema']=='a140-timeline/1' and d['data_class']==body['data_class'])
            count+=1;events+=len(d['events']);payload+=len(line)+len(raw);digest.update(line)
            if payload+len(complete)>output_cap:raise Limit('private output budget exceeded')
    require(sum(1 for _ in directory.iterdir())==count+2)
    require((count,events,payload,digest.hexdigest())==(body['groups'],body['events'],body['payload_bytes'],body['receipts_sha256']))
    require(payload+len(complete)<=output_cap)
    counts=body['selection'];require(set(counts)==set(selection_counts()) and all(type(v) is int and v>=0 for v in counts.values()))
    require(counts['exported_groups']==count and counts['exported_events']==events)
    require(counts['eligible_events']==counts['short_events']+counts['oversized_events']+counts['json_limit_events']+events)
    return dict(groups=count,events=events,output_bytes=payload+len(complete),selection=counts)
