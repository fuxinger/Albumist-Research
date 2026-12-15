#!/usr/bin/env python3
"""A136 stage A: prepare verified ARM64 runner, not register or start it."""
import base64
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

ID = 'a136-prepare-runner-v1'
VERSION = '2.338.2'
SHA = '670adb2f268fe21dcbb58b3db0e0aa9d5b3bddfe2c651481336e561ff86de945'
URL = 'https://github.com/actions/runner/releases/download/v2.338.2/actions-runner-linux-arm64-2.338.2.tar.gz'
DEADLINE = dt.datetime(2027, 1, 6, 22, 59, tzinfo=dt.timezone.utc)
GIB = 1024**3


def need(ok, code):
    if not ok:
        raise ValueError(code)


def root():
    r = Path(pwd.getpwuid(os.getuid()).pw_dir)/'.albumist-oci'
    need(os.getuid() != 0 and r.is_dir() and r.resolve() == r and r.stat().st_uid == os.getuid(), 'ROOT_SCOPE')
    return r


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else hash_stream(f)


def hash_stream(f):
    h = hashlib.sha256()
    for block in iter(lambda: f.read(1024*1024), b''):
        h.update(block)
    return h.hexdigest()


def extract(path, dest, expected=SHA):
    need(digest(path) == expected, 'ARCHIVE_HASH')
    dest.mkdir(mode=0o700)
    total = 0
    with tarfile.open(path, 'r:gz') as t:
        for i, member in enumerate(t):
            total += member.size
            need(i < 100000 and total <= 2*GIB, 'ARCHIVE_BOUND')
            t.extract(member, dest, filter='data')
    need(all((dest/p).is_file() and not (dest/p).is_symlink() for p in ('config.sh','run.sh','bin/Runner.Listener','bin/Runner.Worker')), 'PACKAGE_LAYOUT')


def atomic(path, value):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.a136-')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(value, f, sort_keys=True, allow_nan=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


LAST = {}


def command(args, cwd, seconds, env):
    LAST.clear(); LAST['args'] = [Path(str(x)).name if i == 0 else str(x) for i, x in enumerate(args[:2])]
    p = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds, check=False)
    LAST['returncode'] = p.returncode
    LAST['tail'] = p.stdout.decode('utf-8', 'replace').splitlines()[-20:]
    return p


def icu_present(env):
    """config.sh bricht ohne libicu im ld-Cache ab; --version läuft auch ohne. Darum hier messen, nicht raten."""
    tool = next((x for x in ('/sbin/ldconfig', '/usr/sbin/ldconfig') if os.path.exists(x)), None)
    if not tool:
        return None
    p = subprocess.run([tool, '-p'], env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=False)
    return p.returncode == 0 and b'libicuuc.so' in p.stdout


def make_key(job, env):
    key = job/'registration-key.pem'
    need(not key.exists() and not key.is_symlink(), 'KEY_EXISTS')
    p = command(['/usr/bin/openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:3072','-out',str(key)], job, 30, env)
    need(p.returncode == 0 and key.is_file() and not key.is_symlink() and key.stat().st_mode & 0o077 == 0, 'KEYGEN')
    p = command(['/usr/bin/openssl','pkey','-in',str(key),'-pubout','-outform','DER'], job, 10, env)
    need(p.returncode == 0 and 300 < len(p.stdout) < 1024, 'PUBKEY')
    return base64.b64encode(p.stdout).decode('ascii')


