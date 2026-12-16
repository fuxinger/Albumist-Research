"""One-shot, reversible dashboard deployment candidate. Not a queue submission.
Only existing unprivileged private web service; no runner or cron writes.
Control lane may coexist with a single known compute worker under measured reserves.
"""
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

UTC = dt.timezone.utc
R = Path.home()/'.albumist-oci'
D = R/'mission-control-v1'
DEADLINE = dt.datetime(2026,12,21,15,23,tzinfo=UTC)
BRANCH = 'chatgpt/mission-control-v38-release-candidate'
COMMIT = 'c46027480782ee6f14c141aae58412821b222dec'
PINS = {'index.html':'5a84edacbf728d1049cb24f5b1b5f5245ecfd729',
        'server.py':'11940b27b46eda0eee8fc5973d0acd4fa5956926',
        'oracle_pipeline.py':'26c4b741d637947a9ced81da1c18b5b76690b6c3',
        'github_linux.py':'4848a2682c797b64568aa2e6038ace80f4f25aba'}
OLD = {'index.html':'028b37553bff2572ca881a70a34093afac1b94db',
       'server.py':'45b1a6943f6079d33142636f48c3ebddda89c3ff'}
LIMIT = 262144
CACHE = 'overview-cache.json'
START = time.monotonic()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def blob(b):
    return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()


def owned(p, limit=LIMIT):
    st = p.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_size<=limit,'unsafe file')
    return p.read_bytes()


def atomic(p,b):
    fd,n=tempfile.mkstemp(dir=str(p.parent))
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(n,p)
    finally:
        if os.path.exists(n):os.unlink(n)


def health_gate(status, now):
    need(status.get('status')=='READY','bridge unknown')
    stamp=dt.datetime.fromisoformat(status.get('time','').replace('Z','+00:00'))
    need(stamp.tzinfo is not None and 0<=(now-stamp).total_seconds()<=960,'bridge stale')


def cpu_reserve():
    # Keep one logical CPU equivalent available; bounded measurement, no compute lock.
    def counters():
        with open('/proc/stat') as f:raw=f.readline().split()
        need(raw[0]=='cpu' and len(raw)>=9,'cpu observation')
        a=[int(x) for x in raw[1:9]]
        return sum(a),a[3]+a[4]
    a=counters();time.sleep(.4);b=counters()
    delta=b[0]-a[0];idle=b[1]-a[1]
    cores=os.cpu_count()
    need(cores is not None and delta>0 and 0<=idle<=delta,'cpu observation')
    return idle*cores/delta


def runner_gate(listener, worker, lock):
    need(listener==1 and worker in (0,1) and worker is not None,'runner state')
    need(lock in ('held','not_observed'),'compute lock observation')


def gate(t, op=None):
    now=dt.datetime.now(UTC)
    need(now+dt.timedelta(seconds=180)<min(DEADLINE,t.DEADLINE),'deadline')
    need(time.monotonic()-START<95,'insufficient rollback time')
    need(not any(os.path.lexists(R/n) for n in ('a136.stop','a138.stop','a138-v36.stop','a138-v37.stop','a138-v38.stop')),'stop')
    health_gate(t.read_status(),now)
    mem=next((int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith('MemAvailable:')),0)
    need(mem>=8*1024**2 and shutil.disk_usage(D).free>=15*1024**3,'reserve')
    need(cpu_reserve()>=1.0,'cpu reserve')
    if op:
        runner_gate(op.process_count(R,'Runner.Listener'),op.process_count(R,'Runner.Worker'),op.lock_observation(R))


def read_old(d):
    old={n:owned(d/n) for n in OLD}
    need(all(blob(old[n])==v for n,v in OLD.items()),'installed pin mismatch')
    need(not any(os.path.lexists(d/n) for n in ('oracle_pipeline.py','github_linux.py')),'unexpected installed module')
    old[CACHE]=owned(d/CACHE,5*1024**2) if os.path.lexists(d/CACHE) else None
    return old


def replace_set(d, values):
    for name,b in values.items():
        if b is None:
            p=d/name
            if p.exists():p.unlink()
        else:atomic(d/name,b)


