import admit, hashlib, io, tempfile, pathlib, json
from PIL import Image, __version__
sha=lambda b:hashlib.sha256(b).hexdigest()
def image(o=1,fmt='JPEG'):
 b=io.BytesIO(); im=Image.new('RGB',(9,5),'red'); ex=Image.Exif();ex[274]=o;im.save(b,format=fmt,exif=ex);return b.getvalue()
for o in range(1,9):
 b=image(o); r=admit.inspect_bytes(b,sha(b)); assert r['upright_wh']==([5,9] if o>=5 else [9,5]) and r['orientation']==o and r['status']=='byte_verified_review_pending'
b=image();bad=[(b,'bad'),(b,'0'*64),(b'',sha(b'')),(b[:-20],sha(b[:-20])),(image(fmt='PNG'),sha(image(fmt='PNG'))),(image(9),sha(image(9)))]
rejected=0
for d,h in bad:
 try: admit.inspect_bytes(d,h)
 except (ValueError,OSError,SyntaxError): rejected+=1
assert rejected==len(bad)
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d);(p/'valid.jpg').write_bytes(b);(p/'link.jpg').symlink_to(p/'valid.jpg');assert admit.inspect_path(p,'valid',sha(b))['sha256']==sha(b)
 for name in ('../valid','missing','link'):
  try: admit.inspect_path(p,name,sha(b))
  except ValueError: rejected+=1
assert rejected==9
print(json.dumps({'pillow':__version__,'orientation_cases':8,'positive_file':1,'negative_rejected':rejected,'actual_candidate_images':0}))
