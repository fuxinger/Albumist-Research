"""Read-only control-lane diagnostic V2: return explicit failed gates. No daemon, runner, cron or compute writes."""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

UTC=dt.timezone.utc
R=Path.home()/'.albumist-oci'
D=R/'mission-control-v1'
DEADLINE=dt.datetime(2026,12,21,15,23,tzinfo=UTC)
OLD_HTML='028b37553bff2572ca881a70a34093afac1b94db'
OLD_SERVER='45b1a6943f6079d33142636f48c3ebddda89c3ff'


def need(ok,msg):
    if not ok:raise ValueError(msg)


def age(value,now):
    try:
        t=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
        n=(now-t).total_seconds()
        return round(n) if 0<=n<=86400 else None
    except (AttributeError,TypeError,ValueError):return None


def blob(p):
    try:
        s=p.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_size>262144:return None
        b=p.read_bytes();return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
    except OSError:return None


def log_class(p):
    try:
        s=p.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid():return None
        with p.open('rb') as f:
            f.seek(max(0,s.st_size-16384));b=f.read(16384).lower()
        if not b:kind='empty'
        elif any(x in b for x in (b'non-fast-forward',b'non fast forward',b'push rejected',b'push failed',b'ref update rejected')):kind='git_push_conflict_or_failure'
        elif any(x in b for x in (b'could not resolve',b'connection timed out',b'connection refused',b'network is unreachable')):kind='network_failure'
        elif b'blockingioerror' in b or b'resource temporarily unavailable' in b:kind='lock_contention_possible'
        elif b'traceback (most recent call last)' in b:kind='other_exception'
        else:kind='other_output'
        return dict(mtime_utc=dt.datetime.fromtimestamp(s.st_mtime,UTC).isoformat(),kind=kind)
    except (OSError,ValueError,OverflowError):return None


def process_count(name):
    try:expected=(R/'a136-runner/bin'/name).resolve(strict=True);ps=list(Path('/proc').iterdir())
    except (OSError,RuntimeError):return None
    n=0
    for p in ps:
        if not p.name.isdigit():continue
        try:
            if p.stat().st_uid==os.getuid() and (p/'exe').resolve(strict=True)==expected:n+=1
        except PermissionError:return None
        except (OSError,RuntimeError):pass
    return n


def http(path):
    url='http://127.0.0.1:8765'+path
    with urllib.request.urlopen(urllib.request.Request(url,headers={'Host':'localhost'}),timeout=4) as f:
        need(f.geturl()==url and f.status==200,'loopback response');b=f.read(6*1024**2+1)
    need(len(b)<=6*1024**2,'response limit');return json.loads(b)


def probe(t):
    now=dt.datetime.now(UTC)
    result=dict(schema='albumist-mc-read-probe-v2',utc=now.isoformat(),gates={})
    gates=result['gates']
    gates['deadline']=now+dt.timedelta(seconds=180)<min(DEADLINE,t.DEADLINE)
    gates['stop_clear']=not any(os.path.lexists(R/n) for n in ('a136.stop','a138.stop','a138-v36.stop','a138-v37.stop'))
    if not gates['deadline'] or not gates['stop_clear']:
        return result
    try:
        status=t.read_status();a=age(status.get('time'),now)
        result['local_bridge_age_s']=a
        result['local_bridge_status']=status.get('status') if status.get('status') in ('READY','BLOCKED','EXPIRED') else None
        gates['local_bridge_fresh']=status.get('status')=='READY' and a is not None and a<=180
    except (OSError,ValueError,TypeError,AttributeError):gates['local_bridge_fresh']=None
    try:
        free=shutil.disk_usage(D).free
        mem=next((int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith('MemAvailable:')),0)
        result.update(ram_available_gib=round(mem/1024**2,2),root_free_gib=round(free/1024**3,2))
        gates['disk_reserve']=free>=15*1024**3;gates['ram_reserve']=mem>=8*1024**2
    except (OSError,ValueError,IndexError):gates.update(disk_reserve=None,ram_reserve=None)
    try:
        cron=subprocess.check_output(['crontab','-l'],text=True,timeout=4).splitlines()
        result['telemetry_cron_count']=sum(l.endswith('# albumist-oci-telemetry-v1') for l in cron)
        result['dashboard_cron_count']=sum(l.endswith('# albumist-mission-control-v1') for l in cron)
    except (OSError,subprocess.SubprocessError):result.update(telemetry_cron_count=None,dashboard_cron_count=None)
    result.update(listener_count=process_count('Runner.Listener'),worker_count=process_count('Runner.Worker'),
                  telemetry_log=log_class(R/'telemetry-last.log'),
                  v33_html_match=blob(D/'index.html')==OLD_HTML,v32_server_match=blob(D/'server.py')==OLD_SERVER,
                  web_http=None,cache_age_s=None)
    try:
        health=http('/health');x=http('/api/overview');m=x['master']
        result['web_http']=health.get('service')=='albumist-mission-control-v2' and x.get('schema')=='albumist-mission-control-v2' and m.get('logical_cpus',0)>0
        result['cache_age_s']=age(x.get('cache_utc'),now)
    except (OSError,ValueError,TypeError,KeyError):result['web_http']=False
    gates['idle_runner']=result['listener_count']==1 and result['worker_count']==0 if None not in (result['listener_count'],result['worker_count']) else None
    gates['installed_pins']=result['v33_html_match'] and result['v32_server_match']
    gates['web_http']=result['web_http']
    return result


def main():
    need(os.getuid()!=0 and D.is_dir() and not D.is_symlink(),'scope')
    sys.path.insert(0,str(R))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    result=probe(t)
    need(result['gates']['deadline'] and result['gates']['stop_clear'],'stop or deadline')
    with tempfile.TemporaryDirectory(prefix='mc-read-probe-',dir=str(R)) as tmp:
        repo=Path(tmp)/'repo';r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        need(not (repo/'ausloeser/STOPP').exists(),'Git stop')
        dest=repo/'oracle-mission-control-read-probe-v2.json';need(not dest.is_symlink(),'receipt path')
        dest.write_text(json.dumps(result,sort_keys=True,allow_nan=False)+'\n')
        porcelain.add(str(repo),paths=[str(dest)]);ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Mission Control read-only probe',author=ident,committer=ident)
        ref=b'refs/heads/oracle-mission-control-read-probe-v2';porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH);need(client.get_refs(path).get(ref)==commit,'receipt readback')
    print('MISSION_CONTROL_READ_PROBE_V2_REPORTED')

if __name__=='__main__':main()
