import json,sys,hashlib,tempfile
from pathlib import Path
import numpy as np,cv2 as cv
from probe import cmd,choose,REGIMES,FPS,N,W,H
cv.setNumThreads(1)
METHODS=('phase','flow')
UNITS=('nominal','average','pts')
def run():
 rows=[];rng=np.random.default_rng(255251)
 tex=(rng.random((H,W))*255).astype(np.uint8);tex=cv.GaussianBlur(tex,(3,3),.65)
 periodic=np.tile(tex[:,:12],(1,W//12))
 with tempfile.TemporaryDirectory() as tmp:
  for name,texture in [('random',tex),('periodic',periodic)]:
   for speed in (15,40,80):
    seq=[cv.warpAffine(texture,np.float32([[1,0,speed*i/FPS],[0,1,0]]),(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP) for i in range(N)]
    data=b''.join(cv.cvtColor(a,cv.COLOR_GRAY2BGR).tobytes() for a in seq)
    for reg in REGIMES:
     expected=[i for i in range(N) if choose(i,reg)];expr='+'.join(f'eq(n,{i})' for i in expected);out=Path(tmp)/'clip.mkv'
     cmd(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-vf',f"select='{expr}'",'-fps_mode','passthrough','-c:v','ffv1','-threads','1',str(out)],data)
     times=[float(f['best_effort_timestamp_time']) for f in json.loads(cmd(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(out)]))['frames']]
     raw=cmd(['ffmpeg','-v','error','-i',str(out),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-threads','1','pipe:1']);frames=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)[:,:,:,0]
     assert len(times)==len(frames)==len(expected) and all(abs(t-i/FPS)<1e-8 and np.array_equal(f,seq[i]) for t,i,f in zip(times,expected,frames))
     rate=(len(times)-1)/(times[-1]-times[0]);pairs=[]
     for j in range(1,len(times)):
      a,b=frames[j-1],frames[j];dt=times[j]-times[j-1];(dx,dy),response=cv.phaseCorrelate(a.astype(np.float32),b.astype(np.float32));flow=cv.calcOpticalFlowFarneback(a,b,None,.5,3,15,3,5,1.2,0);fx=float(np.median(flow[8:-8,8:-8,0]));measure={'phase':float(dx),'flow':fx}
      estimates={m:{'nominal':v*FPS,'average':v*rate,'pts':v/dt} for m,v in measure.items()}
      pairs.append({'t0':times[j-1],'t1':times[j],'dt':dt,'dx':measure,'response':float(response),'accepted':bool(response>=.3 and dt<=.20000001),'estimates':estimates})
     rows.append({'texture':name,'speed':speed,'regime':reg,'clip_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'decoded_sha256':hashlib.sha256(raw).hexdigest(),'average_rate':rate,'pairs':pairs})
 def agg(rr):
  return {m:{u:{'mae':float(np.mean([np.mean([abs(p['estimates'][m][u]-r['speed']) for p in r['pairs']]) for r in rr])),'within5':float(np.mean([np.mean([abs(p['estimates'][m][u]-r['speed'])<=5 for p in r['pairs']]) for r in rr]))} for u in UNITS} for m in METHODS}
 summary={n:agg([r for r in rows if n=='all' or r['texture']==n]) for n in ('all','random','periodic')}
 by_regime={n:agg([r for r in rows if r['regime']==n]) for n in REGIMES}
 gate={}
 for name in ('random','periodic'):
  pp=[(r,p) for r in rows if r['texture']==name for p in r['pairs']];accepted=[abs(p['estimates']['phase']['pts']-r['speed']) for r,p in pp if p['accepted']];gate[name]={'accepted':len(accepted),'total':len(pp),'mae':float(np.mean(accepted)) if accepted else None,'within5':float(np.mean(np.array(accepted)<=5)) if accepted else None}
 witness=bool(np.array_equal(periodic,np.roll(periodic,12,axis=1)));assert witness
 data=dict(rows=rows,summary=summary,by_regime=by_regime,gate=gate,periodic_witness=witness,versions={'opencv':cv.__version__,'numpy':np.__version__},texture_sha256={n:hashlib.sha256(x.tobytes()).hexdigest() for n,x in [('random',tex),('periodic',periodic)]});Path(sys.argv[1]).write_text(json.dumps(data,indent=2));print(json.dumps({k:v for k,v in data.items() if k!='rows'},indent=2))
if __name__=='__main__':run()