def publish(r, report):
    sys.path.insert(0,str(r)); import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    need(t.REMOTE == 'ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git', 'REMOTE_SCOPE')
    ref = ('refs/heads/oracle-'+ID+'-terminal').encode()
    with (r/'telemetry.lock').open('a') as lock:
        until = time.monotonic()+60
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB); break
            except BlockingIOError:
                need(time.monotonic() < until, 'PUBLISH_LOCK'); time.sleep(.25)
        client, path = get_transport_and_path(t.REMOTE, ssh_command=t.SSH)
        need(ref not in client.get_refs(path), 'REPORT_EXISTS')
        with tempfile.TemporaryDirectory(prefix='a136-report-',dir=r) as tmp:
            repo=Path(tmp)/'repo'; x=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH); x.close()
            dest=repo/('oracle-'+ID+'.json')
            atomic(dest,report)
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'A136 runner preparation terminal',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def gate(r):
    need(os.uname().machine == 'aarch64' and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=720)<DEADLINE,'HOST_SCOPE')
    need(not (r/'a136.stop').exists() and shutil.disk_usage(r).free >= 18*GIB,'RESERVE_OR_STOP')
    p=r/'a133-lean-install-v2'/'terminal.json'
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=65536,'K0_TERMINAL')
    x=json.loads(p.read_text())
    need(x.get('status')=='K0_PASSED' and x.get('group_empty') is True and x.get('source_blob')=='a0691bceaaa7b67c32daede9cac556c0aa78f54e','K0_GATE')


def work(r, job):
    report={'schema':'albumist-a136-prepare-v1','version':VERSION,'archive_sha256':SHA,'source_sha256':digest(Path(__file__)),'status':'BLOCKED','registered':False,'listener_started':False,'watcher_started':False}
    phase='GATE'
    try:
        gate(r); os.umask(0o077)
        home=job/'home'; home.mkdir(mode=0o700)
        env={'HOME':str(home),'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'}
        phase='DOWNLOAD'; archive=job/'runner.tar.gz'
        p=command(['/usr/bin/curl','--proto','=https','--proto-redir','=https','--tlsv1.2','--fail','--silent','--show-error','--location','--max-redirs','4','--max-time','240','--max-filesize',str(512*1024**2),'--output',str(archive),URL],job,250,env)
        need(p.returncode==0 and 0<archive.stat().st_size<=512*1024**2,'DOWNLOAD')
        phase='EXTRACT'; dest=job/'runner'; extract(archive,dest); archive.unlink()
        phase='DEPENDENCIES'
        for name in ('bin/Runner.Listener','bin/Runner.Worker','externals/node24/bin/node'):
            path=dest/name
            need(path.is_file(),'BINARY_MISSING')
            p=command(['/usr/bin/ldd',str(path)],dest,10,env)
            need(p.returncode==0 and b'not found' not in p.stdout,'DEPENDENCIES')
        report['icu_present']=icu_present(env)
        phase='VERSION'; p=command([str(dest/'bin/Runner.Listener'),'--version'],dest,20,env)
        need(p.returncode==0 and VERSION.encode() in p.stdout.splitlines(),'VERSION')
        phase='KEY'; pub=make_key(job,env)
        report.update(status='PREPARED',public_key_spki_b64=pub,dependencies_ok=True)
    except Exception as e:
        report.update(reason=phase, code=str(e)[:80] if isinstance(e, ValueError) else type(e).__name__, last_command=dict(LAST))
    report['utc']=dt.datetime.now(dt.timezone.utc).isoformat()
    atomic(job/'terminal.json',report)
    publish(r,report)
    return 0 if report['status']=='PREPARED' else 75


def launch(r):
    gate(r); os.umask(0o077)
    job=r/ID; job.mkdir(mode=0o700)
    script=job/'prepare.py'; shutil.copyfile(__file__,script); script.chmod(0o600)
    need(digest(script)==digest(Path(__file__)),'SOURCE_PIN')
    with (job/'worker.log').open('xb') as log:
        p=subprocess.Popen(['/usr/bin/timeout','--kill-after=10','600',sys.executable,str(script),'--prepare'],cwd=job,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    atomic(job/'launch.json',{'pid':p.pid,'source_sha256':digest(script),'utc':dt.datetime.now(dt.timezone.utc).isoformat()})
    print('A136_PREPARATION_LAUNCHED_NOT_COMPLETED',flush=True)
    return 0


if __name__=='__main__':
    try:
        r=root()
        if sys.argv[1:]==['--prepare']:
            job=r/ID; need(Path(__file__).resolve()==job/'prepare.py','SOURCE_SCOPE'); sys.exit(work(r,job))
        need(len(sys.argv)==1,'ARGS'); sys.exit(launch(r))
    except Exception as e:
        print('A136_PREPARE_BLOCKED',type(e).__name__,file=sys.stderr); sys.exit(75)
