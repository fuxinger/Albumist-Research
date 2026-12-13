"""Post-install isolated runtime functionality checks, generated fixtures only.
Depends on exact toolchain v2 local terminal. No installation or cloud provisioning."""
import datetime as dt, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path.home()/'.albumist-oci'
TASK='oracle-offensive-runtime-validation-v2'
JOB=ROOT/TASK
BUILD=ROOT/'oracle-offensive-toolchain-v3'
BUILD_BLOB='de9e0c227545a00b8292d5f89d9abe964afb2ccc'
GROUPS=('video','vision')
INFER=ROOT/'oracle-offensive-toolchain-v2'/'inference-env'
PRIOR=ROOT/'oracle-offensive-runtime-validation-v1'
HARD=900
WAIT=300
def need(ok,msg):
    if not ok:raise ValueError(msg)
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def read(p,n):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=n,'FILE_SCOPE')
    with p.open('rb') as f:
        b=f.read(n+1);need(len(b)<=n,'READ_BOUND');return b
def headroom():
    need(shutil.disk_usage(ROOT).free>=15*1024**3+128*1024**2,'DISK_RESERVE')
    with open('/proc/meminfo') as f:m=next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
    need(m>=12*1024**2,'RAM_RESERVE')
def env():
    e={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    e.update(PYTHONNOUSERSITE='1',OMP_NUM_THREADS='1',OMP_THREAD_LIMIT='1',OPENBLAS_NUM_THREADS='1')
    return e
def run(args,secs=25,cap=1024**2):
    p=subprocess.run([str(x) for x in args],cwd=str(JOB),env=env(),capture_output=True,timeout=secs)
    need(p.returncode==0,'RUNTIME_EXECUTION');need(len(p.stdout)<=cap,'OUTPUT_BOUND')
    return p.stdout
def executable(prefix,name):
    p=prefix/'bin'/name
    need(p.is_file() and os.access(p,os.X_OK) and prefix.resolve() in p.resolve().parents,'EXECUTABLE_SCOPE')
    return p
def verify_prefix(group,entry):
    need(entry.get('status')=='INSTALLED_AND_SMOKE_TESTED','PRIOR_SMOKE_REQUIRED')
    prefix=BUILD/(group+'-env')
    raw=read(BUILD/(group+'-pinned-plan.json'),4*1024**2)
    need(sha(raw)==entry['plan_sha256'],'PLAN_PIN')
    rows=json.loads(raw)
    need(type(rows) is list and len(rows)==entry['installed_metadata_matches']==entry['archive_sha256_verified'],'PACKAGE_COUNT')
    files=list((prefix/'conda-meta').glob('*.json'))
    need(len(files)==len(rows),'META_COUNT')
    d={x['name']:x for x in (json.loads(read(p,8*1024**2)) for p in files)}
    need(len(d)==len(rows),'META_UNIQUE')
    for r in rows:
        x=d[r['name']]
        need(x.get('version')==r['version'] and x.get('build')==r['build'],'META_PIN')
        for k in ('md5','sha256'):need(x.get(k) in (None,r[k]),'META_HASH')
    return prefix
def pdf_bytes():
    stream=b'BT /F1 14 Tf 10 30 Td (Albumist fixture) Tj ET\n'
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 120 60] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
        b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'endstream']
    data=bytearray(b'%PDF-1.4\n');offset=[0]
    for i,obj in enumerate(objects,1):
        offset.append(len(data));data.extend(('%d 0 obj\n'%i).encode()+obj+b'\nendobj\n')
    xref=len(data);data.extend(('xref\n0 %d\n0000000000 65535 f \n'%len(offset)).encode())
    for p in offset[1:]:data.extend(('%010d 00000 n \n'%p).encode())
    data.extend(('trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%(len(offset),xref)).encode())
    return bytes(data)
# Minimal ONNX protobuf fixture generated from the public ModelProto schema.
# IR 8, opset 13, Identity node, fixed float32 shape [1,3]. No weights or external files.
def vint(n):
    need(type(n) is int and n>=0,'PROTO_INT')
    b=bytearray()
    while n>127:b.append((n&127)|128);n>>=7
    b.append(n);return bytes(b)
def iv(f,n):return vint(f*8)+vint(n)
def bs(f,b):
    if isinstance(b,str):b=b.encode()
    return vint(f*8+2)+vint(len(b))+b
def identity_model():
    shape=bs(1,iv(1,1))+bs(1,iv(1,3))
    tensor=iv(1,1)+bs(2,shape)
    def value(n):return bs(1,n)+bs(2,bs(1,tensor))
    node=bs(1,'X')+bs(2,'Y')+bs(4,'Identity')
    graph=bs(1,node)+bs(2,'generated_identity')+bs(11,value('X'))+bs(12,value('Y'))
    return iv(1,8)+bs(2,'Albumist-generated-fixture')+bs(7,graph)+bs(8,iv(2,13))
def video(prefix):
    ff=executable(prefix,'ffmpeg');fp=executable(prefix,'ffprobe')
    dest=JOB/'generated-video.mkv'
    run([ff,'-v','error','-f','lavfi','-i','testsrc2=size=64x48:rate=10','-f','lavfi','-i','sine=frequency=440:sample_rate=8000','-t','1','-c:v','ffv1','-c:a','pcm_s16le','-threads','1',dest],40)
    j=json.loads(run([fp,'-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,nb_read_frames,sample_rate','-of','json',dest]))
    v=[s for s in j['streams'] if s['codec_type']=='video'];a=[s for s in j['streams'] if s['codec_type']=='audio']
    need(len(v)==len(a)==1,'STREAMS')
    need(v[0]['width']==64 and v[0]['height']==48 and v[0]['codec_name']=='ffv1' and int(v[0]['nb_read_frames'])==10,'VIDEO_FRAMES')
    need(a[0]['codec_name']=='pcm_s16le' and int(a[0]['sample_rate'])==8000,'AUDIO_STREAM')
    # Deterministic decoded-pixel checksum and frame count, no visual review.
    args=[ff,'-v','error','-threads','1','-i',dest,'-map','0:v:0','-f','framemd5','-']
    first=run(args);second=run(args)
    need(first==second and len([s for s in first.splitlines() if s and not s.startswith(b'#')])==10,'DECODE_PARITY')
    return dict(video_frames=10,audio_streams=1,decode_repeat_exact=True,frame_checksum_sha256=sha(first))
def pdf(prefix):
    src=JOB/'generated.pdf';src.write_bytes(pdf_bytes())
    p=executable(prefix,'pdfinfo');r=run([p,src])
    need(re.search(rb'(?m)^Pages:\s+1\s*$',r),'PDF_PAGE_COUNT')
    p=executable(prefix,'pdftoppm')
    run([p,'-r','72','-f','1','-l','1','-singlefile',src,JOB/'generated-page'])
    b=read(JOB/'generated-page.ppm',2*1024**2)
    need(b.startswith(b'P6\n120 60\n255\n') and len(b.split(b'\n',3)[3])==120*60*3,'PDF_RENDER_DIMENSIONS')
    text=executable(prefix,'pdftotext')
    need(b'Albumist fixture' in run([text,src,'-']),'PDF_TEXT')
    return dict(pdf_pages=1,raster_width=120,raster_height=60,generated_text_exact=True)
def image(prefix):
    # Isolated library helper: real generated PNG read/write, optional HEIF encode/decode.
    lib=prefix/'lib'/'libvips.so'
    if not lib.is_file():
        choices=sorted(p for p in (prefix/'lib').glob('libvips.so.*') if p.is_file())
        need(bool(choices),'VIPS_LIBRARY');lib=choices[0]
    need(prefix.resolve() in lib.resolve().parents,'VIPS_SCOPE')
    script=r"""import ctypes as c,json,sys
from pathlib import Path
v=c.CDLL(sys.argv[1]);p=Path(sys.argv[2])
v.vips_init.argtypes=[c.c_char_p];v.vips_init.restype=c.c_int
assert v.vips_init(b'Albumist-generated')==0
v.vips_image_new_from_memory_copy.argtypes=[c.c_void_p,c.c_size_t,c.c_int,c.c_int,c.c_int,c.c_int];v.vips_image_new_from_memory_copy.restype=c.c_void_p
v.vips_image_new_from_file.argtypes=[c.c_char_p];v.vips_image_new_from_file.restype=c.c_void_p
v.vips_image_write_to_file.argtypes=[c.c_void_p,c.c_char_p];v.vips_image_write_to_file.restype=c.c_int
for n in ('vips_image_get_width','vips_image_get_height','vips_image_get_bands'):
 f=getattr(v,n);f.argtypes=[c.c_void_p];f.restype=c.c_int
buf=c.create_string_buffer(bytes((i%256 for i in range(64*48*3))))
im=v.vips_image_new_from_memory_copy(buf,64*48*3,64,48,3,0);assert im
def check(ext):
 path=str(p/('generated.'+ext)).encode()
 if v.vips_image_write_to_file(im,path,c.c_void_p())!=0:return False
 d=v.vips_image_new_from_file(path,c.c_void_p())
 return bool(d and v.vips_image_get_width(d)==64 and v.vips_image_get_height(d)==48 and v.vips_image_get_bands(d)>=3)
assert check('png')
print(json.dumps({'vips_png_roundtrip':True,'heif_codec_roundtrip':check('heic'),'raw_decode_verified':False}))
"""
    return json.loads(run([sys.executable,'-I','-c',script,lib,JOB],40))
def python_check(group,prefix):
    py=executable(prefix,'python')
    if group=='inference':
        path=JOB/'identity.onnx';path.write_bytes(identity_model())
        script="""import json,sys,numpy as n,onnxruntime as o
opt=o.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
s=o.InferenceSession(sys.argv[1],sess_options=opt,providers=['CPUExecutionProvider'])
x=n.array([[1.25,-2,3]],dtype=n.float32)
y=s.run(['Y'],{'X':x})[0]
assert y.dtype==x.dtype and y.shape==x.shape and n.array_equal(x,y)
print(json.dumps({'generated_onnx_inference_exact':True,'runtime':o.__version__,'provider':s.get_providers()[0]}))"""
        return json.loads(run([py,'-I','-c',script,path],40))
    if group=='vision':
        script="""import json,numpy as n,cv2
cv2.setNumThreads(1)
x=n.zeros((64,64),n.uint8);x[16:48,16:48]=255
r=cv2.resize(x,(32,32),interpolation=cv2.INTER_NEAREST)
assert r.shape==(32,32) and int(n.count_nonzero(r))==256
assert cv2.countNonZero(cv2.absdiff(r,r))==0
print(json.dumps({'generated_resize_exact':True,'opencv':cv2.__version__}))"""
        return json.loads(run([py,'-I','-c',script],25))
    script="""import json,sys,duckdb,pyarrow as a,pyarrow.parquet as q
p=sys.argv[1];t=a.table({'id':[1,2,3],'score':[4,5,6]});q.write_table(t,p)
assert q.read_table(p).equals(t)
c=duckdb.connect(':memory:');c.execute('SET threads=1')
assert c.execute('SELECT count(*),sum(score) FROM read_parquet(?)',[p]).fetchone()==(3,15)
print(json.dumps({'parquet_roundtrip_exact':True,'duckdb_query_exact':True,'duckdb':duckdb.__version__,'pyarrow':a.__version__}))"""
    return json.loads(run([py,'-I','-c',script,JOB/'generated.parquet'],35))
def benchmark():
    # Generated linear kernel, same weights/inputs across all precision arms.
    # No external model, no media, no claim of product accuracy.
    prior=json.loads(read(PRIOR/'status.json',512*1024))
    need(prior.get('source_blob')=='2959dc6eca8cf93e0d09168ce1adee126080aa7a' and prior['groups']['inference']['metrics']['generated_onnx_inference_exact'] is True,'INFERENCE_PRIOR')
    build=ROOT/'oracle-offensive-toolchain-v2'
    previous=json.loads(read(build/'status.json',512*1024))
    need(previous.get('source_blob')=='ef67111d78fc45ebe05bba5eef157c2bbd000c16','INFERENCE_SOURCE')
    r=previous['groups']['inference']
    need(sha(read(build/'inference-pinned-plan.json',4*1024**2))==r['plan_sha256'],'INFERENCE_PLAN')
    py=executable(INFER,'python')
    script=r"""import json,math,statistics,time
import numpy as n
import onnxruntime as o
def vi(x):
 b=bytearray()
 while x>127:b.append((x&127)|128);x>>=7
 b.append(x);return bytes(b)
def iv(f,x):return vi(f*8)+vi(x)
def bs(f,x):
 if isinstance(x,str):x=x.encode()
 return vi(f*8+2)+vi(len(x))+x
def value(name,typ,shape):
 sh=b''.join(bs(1,iv(1,d)) for d in shape)
 return bs(1,name)+bs(2,bs(1,iv(1,typ)+bs(2,sh)))
def tensor(name,typ,a):
 return b''.join(iv(1,d) for d in a.shape)+iv(2,typ)+bs(8,name)+bs(9,a.tobytes(order='C'))
def model(op,ins,out,initial,types,oshape):
 node=b''.join(bs(1,x) for x in ins)+bs(2,'Y')+bs(4,op)
 graph=bs(1,node)+bs(2,'generated_matmul')
 for name,typ,a in initial:graph+=bs(5,tensor(name,typ,a))
 graph+=bs(11,value('X',types[0],(16,256)))+bs(12,value('Y',types[1],oshape))
 return iv(1,8)+bs(2,'Albumist-generated')+bs(7,graph)+bs(8,iv(2,13))
rng=n.random.default_rng(20261213)
x=rng.uniform(-1,1,(16,256)).astype(n.float32);w=rng.uniform(-.25,.25,(256,256)).astype(n.float32)
ref=x.astype(n.float64)@w.astype(n.float64)
sx=n.float32(1/127);sw=n.float32(.25/127);sy=n.float32(8/127)
qx=n.clip(n.rint(x/sx)+128,0,255).astype(n.uint8);qw=n.clip(n.rint(w/sw),-127,127).astype(n.int8)
fp32=model('MatMul',['X','W'],'Y',[('W',1,w)],(1,1),(16,256))
fp16=model('MatMul',['X','W'],'Y',[('W',10,w.astype(n.float16))],(10,10),(16,256))
# Quantized input and weights, quantized output. Include input quantization and output
# dequantization in timing, excluding session creation, identical pre-warm.
int8=model('QLinearMatMul',['X','xs','xz','W','ws','wz','ys','yz'],'Y',
 [('xs',1,n.array(sx,n.float32)),('xz',2,n.array(128,n.uint8)),('W',3,qw),('ws',1,n.array(sw,n.float32)),('wz',3,n.array(0,n.int8)),('ys',1,n.array(sy,n.float32)),('yz',2,n.array(128,n.uint8))],(2,2),(16,256))
results=[]
for threads in (1,2,4):
 for name,raw in [('fp32',fp32),('fp16',fp16),('int8',int8)]:
  r=dict(precision=name,threads=threads,model_bytes=len(raw))
  try:
   opt=o.SessionOptions();opt.intra_op_num_threads=threads;opt.inter_op_num_threads=1
   opt.execution_mode=o.ExecutionMode.ORT_SEQUENTIAL
   s=o.InferenceSession(raw,sess_options=opt,providers=['CPUExecutionProvider'])
   def calc():
    if name=='fp32':return s.run(['Y'],{'X':x})[0].astype(n.float64)
    if name=='fp16':return s.run(['Y'],{'X':x.astype(n.float16)})[0].astype(n.float64)
    q=n.clip(n.rint(x/sx)+128,0,255).astype(n.uint8)
    return (s.run(['Y'],{'X':q})[0].astype(n.float64)-128)*float(sy)
   for _ in range(5):calc()
   times=[]
   for _ in range(21):
    start=time.perf_counter_ns();y=calc();times.append((time.perf_counter_ns()-start)/1000)
   assert y.shape==ref.shape and n.isfinite(y).all()
   err=n.abs(y-ref);den=n.linalg.norm(ref)
   r.update(status='measured',median_us=statistics.median(times),p95_us=sorted(times)[19],max_abs_error=float(err.max()),rmse=float(n.sqrt(n.mean(err**2))),relative_l2=float(n.linalg.norm(y-ref)/den),top1_agreement=float(n.mean(n.argmax(y,axis=1)==n.argmax(ref,axis=1))))
  except Exception as e:r.update(status='blocked',error_type=type(e).__name__)
  results.append(r)
print(json.dumps({'arms':results,'input_shape':[16,256],'weight_shape':[256,256],'repeats':21,'provider':'CPUExecutionProvider','synthetic_only':True},allow_nan=False))
"""
    return json.loads(run([py,'-I','-c',script],150))
def publish(report):
    sys.path.insert(0,str(ROOT));import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=('refs/heads/oracle-'+TASK+'-terminal').encode()
    with (ROOT/'telemetry.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='runtime-validation-',dir=str(ROOT)) as tmp:
            repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
            dest=repo/('oracle-'+TASK+'.json')
            with dest.open('x') as out:json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'Private generated runtime validation aggregate',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')
class Controls(unittest.TestCase):
    def test_varint(self):self.assertEqual(vint(300),b'\xac\x02')
    def test_identity(self):self.assertIn(b'Identity',identity_model());self.assertEqual(identity_model(),identity_model())
    def test_pdf_xref(self):
        b=pdf_bytes();p=int(b.split(b'startxref\n')[1].splitlines()[0]);self.assertEqual(b[p:p+4],b'xref')
    def test_pdf_object_offsets(self):
        b=pdf_bytes();lines=b.split(b'xref\n')[1].splitlines()[2:7]
        for i,s in enumerate(lines,1):self.assertTrue(b[int(s[:10]):].startswith(('%d 0 obj\n'%i).encode()))
    def test_pdf_deterministic(self):self.assertEqual(pdf_bytes(),pdf_bytes())
def worker():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);start=time.monotonic()
    report=dict(schema='albumist-oracle-offensive-runtime-validation-v2',started_utc=stamp(),source_blob=blob(Path(__file__).read_bytes()),groups={},scope='Generated video and vision controls after toolchain-v3 terminal plus measured ONNX FP32/FP16/INT8 matrix-kernel benchmark. No real corpus, external models, native iPhone or scientific approval.',manual_media_review=False,private_media_accessed=False,scientific_admission=False,new_cloud_resources=False)
    try:
        need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD)<t.DEADLINE,'SCOPE')
        p=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
        need(p.wasSuccessful() and p.testsRun==5,'FIXTURES');report['fixture_controls']=p.testsRun
        with (ROOT/'offensive-package-build.lock').open('a') as lock:
            while True:
                need(time.monotonic()-start<WAIT,'DEPENDENCY_WAIT_BOUND')
                p=BUILD/'status.json'
                if p.is_file() and not p.is_symlink():
                    raw=read(p,512*1024);prior=json.loads(raw)
                    need(prior.get('source_blob')==BUILD_BLOB,'BUILD_SOURCE')
                    if prior.get('status') in ('TOOLCHAIN_COMPLETE','TOOLCHAIN_PARTIAL_OR_BLOCKED','TOOLCHAIN_BLOCKED'):
                        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
                        except BlockingIOError:pass
                time.sleep(10)
            report.update(toolchain_terminal=prior['status'],toolchain_status_sha256=sha(raw))
            for g in GROUPS:
                headroom();before=time.monotonic()
                e=prior.get('groups',{}).get(g,{})
                if e.get('status')!='INSTALLED_AND_SMOKE_TESTED':
                    report['groups'][g]=dict(status='SKIPPED_PRIOR_NOT_VERIFIED');continue
                try:
                    prefix=verify_prefix(g,e)
                    result={'video':video,'image':image,'pdf':pdf}[g](prefix) if g in ('video','image','pdf') else python_check(g,prefix)
                    report['groups'][g]=dict(status='GENERATED_CONTROL_PASSED',metrics=result,elapsed_seconds=round(time.monotonic()-before,3))
                except Exception as ex:
                    r=dict(status='CONTROL_BLOCKED',error_type=type(ex).__name__)
                    if isinstance(ex,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(ex)):r['reason']=str(ex)
                    report['groups'][g]=r
            headroom()
            try:report['precision_benchmark']=benchmark()
            except Exception as ex:report['precision_benchmark']=dict(status='BLOCKED',error_type=type(ex).__name__,reason=str(ex) if isinstance(ex,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(ex)) else 'BENCHMARK_FAILURE')
        report['status']='RUNTIME_VALIDATION_COMPLETE' if all(x['status']=='GENERATED_CONTROL_PASSED' for x in report['groups'].values()) and 'arms' in report.get('precision_benchmark',{}) else 'RUNTIME_VALIDATION_PARTIAL_OR_BLOCKED'
    except Exception as e:
        report.update(status='RUNTIME_VALIDATION_BLOCKED',error_type=type(e).__name__)
        if isinstance(e,ValueError) and re.fullmatch('[A-Z0-9_]{1,60}',str(e)):report['reason']=str(e)
    report.update(utc=stamp(),elapsed_seconds=round(time.monotonic()-start,3))
    with (JOB/'status.json').open('x') as out:json.dump(report,out,sort_keys=True,allow_nan=False);out.write('\n');out.flush();os.fsync(out.fileno())
    publish(report);return 0 if report['status']=='RUNTIME_VALIDATION_COMPLETE' else 75
def launch():
    sys.path.insert(0,str(ROOT));import telemetry as t
    os.umask(0o077);need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<t.DEADLINE,'SCOPE')
    headroom();JOB.mkdir(mode=0o700);own=JOB/'worker.py';shutil.copyfile(__file__,own)
    need(blob(own.read_bytes())==blob(Path(__file__).read_bytes()),'WORKER_PIN')
    with (JOB/'worker.log').open('xb') as log:
        proc=subprocess.Popen(['/usr/bin/timeout','--kill-after=5',str(HARD),sys.executable,str(own),'--worker'],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True,env=env())
    time.sleep(2);need(proc.poll() is None,'WORKER_EXITED')
    print('RUNTIME_VALIDATION_WORKER_LAUNCHED_NOT_COMPLETED');return 0
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--selftest']:unittest.main(argv=[sys.argv[0]])
    elif a==['--worker']:sys.exit(worker())
    else:need(not a,'ARGUMENTS');sys.exit(launch())
