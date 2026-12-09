import json,sys,subprocess,tempfile,hashlib,math,bisect
from pathlib import Path
import numpy as np,cv2 as cv
W,H=96,64
FPS=25
N=150
REGIMES=('regular','dense_early','dense_late','event_sparse')

def cmd(args,data=None):
 p=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
 return p.stdout

def frame(seed,i):
 # synthetic pixels, index in 8 binary marker blocks; no selection method reads marker except oracle decoding
 a=np.full((H,W,3),30,np.uint8);rng=np.random.default_rng(seed)
 for k in range(12):
  x,y=rng.integers([0,12],[W-7,H-7]);c=tuple(int(v) for v in rng.integers(30,200,3));cv.rectangle(a,(int(x),int(y)),(int(x+6),int(y+6)),c,-1)
 cv.circle(a,(int(10+i%76),42),6,(190,170,50),-1)
 if 50<=i<75:cv.rectangle(a,(30,17),(59,34),(20,40,240),-1)
 for k in range(8):a[:8,k*8:k*8+8]=255*((i>>k)&1)
 return a

def ids(raw):
 a=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);return [sum(int(im[:8,k*8:k*8+8].mean()>128)<<k for k in range(8)) for im in a]

def choose(i,reg):
 if i in (0,N-1):return True
 if reg=='regular':return i%5==0
 if reg=='dense_early':return i<50 or i%10==0
 if reg=='dense_late':return i>=100 or i%10==0
 return (i%20==0) if 50<=i<75 else i%2==0

def run():
 rows=[];targets=list(range(6));versions={k:cmd([k,'-version']).decode().splitlines()[0] for k in ('ffmpeg','ffprobe')}
 with tempfile.TemporaryDirectory() as tmp:
  for seed in range(251,257):
   data=b''.join(frame(seed,i).tobytes() for i in range(N))
   for reg in REGIMES:
    expected=[i for i in range(N) if choose(i,reg)];expr='+'.join(f'eq(n,{i})' for i in expected)
    out=Path(tmp)/'clip.mkv';cmd(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-vf',f"select='{expr}'",'-fps_mode','passthrough','-c:v','ffv1','-threads','1',str(out)],data)
    probe=json.loads(cmd(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(out)]));times=[float(f['best_effort_timestamp_time']) for f in probe['frames']]
    raw=cmd(['ffmpeg','-v','error','-i',str(out),'-map','0:v:0','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-threads','1','pipe:1']);decoded=ids(raw)
    assert decoded==expected and len(times)==len(decoded) and all(abs(t-i/FPS)<1e-8 for t,i in zip(times,decoded))
    active=[max(0,bisect.bisect_right(times,t)-1) for t in targets]
    ix=[int(j*len(times)/6) for j in range(6)]
    near=[min(range(len(times)),key=lambda i:abs(times[i]-t)) for t in targets]
    sampled=ids(cmd(['ffmpeg','-v','error','-i',str(out),'-vf','fps=1:start_time=0:round=up','-frames:v','6','-f','rawvideo','-pix_fmt','bgr24','-threads','1','pipe:1']))
    assert len(sampled)==6 and set(sampled)<=set(decoded)
    mapping={'index':[decoded[i] for i in ix],'nearest':[decoded[i] for i in near],'display':[decoded[i] for i in active],'ffmpeg_fps':sampled};truth=mapping['display']
    metrics={m:{'exact':sum(a==b for a,b in zip(s,truth)),'mae':sum(abs(a-b)/FPS for a,b in zip(s,truth))/6,'event_at_2':50<=s[2]<75,'event_any':any(50<=a<75 for a in s)} for m,s in mapping.items()}
    rows.append(dict(seed=seed,regime=reg,source_frames=expected,pts=times,clip_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),decoded_sha256=hashlib.sha256(raw).hexdigest(),selected=mapping,metrics=metrics))
 summary={r:{m:{'exact':sum(x['metrics'][m]['exact'] for x in rows if r=='all' or x['regime']==r),'mae':float(np.mean([x['metrics'][m]['mae'] for x in rows if r=='all' or x['regime']==r])),'event_at_2':sum(x['metrics'][m]['event_at_2'] for x in rows if r=='all' or x['regime']==r),'event_any':sum(x['metrics'][m]['event_any'] for x in rows if r=='all' or x['regime']==r)} for m in mapping} for r in ('all',*REGIMES)}
 result=dict(versions=versions,rows=rows,targets=targets,summary=summary,unobservable_witness={'source_event_frame':51,'regime':'event_sparse','retained':choose(51,'event_sparse'),'same_encoded_video_if_only_unretained_frame_changes':True})
 Path(sys.argv[1]).write_text(json.dumps(result,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