def ensure_web(new, stop, start, check):
    # The existing watchdog might already have started the fully prepared version.
    try:
        check(new)
        return
    except Exception:
        pass
    stop();start();check(new)


def transaction(d, old, new, stop, start, check, before, after):
    """Install dependencies first; publish executable last. Watchdog never sees a partial dependency set."""
    changed=False
    try:
        before()
        changed=True
        for name in ('oracle_pipeline.py','github_linux.py','index.html',CACHE,'server.py'):
            atomic(d/name,new[name])
        ensure_web(True,stop,start,check);after()
    except BaseException:
        if changed:
            # Restore the old executable first; both HTMLs and the cache are backward-compatible.
            for name in ('server.py','index.html',CACHE):
                if old[name] is None:
                    if (d/name).exists():(d/name).unlink()
                else:atomic(d/name,old[name])
            ensure_web(False,stop,start,check)
            for name in ('oracle_pipeline.py','github_linux.py'):
                if (d/name).exists():(d/name).unlink()
        raise


def request(port,path,code=200,headers=None,method='GET'):
    h={'Host':'localhost'};h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}'+path,headers=h,method=method),timeout=4) as f:
            need(f.status==code,'HTTP status');return f.read(6*1024**2)
    except urllib.error.HTTPError as e:
        need(e.code==code,'HTTP rejection');return b''


def check_http(port,new):
    expected=PINS['index.html'] if new else OLD['index.html']
    need(blob(request(port,'/'))==expected,'html readback')
    need(blob(request(port,'/?view=oracle',headers={'Sec-Fetch-Site':'cross-site','Sec-Fetch-Mode':'navigate','Sec-Fetch-Dest':'document'}))==expected,'query navigation')
    need(json.loads(request(port,'/health'))['service']=='albumist-mission-control-v2','health')
    x=json.loads(request(port,'/api/overview'))
    need(x['schema']=='albumist-mission-control-v2' and x['master']['logical_cpus']>0 and x['master']['memory_total_gib']>0,'host overview')
    need(all(k in x for k in ('corpus','test_track','test_evidence','queue','receipts','providers','cache_utc')),'existing overview')
    if new:
        p=x['oracle_pipeline'];need(p['schema']=='albumist-oracle-dashboard-pipeline-v1' and p['git'] is not None and p['local'] is not None,'pipeline data')
        need(p['git']['active_known'],'active claim observation')
        need('github_linux' in x,'public Linux API field')
        sh=x.get('source_health',{});need(sh.get('queue')=='ok' and sh.get('oracle_pipeline')=='ok','new independent sources')
    else:need('oracle_pipeline' not in x and 'github_linux' not in x,'old backend not loaded')
    # A stale V3.3 Git cache is the defect under repair, not a precondition for repair.
    for path in ('/api/master','/api/archive'):request(port,path)
    if new:
        for path in ('/api/queue','/api/receipts'):request(port,path)
    request(port,'/',403,{'Host':'example.invalid'});request(port,'/api/overview',403,{'Sec-Fetch-Site':'cross-site'})
    request(port,'/api/overview',405,method='POST');request(port,'/api/no-such',404)


