import json,io,math,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from portable_media_probe import check_media
from evaluate_native import evaluate
checks=[]
def ck(n,x):
 assert x,n
 checks.append(n)
def equal(a,b):
 if isinstance(a,bool) or isinstance(b,bool):return a is b
 if type(a) in (float,int) and type(b) in (float,int):return math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-10)
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
 return a==b
fixtures=json.loads(Path(__file__).with_name("native_metric_parity_fixtures.json").read_text())["fixtures"]
for x in fixtures:
 ck("native parity "+x["plan"]["task"]+" "+x["plan"]["metric"],equal(evaluate(x["plan"],x["refs"],x["prediction"]),x["expected"]))
im=Image.new("RGB",(40,24),"white");ImageDraw.Draw(im).rectangle((1,1,15,12),fill="black");exif=Image.Exif();exif[274]=6
b=io.BytesIO();im.save(b,format="JPEG",exif=exif);raw=b.getvalue();h=hashlib.sha256(raw).hexdigest()
for arm in ("verify-first","stage-first"):
 for invariant in ("bytes-roundtrip","stable-id","idempotent","corruption-rejected","image-decode","orientation-preserved","path-confined","delete-derived","source-unchanged"):
  result,detail=check_media(raw,h,"natural_photo",arm,invariant)
  ck("portable "+arm+" "+invariant,result)
print(json.dumps({"status":"PASS_SYNTHETIC_PORTABLE_AND_NATIVE_METRIC_PARITY","count":len(checks),"metric_parity_count":len(fixtures),"portable_count":len(checks)-len(fixtures),"checks":checks,"scope":"Generated control media and reference results only, no real corpus inference or native Apple tests."}))
