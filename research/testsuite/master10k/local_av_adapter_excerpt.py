def executable(policy,key):
 x=policy[key];p=Path(x["path"]).resolve();need(p.is_file() and file_sha(p)==x["sha256"],"missing or changed pinned runtime "+key);return p
def ocr(im,arm,policy):
 exe=executable(policy,"tesseract");data=Path(policy["tessdata_dir"]).resolve();langs=policy["languages"]
 need(bool(langs) and all(re.fullmatch(r"[a-zA-Z0-9_]+",x) for x in langs),"invalid OCR languages")
 for l in langs:need(file_sha(safe(data,l+".traineddata"))==policy["language_sha256"][l],"OCR language changed")
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"input.png";im.save(p)
  q=subprocess.run([str(exe),str(p),"stdout","--tessdata-dir",str(data),"-l","+".join(langs),"--psm","6" if arm=="tesseract-block" else "3"],capture_output=True,timeout=120)
  need(q.returncode==0,"OCR runtime failed");return q.stdout.decode("utf-8").rstrip("\n\f")
def shot_boundaries(raw,arm,policy):
 exe=executable(policy,"ffmpeg");fps=policy["sample_fps"];limit=policy["max_video_seconds"]
 need(finite(fps) and 0<fps<=4 and finite(limit) and 0<limit<=180,"invalid video bounds")
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"media";p.write_bytes(raw)
  q=subprocess.run([str(exe),"-nostdin","-v","error","-i",str(p),"-t",str(limit),"-an","-sn","-vf",f"fps={fps},scale=64:64,format=rgb24","-f","rawvideo","pipe:1"],capture_output=True,timeout=120)
  need(q.returncode==0 and len(q.stdout)%12288==0,"video decoding failed")
  a=np.frombuffer(q.stdout,dtype=np.uint8).reshape(-1,64,64,3).astype(np.float32)/255;need(len(a)>1,"not enough frames")
  if arm=="frame-difference":s=np.mean(abs(np.diff(a,axis=0)),axis=(1,2,3))
  else:
   v=np.stack([np.concatenate([np.histogram(x[:,:,k],bins=16,range=(0,1))[0]/4096 for k in range(3)]) for x in a]);s=np.sum(abs(np.diff(v,axis=0)),axis=1)/6
  return [float((i+1)/fps) for i in np.flatnonzero(s>=policy["thresholds"][arm])]
