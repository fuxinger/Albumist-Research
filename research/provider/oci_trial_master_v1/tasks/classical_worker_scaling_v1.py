"""One bounded generated-only classical descriptor scaling diagnostic.
No model gate, corpus read, detached worker, install, or server configuration change.
"""
import concurrent.futures as cf
import datetime as dt
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import resource
import shutil
import stat
import statistics
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request

TASK = 'classical-worker-scaling-v1'
REF = '5bfbd5d442442bf8318441d0ed669c8f43cbadbb'
PINS = {'extract_classical.py':'5342e65dc55e9b6096a22349070c4c2059afd239',
        'sample_plan.py':'b4d639058938fc8cbb47ec78a6c0972599859b97',
        'frozen_media_reader.py':'8c7a475e98a42e509d802dd50ce13aaf0ece817f',
        'input_gate.py':'41c682fcc4b3b698dfec2b790b4e5ef260dea118'}
N = 96
ORDER = (4, 6, 6, 4, 4, 6)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def blob(raw):
    return hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def headroom():
    with open('/proc/meminfo') as f:
        avail = next(int(s.split()[1])/2**20 for s in f if s.startswith('MemAvailable:'))
    return avail, shutil.disk_usage('/').free/2**30


def known_locks(root):
    """Only direct existing job worker.lock files; not a complete inventory."""
    dirs = list(root.iterdir())
    need(len(dirs) <= 512, 'LOCK_DIRECTORY_BOUND')
    checked = 0
    for d in dirs:
        if d.is_symlink() or not d.is_dir():
            continue
        p = d/'worker.lock'
        try:
            fd = os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        except FileNotFoundError:
            continue
        try:
            s = os.fstat(fd)
            need(stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid(),'LOCK_SCOPE')
            try:
                fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError('KNOWN_WORKER_ACTIVE')
            checked += 1
        finally:
            os.close(fd)
    need(checked > 0,'KNOWN_LOCKS_UNAVAILABLE')
    return checked


def cpu():
    with open('/proc/stat') as f:
        v = tuple(int(x) for x in f.readline().split()[1:9])
    need(len(v)==8,'CPU_COUNTERS')
    return v


def low_busy(a,b):
    d = [y-x for x,y in zip(a,b)]
    need(len(d)==8 and min(d)>=0 and sum(d)>0,'CPU_DELTA')
    return 100*sum(d[i] for i in (0,1,2,4,5,6,7))/sum(d) <= 20


def compare(descriptor, np, Image):
    # Generated input, fixed corpus and ordering, no original/holdout photos.
    rng = np.random.default_rng(20261213)
    images = []
    for _ in range(N):
        a = rng.integers(0,256,(512,768,3),dtype=np.uint8)
        with io.BytesIO() as out:
            Image.fromarray(a).save(out,format='JPEG',quality=85)
            images.append(out.getvalue())
    need(sum(map(len,images))<64*1024**2,'FIXTURE_BOUND')
    def work(raw):
        with Image.open(io.BytesIO(raw)) as im:
            return descriptor(im)
    expected = None
    rows = []
    for workers in ORDER:
        mem,disk = headroom()
        need(mem>=12 and disk>=15,'HEADROOM')
        start = time.perf_counter(); c = time.process_time()
        with cf.ThreadPoolExecutor(max_workers=workers) as pool:
            result = np.stack(list(pool.map(work,images)))
        elapsed = time.perf_counter()-start
        cpu_seconds = time.process_time()-c
        need(result.shape==(N,336) and np.isfinite(result).all(),'FEATURES')
        if expected is None:
            expected = result.copy()
        need(np.array_equal(result,expected),'FEATURE_PARITY')
        rows.append(dict(workers=workers,seconds=round(elapsed,6),images_per_second=round(N/elapsed,3),cpu_seconds=round(cpu_seconds,6),memory_available_before_gib=round(mem,3)))
    return dict(generated_images=N,order=list(ORDER),runs=rows,bitwise_feature_parity=True,
                peak_process_rss_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,3),
                medians={str(w):statistics.median(r['seconds'] for r in rows if r['workers']==w) for w in (4,6)},
                numpy=np.__version__,pillow=Image.__version__)