def main():
    need(os.getuid()!=0 and D.is_dir() and not D.is_symlink() and D.stat().st_uid==os.getuid(),'scope')
    sys.path.insert(0,str(R))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    gate(t);os.umask(0o077)
    old=read_old(D);check_http(8765,False)
    cron=subprocess.check_output(['crontab','-l'],text=True,timeout=5)
    need('# albumist-mission-control-v1' in cron and str(D/'server.py') in cron,'watchdog')
    with tempfile.TemporaryDirectory(prefix='v38-stage-',dir=str(D)) as tmp:
        stage=Path(tmp)/'stage';stage.mkdir(mode=0o700)
        source=Path(tmp)/'release';r=porcelain.clone(t.REMOTE,str(source),branch=BRANCH,ssh_command=t.SSH)
        try:need(r.head()==COMMIT.encode('ascii'),'release ref')
        finally:r.close()
        paths={'index.html':'mission-control/index-v32.html','server.py':'mission-control/v35/server.py','oracle_pipeline.py':'mission-control/v35/oracle_pipeline.py','github_linux.py':'mission-control/v35/github_linux.py'}
        new={n:owned(source/paths[n]) for n in PINS}
        need(all(blob(new[n])==v for n,v in PINS.items()),'release blob')
        for n,b in new.items():
            if n.endswith('.py'):compile(b,n,'exec')
            atomic(stage/n,b)
        sys.path.insert(0,str(stage))
        spec=importlib.util.spec_from_file_location('mc_v38_stage',stage/'server.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        op=sys.modules['oracle_pipeline'];need(Path(op.__file__).resolve()==stage/'oracle_pipeline.py' and Path(sys.modules['github_linux'].__file__).resolve()==stage/'github_linux.py','module pin')
        gate(t,op)
        repo=Path(tmp)/'main';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        g=op.git_snapshot(repo);need(g and g['active_known'] and not g['git_stop'],'Git claim/stop')
        q,rec=m.get_queue(repo)
        pending=[j['id'] for j in q['tasks'] if rec['tasks'].get(j['id'],{}).get('status') not in ('SUCCEEDED','FAILED','TIMED_OUT')]
        need(pending==['mission-control-v38-control'],'queue not exclusive')
        # The existing private queue must already hold this exact task, never self-enqueue.
        cache=m.build_cache(repo)
        need(cache["source_health"]["queue"]=="ok" and cache["source_health"]["oracle_pipeline"]=="ok","staged source health")
        new[CACHE]=(json.dumps(cache,sort_keys=True,allow_nan=False)+'\n').encode()
        need(len(new[CACHE])<=5*1024**2,'cache bound');atomic(stage/CACHE,new[CACHE])
        m.D=stage;m.HTML_PATH=stage/'index.html';srv=m.HTTP(('127.0.0.1',0),m.Handler)
        thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
        try:check_http(srv.server_port,True)
        finally:srv.shutdown();srv.server_close();thread.join(timeout=3)
        m.D=D;m.HTML_PATH=D/'index.html'
        gate(t,op);need(len(m.service_pids())==1,'old web process')
        # Avoid an already-running old pull; a later race is detected by HTTP and rolled back.
        def no_pull():
            for p in Path('/proc').iterdir():
                if not p.name.isdigit():continue
                try:
                    if p.stat().st_uid==os.getuid():
                        cmd=(p/'cmdline').read_bytes().split(b'\0')
                        need(not (os.fsencode(str(D/'server.py')) in cmd and b'--pull' in cmd),'old pull in progress')
                except FileNotFoundError:continue
        def before():gate(t,op);no_pull()
        before();old=read_old(D)
        backup=D/'visual-v38-control-backup';backup.mkdir(mode=0o700)
        for n,b in old.items():
            if b is None:atomic(backup/(n+'.absent'),b'absent\n')
            else:atomic(backup/n,b);need(owned(backup/n,5*1024**2)==b,'backup readback')
        def after():
            gate(t,op)
            need(all(blob(owned(D/n))==v for n,v in PINS.items()),'installed pin readback')
        def interrupted(*_):raise InterruptedError('interrupted')
        prior=signal.signal(signal.SIGTERM,interrupted)
        try:transaction(D,old,new,m.stop_web,m.start_web,lambda v:check_http(8765,v),before,after)
        finally:signal.signal(signal.SIGTERM,prior)
        # Separate terminal evidence; failed publication means UNKNOWN, never auto-retry.
        dest=repo/'oracle-mission-control-v38-control.json';need(not dest.is_symlink(),'receipt path')
        dest.write_text(json.dumps(dict(schema='albumist-mission-control-v38-control',status='V38_CONTROL_HTTP_VERIFIED',utc=dt.datetime.now(UTC).isoformat(),candidate=COMMIT,blobs=PINS,read_only=True,backup=True,web_service_restarted=True,server_restarted=False),sort_keys=True)+'\n')
        porcelain.add(str(repo),paths=[str(dest)]);ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Mission Control V3.8 terminal',author=ident,committer=ident)
        ref=b'refs/heads/oracle-mission-control-v38-control';porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH);need(client.get_refs(path).get(ref)==commit,'terminal readback')
    print('MISSION_CONTROL_V38_CONTROL_HTTP_VERIFIED')


if __name__=='__main__':main()
