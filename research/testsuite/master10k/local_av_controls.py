#!/usr/bin/env python3
"""Reproduce the local synthetic OCR/shot controls with the actual specialist functions.
Run only where the pinned local executables and language models are available.
Original local execution used the exact function excerpt blob recorded in evidence.
"""
import json,shutil,platform,subprocess,tempfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from specialist_candidates import ocr,shot_boundaries,file_sha
def main():
 checks=[];results={}
 def ck(n,x):checks.append({"name":n,"pass":bool(x)})
 t=Path(shutil.which("tesseract"));f=Path(shutil.which("ffmpeg"));data=Path("/usr/share/tesseract-ocr/5/tessdata");langs=["eng","deu"];pin=lambda p:{"path":str(p),"sha256":file_sha(p)}
 policy={"tesseract":pin(t),"tessdata_dir":str(data),"languages":langs,"language_sha256":{l:file_sha(data/(l+".traineddata")) for l in langs},"ffmpeg":pin(f),"sample_fps":4,"max_video_seconds":4,"thresholds":{"frame-difference":.2,"histogram-difference":.3}}
 im=Image.new("RGB",(1400,400),"white");draw=ImageDraw.Draw(im);font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",60);expected="Albumist Research\nMünchen 2026";draw.multiline_text((60,60),expected,font=font,fill="black",spacing=25)
 for arm in ["tesseract-block","tesseract-auto"]:
  value=ocr(im,arm,policy);results[arm]=value;ck(arm+" exact two-line multilingual fixture",value==expected)
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"colors.mkv";q=subprocess.run([str(f),"-nostdin","-v","error","-f","lavfi","-i","color=c=red:s=64x64:r=4:d=1","-f","lavfi","-i","color=c=blue:s=64x64:r=4:d=1","-filter_complex","[0:v][1:v]concat=n=2:v=1:a=0","-c:v","ffv1",str(p)],capture_output=True);assert q.returncode==0,q.stderr
  for arm in ["frame-difference","histogram-difference"]:
   v=shot_boundaries(p.read_bytes(),arm,policy);results[arm]=v;ck(arm+" exact one-second cut",v==[1.0])
  p=Path(d)/"constant.mkv";q=subprocess.run([str(f),"-nostdin","-v","error","-f","lavfi","-i","color=c=red:s=64x64:r=4:d=2","-c:v","ffv1",str(p)],capture_output=True);assert q.returncode==0,q.stderr
  for arm in ["frame-difference","histogram-difference"]:ck(arm+" no false cut on constant fixture",shot_boundaries(p.read_bytes(),arm,policy)==[])
 print(json.dumps({"status":"SYNTHETIC_LOCAL_OCR_VIDEO_OBSERVED","count":len(checks),"checks":checks,"results":results,"runtime":{"python":platform.python_version(),"numpy":np.__version__,"tesseract":subprocess.check_output([str(t),"--version"],text=True).splitlines()[0],"ffmpeg":subprocess.check_output([str(f),"-version"],text=True).splitlines()[0]},"pins":policy},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
