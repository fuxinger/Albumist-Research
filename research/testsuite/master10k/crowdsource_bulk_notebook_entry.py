from pathlib import Path
import hashlib,sys,tempfile,json
from unittest.mock import patch
p=Path.cwd();src=p/"albumist_30k_bulk_v1";raw=(src/"acquire_crowdsource_archive.py").read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()=="f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6"
sys.path.insert(0,str(src))
import acquire_crowdsource_archive as a
checks={}
fixture=b"\x1f\x8b"+b"test"*15
def ident(name):return {"object":name,"size":len(fixture),"generation":"1","etag":"fixture","publisher_hash":None}
def read(info,start,end):return fixture[start:end+1]
with tempfile.TemporaryDirectory() as t,patch.object(a,"identity",side_effect=ident),patch.object(a,"range_bytes",side_effect=read),patch.object(a,"MIN_FREE",0),patch.object(a,"CHUNK",16):
    q=Path(t);x=a.run(q,32,5);checks["partial"]=x["committed_bytes"]==32 and x["archive_sha256"] is None
    y=a.run(q,64,5);checks["resume"]=y["new_bytes"]==len(fixture)-32 and y["archive_sha256"]==hashlib.sha256(fixture).hexdigest()
    z=a.run(q,64,5);checks["no_repeat"]=z["new_bytes"]==0 and z["archive_sha256"]==y["archive_sha256"]
    pp=q/"master30k_crowdsource_bulk"/(a.OBJECT+".part")
    with pp.open("r+b") as h:h.seek(5);h.write(b"x")
    try:a.run(q,64,5)
    except ValueError as e:checks["tamper_rejected"]="checkpoint hash mismatch" in str(e)
    else:checks["tamper_rejected"]=False
with tempfile.TemporaryDirectory() as t,patch.object(a,"identity",side_effect=ident),patch.object(a,"range_bytes",return_value=b"not gzip!"),patch.object(a,"MIN_FREE",0):
    try:a.run(Path(t),32,5)
    except ValueError as e:checks["wrong_format_rejected"]="not gzip" in str(e)
    else:checks["wrong_format_rejected"]=False
assert all(checks.values()),checks
print(json.dumps({"scope":"synthetic archive resume controls","checks":checks,"passed":sum(checks.values())}),flush=True)
# Real bytes only in quarantine. No extraction/admission or external data upload.
result=a.run(p)
assert result["new_bytes"]>0 or result["archive_sha256"],result