def run(root, folder):
    need(len(os.sched_getaffinity(0))>=7,'AFFINITY')
    checked=known_locks(root)
    mem,disk=headroom();need(mem>=12 and disk>=15,'HEADROOM')
    a=cpu();time.sleep(2);need(low_busy(a,cpu()),'HOST_BUSY')
    for name,pin in PINS.items():
        url='https://raw.githubusercontent.com/fuxinger/Albumist-Research/'+REF+'/research/testsuite/master10k/'+name
        with urllib.request.urlopen(url,timeout=10) as res:
            need(res.geturl()==url,'SOURCE_REDIRECT');raw=res.read(131073)
        need(len(raw)<=131072 and blob(raw)==pin,'SOURCE_PIN')
        (folder/name).write_bytes(raw)
    py=root/'generated-multisuite-stress-v1'/'venv'/'bin'/'python'
    need(py.is_file(),'EXISTING_RUNTIME')
    own=folder/'scaling.py';shutil.copyfile(__file__,own)
    env={k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
    env.update(PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    need(known_locks(root)==checked,'LOCK_INVENTORY_CHANGED')
    a=cpu();time.sleep(1);need(low_busy(a,cpu()),'HOST_BUSY_BEFORE_BENCHMARK')
    p=subprocess.run([str(py),str(own),'--compare'],cwd=str(folder),env=env,capture_output=True,text=True,timeout=80)
    need(p.returncode==0 and len(p.stdout)<16384,'BENCHMARK_PROCESS')
    result=json.loads(p.stdout)
    need(result.get('bitwise_feature_parity') is True and result.get('order')==list(ORDER),'RESULT_SCOPE')
    return dict(result,known_unlocked_worker_locks=checked,source_pins_verified=len(PINS),source_revision=REF)


def publish(root, report):
    sys.path.insert(0,str(root))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-classical-worker-scaling-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='scaling-receipt-',dir=str(root)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-classical-worker-scaling-v1.json'
        need(not dest.exists() and not dest.is_symlink(),'REPORT_PATH')
        with dest.open('x') as out:
            json.dump(report,out,sort_keys=True,indent=2,allow_nan=False);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private bounded classical worker scaling evidence',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def main():
    root=Path.home()/'.albumist-oci';sys.path.insert(0,str(root));import telemetry as t
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<t.DEADLINE,'SCOPE')
    started=stamp();report=dict(schema='albumist-classical-worker-scaling-v1',started_utc=started,
        source_blob=blob(Path(__file__).read_bytes()),worker_inventory_verified=False,
        dispatch_authorized=False,holdout_used=False,scientific_admission=False)
    try:
        with tempfile.TemporaryDirectory(prefix='classical-scaling-',dir=str(root)) as tmp:
            report.update(run(root,Path(tmp)))
        report['status']='SCALING_VERIFIED'
    except (ValueError,OSError,subprocess.TimeoutExpired,KeyError) as e:
        report.update(status='SCALING_BLOCKED',reason=str(e) if isinstance(e,ValueError) and str(e).isupper() and len(str(e))<60 else 'FORMAT_OR_RUNTIME_ERROR')
    report['utc']=stamp();publish(root,report)
    return 0 if report['status']=='SCALING_VERIFIED' else 75


class Controls(unittest.TestCase):
    def test_idle(self):
        self.assertTrue(low_busy((0,)*8,(1,0,0,99,0,0,0,0)))
    def test_busy(self):
        self.assertFalse(low_busy((0,)*8,(40,0,0,60,0,0,0,0)))
    def test_reset(self):
        with self.assertRaises(ValueError):low_busy((1,)*8,(0,)*8)
    def test_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);d=root/'job';d.mkdir();p=d/'worker.lock';p.touch()
            self.assertEqual(known_locks(root),1)
            with p.open('r') as f:
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
                with self.assertRaises(ValueError):known_locks(root)
    def test_no_locks(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):known_locks(Path(tmp))


if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:
        unittest.main(argv=[sys.argv[0]])
    elif sys.argv[1:]==['--compare']:
        import numpy as np
        from PIL import Image
        from extract_classical import descriptor
        os.nice(10)
        print(json.dumps(compare(descriptor,np,Image),sort_keys=True))
    else:
        need(not sys.argv[1:],'ARGUMENTS');sys.exit(main())
