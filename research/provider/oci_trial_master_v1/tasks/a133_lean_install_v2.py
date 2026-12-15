"""One trusted, owner-approved Swift/K0 job; no root, no sandbox claim, no cloud changes.
Import is inert; tests use synthetic fixtures. Queue invocation is fixed and one-shot.
"""
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import resource
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import urllib.parse

ID = 'a133-lean-install-v2'
APP = '98e4a1d746bef8b2b8e71fe4a56e12f55cfda111'
SWIFT = '6.4.3'
URL = 'https://download.swift.org/swift-6.4.3-release/ubi9-aarch64/swift-6.4.3-RELEASE/swift-6.4.3-RELEASE-ubi9-aarch64.tar.gz'
KEY_URL = 'https://swift.org/keys/release-key-swift-6.x.asc'
KEY = '52BB7E3DE28A71BE22EC05FFEF80A866B47A981F'
GIB = 1024**3
HARD = 2700  # one bounded 45-minute qualification/build/K0, not a campaign loop
DISK = 15*GIB
RAM = 8*GIB
PATH = '/usr/bin:/bin:/usr/sbin:/sbin'
BRAKES = ('timeout','chrt','prlimit','setsid')
PACKAGES = 'git gcc-c++ libcurl-devel libedit-devel libuuid-devel libxml2-devel ncurses-devel python3-devel rsync sqlite-devel unzip zip glibc-devel'.split()
GEN = ('Tests/AlbumistEngineTests/RandomLibraryTests.swift','Tests/AlbumistEngineTests/LoadTests.swift','Sources/AlbumistTestSupport/Fixtures.swift')
SEEDS = 304  # 1..300 plus 582, 967, 1667, 1830; seed 230 already included

class Blocked(Exception):
    pass

def need(ok, code):
    if not ok:
        raise Blocked(code)

def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def blob(path):
    b = path.read_bytes()
    return hashlib.sha1(('blob %d' % len(b)).encode()+b'\0'+b).hexdigest()

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024**2), b''):
            h.update(b)
    return h.hexdigest()

def memavailable():
    m = re.search(r'^MemAvailable:\s+(\d+) kB$', Path('/proc/meminfo').read_text(), re.M)
    need(m is not None, 'MEMORY_UNKNOWN')
    return int(m[1])*1024

def gate(uid, arch, tools, ram, free):
    # C1-C3: no systemd, linger, cgroup, PSI, swap, or RPM-package gate.
    need(uid != 0 and arch == 'aarch64', 'HOST_IDENTITY')
    need(all(tools.get(t) for t in BRAKES), 'BRAKE_TOOL_MISSING')
    need(ram >= RAM, 'RAM_RESERVE')
    need(free >= DISK+8*GIB, 'DISK_RESERVE')

def root():
    home = Path(pwd.getpwuid(os.getuid()).pw_dir)
    p = home/'.albumist-oci'
    need(p.is_dir() and p.resolve()==p and p.stat().st_uid==os.getuid(), 'ROOT_SCOPE')
    return p

def headroom(p):
    need(memavailable() >= RAM, 'RAM_RESERVE')
    need(min(shutil.disk_usage(p).free,shutil.disk_usage('/').free) >= DISK, 'DISK_RESERVE')

def own_threads_and_workers():
    count=0
    for p in Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            if p.stat().st_uid != os.getuid(): continue
            s=(p/'status').read_text(); m=re.search(r'^Threads:\s+(\d+)$',s,re.M)
            need(m is not None,'THREAD_INVENTORY')
            count+=int(m[1])
            a=(p/'cmdline').read_bytes().split(b'\0')
            # Older detached worker or Swift process must not overlap. No args published.
            if p.name != str(os.getpid()):
                need(not any(x == b'--worker' or x == b'--supervise' or x == b'--work' for x in a), 'OTHER_WORKER')
                need(not any(Path(os.fsdecode(x)).name in ('swift','swiftc','swift-frontend','swift-test') for x in a[:1] if x), 'OTHER_SWIFT')
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError:
            raise Blocked('THREAD_INVENTORY')
    return count

def nproc_limit(current, soft, hard):
    # RLIMIT_NPROC is per real UID, not per job. Cap total UID threads; keep 256
    # below a finite original host limit for the unchanged control channel.
    finite=[x for x in (soft,hard) if x != resource.RLIM_INFINITY]
    result=min([current+256]+[x-256 for x in finite])
    need(result >= current+64, 'THREAD_RESERVE')
    return result

def atomic(path, value):
    fd, tmp=tempfile.mkstemp(dir=path.parent, prefix='.state-')
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(value,f,sort_keys=True,allow_nan=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        fd=os.open(path.parent,os.O_DIRECTORY)
        try: os.fsync(fd)
        finally: os.close(fd)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def process(pid):
    try:
        s=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
        return {'pid':pid,'pgrp':int(s[2]),'session':int(s[3]),'start':int(s[19])}
    except (OSError,ValueError,IndexError): return None

def zombie(pid):
    try: return Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[0]=='Z'
    except (OSError,IndexError): return False

def group_members(group):
    # Zombies (state Z) are dead and only wait for their reaper; they do not count (R3).
    out=[]
    for p in Path('/proc').iterdir():
        if p.name.isdigit():
            x=process(int(p.name))
            if x and x['pgrp']==group and x['session']==group and not zombie(x['pid']): out.append(x)
    return out

def get(url,path,limit,check):
    h=hashlib.sha256(); n=0
    with urllib.request.urlopen(url,timeout=20) as r,path.open('xb') as f:
        final=r.geturl()
        need(final==url or (url==KEY_URL and final=='https://www.swift.org/keys/release-key-swift-6.x.asc'), 'DOWNLOAD_REDIRECT')
        length=r.headers.get('Content-Length')
        need(length is None or 0<int(length)<=limit, 'DOWNLOAD_SIZE')
        while True:
            b=r.read(1024**2)
            if not b: break
            n+=len(b); need(n<=limit,'DOWNLOAD_SIZE'); check(); f.write(b); h.update(b)
    need(n>0 and (length is None or n==int(length)), 'DOWNLOAD_INCOMPLETE')
    return h.hexdigest()

def archive_ok(tar, dest, check):
    # Signed Swift archive: permit safe internal links, never special files or
    # paths outside the one archive root. Python >=3.12 data filter required.
    need(hasattr(tarfile,'data_filter'),'TAR_FILTER_MISSING')
    total=0; members=0; tops=set()
    for m in tar:
        members+=1; total+=m.size
        need(members<=150000 and total<=6*GIB, 'ARCHIVE_BOUND')
        need(not m.name.startswith('/') and '..' not in Path(m.name).parts and bool(Path(m.name).parts), 'ARCHIVE_PATH')
        tops.add(Path(m.name).parts[0]); need(len(tops)==1,'ARCHIVE_ROOT')
        need(m.isfile() or m.isdir() or m.issym() or m.islnk(),'ARCHIVE_TYPE')
        try: tarfile.data_filter(m,str(dest))
        except (tarfile.TarError,OSError): raise Blocked('ARCHIVE_PATH')
        check()
    return next(iter(tops))

def verify_signature(status):
    # GnuPG VALIDSIG includes signing fingerprint and (for subkeys) primary fingerprint.
    lines=[x.split() for x in status.splitlines() if x.startswith('[GNUPG:] VALIDSIG ')]
    need(len(lines)==1 and (lines[0][2]==KEY or lines[0][-1]==KEY), 'SWIFT_SIGNATURE')
    need(not any(x in status for x in ('[GNUPG:] BADSIG','[GNUPG:] ERRSIG','[GNUPG:] REVKEYSIG','[GNUPG:] EXPKEYSIG')), 'SWIFT_SIGNATURE')

def swift_version(s):
    need(re.search(r'\bSwift version 6\.4\.3\b',s) and 'aarch64' in s,'SWIFT_VERSION')

def result_summary(log):
    # Exact expected seed set and successful Swift Testing summary; no raw output exported.
    text=log.read_text(errors='replace')
    started=set(int(x) for x in re.findall(r'(?m)^\s*◇ Test case passing .*?seed\s*→\s*(\d+)\b',text))
    expected=set(range(1,301))|{582,967,1667,1830}
    # Require both exact case starts and the successful aggregate case count.
    count_ok=bool(re.search(r'\b(?:with|of)\s+304\s+(?:arguments|cases|test cases)\b',text,re.I))
    summary=bool(re.search(r'Test run with [1-9]\d* tests? in [1-9]\d* suites? passed',text))
    return {'summary_passed':summary,'seed_count_proven':started==expected and count_ok,
            'expected_cases':SEEDS,'observed_case_starts':len(started),'failed_markers':text.count('✘')}


def error_tail(path):
    # Only public-source/package/build logs from this job, never host/telemetry logs.
    with path.open('rb') as f:
        f.seek(max(0,path.stat().st_size-16384))
        raw=f.read(16384)
    text='\n'.join(raw.decode('utf-8','replace').splitlines()[-40:])
    text=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',text)
    text=re.sub(r'(?i)(https?://)[^/\s@]+@',r'\1[redacted]@',text)
    text=re.sub(r'(?i)(authorization|password|token|secret|api[_-]?key)\s*[:=]\s*\S+',r'\1=[redacted]',text)
    text=re.sub(r'/home/[^/\s]+','/home/[user]',text)
    return text.encode('utf-8')[-4096:].decode('utf-8','ignore')

def rpm_url(text):
    urls=set(s.strip() for s in text.splitlines() if s.startswith('https://'))
    need(len(urls)==1,'RPM_LOCATION_AMBIGUOUS')
    url=next(iter(urls));u=urllib.parse.urlsplit(url)
    need(u.scheme=='https' and u.hostname=='yum.oracle.com' and u.port is None
         and u.username is None and u.password is None and not u.query and not u.fragment
         and u.path.startswith('/repo/OracleLinux/OL9/') and u.path.endswith('.aarch64.rpm'),
         'RPM_ORIGIN')
    return url

def package_paths(text):
    for line in text.splitlines():
        p=Path(line)
        need(p.is_absolute() and '..' not in p.parts and len(p.parts)>1
             and p.parts[1]=='usr','RPM_PATH')

def prepare_rpms(job,run,report,check):
    tools={x:shutil.which(x,path=PATH) for x in ('rpm','rpm2cpio','dnf','ld.gold','cpio')}
    report['rpm_tools']={k:bool(v) for k,v in tools.items()}
    need(all(tools[x] for x in ('rpm','rpm2cpio','dnf','cpio')),'RPM_TOOL_MISSING')
    rpm,dnf=tools['rpm'],tools['dnf']
    def installed_version(package):
        value=run(package+'_runtime',[rpm,'-q','--qf','%{VERSION}-%{RELEASE}.%{ARCH}\n',package],secs=15).read_text().strip()
        need(re.fullmatch(r'[A-Za-z0-9._+~-]+\.aarch64',value),'RPM_RUNTIME_VERSION')
        return value
    sqlite=installed_version('sqlite-libs');gcc=installed_version('libgcc')
    cpp=installed_version('libstdc++')
    need(gcc==cpp,'GCC_RUNTIME_VERSION_MISMATCH')
    specs=[('sqlite-devel',sqlite),('gcc',gcc),('libstdc++-devel',cpp)]
    prefix=job/'rpm-prefix';prefix.mkdir()
    packages=job/'rpms';packages.mkdir()
    cfg=job/'dnf.conf'
    cfg.write_text('[main]\ncachedir='+str(job/'dnf-cache')+'\npersistdir='+str(job/'dnf-state')+'\nlogdir='+str(job/'dnf-logs')+'\nplugins=0\nreposdir=/dev/null\ngpgcheck=1\nsslverify=1\n')
    repo='https://yum.oracle.com/repo/OracleLinux/OL9/'
    report['rpm_packages']=[]
    for i,(name,version) in enumerate(specs):
        tag='rpm'+str(i)
        query=[dnf,'-c',cfg,'-q','--repofrompath=base,'+repo+'baseos/latest/aarch64/',
               '--repofrompath=apps,'+repo+'appstream/aarch64/',
               'repoquery','--archlist=aarch64','--location',name+'-'+version]
        url=rpm_url(run(tag+'_location',query,secs=150).read_text())
        archive=packages/(tag+'.rpm')
        sha=get(url,archive,256*1024**2,check)
        signature=run(tag+'_signature',[rpm,'-Kv',archive],secs=30).read_text()
        need(re.search(r'(?im)^\s*.*Signature.*:\s*OK\s*
    os.umask(0o077)
    # Four brakes: the outer timeout, inherited OOM preference, idle scheduling,
    # and irreversible (for this process tree) NPROC soft+hard cap.
    Path('/proc/self/oom_score_adj').write_text('1000')
    os.sched_setscheduler(0,os.SCHED_IDLE,os.sched_param(0))
    resource.setrlimit(resource.RLIMIT_NPROC,(limit,limit))
    need(Path('/proc/self/oom_score_adj').read_text().strip()=='1000' and os.sched_getscheduler(0)==os.SCHED_IDLE and resource.getrlimit(resource.RLIMIT_NPROC)==(limit,limit),'BRAKE_READBACK')
    start=time.monotonic()
    def check():
        need(time.monotonic()-start<HARD-30,'TIME_LIMIT'); headroom(job)
    home=job/'home'; home.mkdir(mode=0o700)
    env={'HOME':str(home),'PATH':PATH,'LC_ALL':'C.UTF-8','TZ':'UTC','GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0','GIT_ASKPASS':'/bin/false'}
    report={'schema':'albumist-a133-lean-work-v1','app_commit':APP,'source_blob':blob(Path(__file__)),'scope':'trusted public pinned code, synthetic K0 only; no sandbox or hard group RAM limit','status':'BLOCKED','utc':stamp(),'brakes':{'oom_score_adj':1000,'scheduler':'SCHED_IDLE','nproc_uid_total':limit,'wall_seconds':HARD},'steps':{}}
    def run(name,args,cwd=job,secs=600,extra=None):
        check(); t=time.monotonic(); log=job/(name+'.log')
        with log.open('xb') as f:
            p=subprocess.Popen([str(x) for x in args],cwd=cwd,env={**env,**(extra or {})},stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,close_fds=True)
            try:
                while p.poll() is None:
                    if time.monotonic()-t>secs or log.stat().st_size>8*1024**2:
                        raise Blocked('STEP_LIMIT_'+name.upper())
                    check(); time.sleep(.5)
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=5)
                    except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
            report['steps'][name]={'exit':p.returncode,'seconds':round(time.monotonic()-t,3),'log_sha256':digest(log),'max_child_rss_kib_so_far':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
            if name=='k0': report['k0']=result_summary(log)
            if p.returncode!=0: report['error_log']={'step':name,'tail':error_tail(log)}
            need(p.returncode==0,'STEP_FAILED_'+name.upper())
        return log
    try:
        # Package availability is diagnostic only (C2); successful Swift smoke is decisive.
        rpm=shutil.which('rpm',path=PATH)
        if rpm:
            report['rpm_present']={}
            for x in PACKAGES:
                try:report['rpm_present'][x]=subprocess.run([rpm,'-q','--quiet',x],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=4).returncode==0
                except (OSError,subprocess.TimeoutExpired):report['rpm_present'][x]=None
        report['psi_present']=Path('/proc/pressure/memory').is_file()
        try:report['swap_active']=len(Path('/proc/swaps').read_text().splitlines())>1
        except OSError:report['swap_active']=None
        old=root()/'a133-lean-install-v1'
        tarpath=old/'swift.tar.gz'; sig=old/'swift.sig'; key=old/'swift.asc'
        need(all(p.is_file() and not p.is_symlink() and p.stat().st_uid==os.getuid() for p in (tarpath,sig,key)),'SWIFT_CACHE_MISSING')
        report['swift_archive_sha256']=digest(tarpath)
        # Reverify the cached archive with the original pinned release key below.
        gpg=shutil.which('gpg',path=PATH); need(gpg,'GPG_MISSING')
        ghome=job/'gnupg'; ghome.mkdir(mode=0o700)
        args=[gpg,'--no-options','--batch','--no-autostart','--homedir',str(ghome)]
        run('key_import',args+['--import',key],secs=30)
        keys=run('key_fingerprint',args+['--with-colons','--fingerprint','--list-keys'],secs=30).read_text()
        need(any(line.split(':')[9]==KEY for line in keys.splitlines() if line.startswith('fpr:') and len(line.split(':'))>9),'SWIFT_KEY_PIN')
        verify_signature(run('signature',args+['--status-fd','1','--verify',sig,tarpath],secs=180).read_text())
        report['swift_signature_verified']=True
        dest=job/'swift-staging'; dest.mkdir(mode=0o700)
        with tarfile.open(tarpath,'r:gz') as tar: top=archive_ok(tar,dest,check)
        with tarfile.open(tarpath,'r:gz') as tar:
            for m in tar: check(); tar.extract(m,dest,filter='data')
        installed=job/'swift'; (dest/top).rename(installed)
        swift=installed/'usr/bin/swift'; need(swift.is_file(),'SWIFT_MISSING')
        env['PATH']=str(swift.parent)+':'+PATH
        swift_version(run('version',[swift,'--version'],secs=30).read_text())
        flags=prepare_rpms(job,run,report,check)
        smoke=job/'smoke'; smoke.mkdir(); (smoke/'Tests'/'SmokeTests').mkdir(parents=True); (smoke/'Sources'/'CSQLite').mkdir(parents=True)
        (smoke/'Package.swift').write_text('// swift-tools-version: 6.0\nimport PackageDescription\nlet package = Package(name:"Smoke", targets:[.systemLibrary(name:"CSQLite"), .testTarget(name:"SmokeTests",dependencies:["CSQLite"])])\n')
        (smoke/'Sources'/'CSQLite'/'module.modulemap').write_text('module CSQLite [system] { header "shim.h" link "sqlite3" export * }\n')
        (smoke/'Sources'/'CSQLite'/'shim.h').write_text('#include <sqlite3.h>\n')
        (smoke/'Tests'/'SmokeTests'/'Smoke.swift').write_text('import Testing\nimport Foundation\nimport CSQLite\n@Test func smoke() { #expect(sqlite3_libversion_number() > 0); let t = TimeZone(identifier:"Europe/Berlin")!; #expect(t.secondsFromGMT(for:Date(timeIntervalSince1970:0)) == 3600) }\n')
        smoke_text=run('smoke',[swift,'test','--jobs','4',*flags],cwd=smoke,secs=240).read_text()
        need(re.search(r'Test run with 1 test .*passed',smoke_text) and '✘' not in smoke_text,'SMOKE_MARKER')
        report['swift_smoke_passed']=True
        git=shutil.which('git',path=PATH) or str(root()/'research-conda/bin/git')
        need(Path(git).is_file(),'GIT_MISSING')
        app=job/'app'; app.mkdir()
        run('git_init',[git,'init','--quiet'],cwd=app,secs=30)
        run('git_fetch',[git,'-c','core.hooksPath=/dev/null','fetch','--no-tags','--depth=1','https://github.com/fuxinger/albumist-ios.git',APP],cwd=app,secs=180)
        run('git_checkout',[git,'-c','core.hooksPath=/dev/null','checkout','--detach','FETCH_HEAD'],cwd=app,secs=90)
        need(run('git_pin',[git,'rev-parse','HEAD'],cwd=app,secs=15).read_text().strip()==APP,'APP_PIN')
        report['generator_blobs']={p:blob(app/p) for p in GEN}
        run('build',[swift,'build','--build-tests','--jobs','4',*flags],cwd=app,secs=1200)
        klog=run('k0',[swift,'test','--skip-build','--filter','RandomLibraryTests',*flags],cwd=app,secs=600,extra={'ALBUMIST_STRESS_SEEDS':'300','SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH':'4'})
        report['k0']=result_summary(klog)
        need(report['k0']['summary_passed'] and report['k0']['seed_count_proven'] and report['k0']['failed_markers']==0,'K0_EVIDENCE_INCOMPLETE')
        report['status']='K0_PASSED'
    except Blocked as e:
        report['reason']=str(e)
    except (OSError,ValueError,subprocess.SubprocessError,tarfile.TarError) as e:
        report['reason']='WORK_'+type(e).__name__.upper()
    if report['status']!='K0_PASSED' and 'error_log' not in report:
        logs=sorted((p for p in job.glob('*.log') if p.name not in ('supervisor.log','worker.log')),key=lambda p:p.stat().st_mtime_ns)
        if logs:
            last=logs[-1];report['error_log']={'step':last.stem,'tail':error_tail(last)}
    report['utc']=stamp()
    atomic(job/'work-result.json',report)
    return 0 if report['status']=='K0_PASSED' else 75


def publish(job,report,already_locked=False):
    r=root(); sys.path.insert(0,str(r)); import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    need(t.REMOTE=='ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git','REMOTE_SCOPE')
    ref=('refs/heads/oracle-'+ID+'-terminal').encode()
    with (r/'telemetry.lock').open('a') as lock:
        if not already_locked:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='a133-result-',dir=r) as tmp:
            repo=Path(tmp)/'repo'; x=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH); x.close()
            dest=repo/('oracle-'+ID+'.json')
            with dest.open('x') as out: json.dump(report,out,sort_keys=True,indent=2); out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'A133 lean Swift K0 terminal',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def supervise(job,limit):
    # GNU timeout is a separate session/group leader; all trusted work inherits it.
    # Control/telemetry retain normal scheduling and are outside this group.
    with (job/'worker.lock').open('x') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with (job/'worker.log').open('xb') as log:
            p=subprocess.Popen(['/usr/bin/timeout','--kill-after=10',str(HARD),sys.executable,str(job/'worker.py'),'--work',str(limit)],cwd=job,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
            identity=process(p.pid)
            need(identity is not None and identity['pgrp']==p.pid and identity['session']==p.pid,'GROUP_IDENTITY')
            atomic(job/'lease.json',{'group':identity,'source_blob':blob(job/'worker.py'),'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'utc':stamp()})
            stop=False; started=time.monotonic()
            while p.poll() is None:
                if (job/'stop.request').exists() or time.monotonic()-started>HARD+15 or memavailable()<RAM or shutil.disk_usage(job).free<DISK or os.fstat(log.fileno()).st_size>1024**2:
                    stop=True; os.killpg(p.pid,signal.SIGTERM)
                    try:p.wait(timeout=10)
                    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=5)
                    break
                time.sleep(1)
            empty=not group_members(p.pid)
            if not empty:
                live=process(p.pid)
                need(live is None or live==identity,'GROUP_IDENTITY_CHANGED')
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass  # group emptied in the meantime (R3)
                for _ in range(15):  # processes in disk I/O can take a moment after SIGKILL (R3)
                    time.sleep(1); empty=not group_members(p.pid)
                    if empty: break
            result=job/'work-result.json'
            report=json.loads(result.read_text()) if result.is_file() and result.stat().st_size<=65536 else {'status':'UNKNOWN','reason':'NO_WORK_TERMINAL','app_commit':APP,'source_blob':blob(job/'worker.py')}
            report.update(utc=stamp(),worker_exit=p.returncode,group_empty=empty,stopped=stop,full_isolation=False)
            if not empty or stop or p.returncode!=0:
                report['status']='STOPPED' if stop and empty else ('BLOCKED' if empty and report['status']=='BLOCKED' else 'UNKNOWN')
            atomic(job/'terminal.json',report)
    # Local terminal survives a Git failure; no restart. Reserved finish task may publish.
    try: publish(job,report)
    except Exception: return 75
    return 0 if report['status']=='K0_PASSED' else 75


def control(mode):
    job=root()/ID; lease=json.loads((job/'lease.json').read_text())
    need(lease['source_blob']==blob(job/'worker.py'),'WORKER_PIN')
    need(lease['boot_id']==Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'BOOT_CHANGED')
    if mode=='stop':
        need(not (job/'terminal.json').exists(),'ALREADY_TERMINAL')
        x=lease['group']; need(process(x['pid'])==x,'GROUP_IDENTITY_CHANGED')
        with (job/'stop.request').open('x') as out:out.write(stamp()+'\n')
        return 0  # request only, not terminal confirmation
    need(mode=='finish','ARGS')
    with (job/'worker.lock').open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        need(not group_members(lease['group']['pid']),'GROUP_NOT_EMPTY')
        report=json.loads((job/'terminal.json').read_text()); need(report['source_blob']==lease['source_blob'] and report['group_empty'] is True,'TERMINAL_PIN')
        publish(job,report,already_locked=True)
    return 0


def launch():
    os.umask(0o077); r=root(); job=r/ID
    gate(os.getuid(),os.uname().machine,{t:shutil.which(t,path=PATH) for t in BRAKES},memavailable(),min(shutil.disk_usage(r).free,shutil.disk_usage('/').free))
    # Existing owner approval expires before the server control-channel deadline.
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<dt.datetime(2026,12,21,15,23,tzinfo=dt.timezone.utc),'DEADLINE')
    count=own_threads_and_workers(); limit=nproc_limit(count,*resource.getrlimit(resource.RLIMIT_NPROC))
    job.mkdir(mode=0o700)  # exclusive, no retry or reuse
    shutil.copyfile(__file__,job/'worker.py'); (job/'worker.py').chmod(0o600)
    need(blob(job/'worker.py')==blob(Path(__file__)),'WORKER_PIN')
    with (job/'supervisor.log').open('xb') as out:
        p=subprocess.Popen(['/usr/bin/timeout','--kill-after=10',str(HARD+150),sys.executable,str(job/'worker.py'),'--supervise',str(limit)],cwd=job,stdin=subprocess.DEVNULL,stdout=out,stderr=out,start_new_session=True,close_fds=True)
    for _ in range(20):
        if (job/'lease.json').is_file(): break
        need(p.poll() is None,'LAUNCH_FAILED'); time.sleep(.25)
    need((job/'lease.json').is_file(),'LAUNCH_UNCONFIRMED')
    print('A133_LEAN_WORKER_LAUNCHED_NOT_COMPLETED',flush=True)
    return 0

if __name__=='__main__':
    try:
        if len(sys.argv)==3 and sys.argv[1] in ('--work','--supervise'):
            job=root()/ID
            need(Path(__file__).resolve()==job/'worker.py','WORKER_SCOPE')
            sys.exit((work if sys.argv[1]=='--work' else supervise)(job,int(sys.argv[2])))
        need(len(sys.argv)==1,'ARGS'); sys.exit(launch())
    except Blocked as e:
        print('A133_BLOCKED',str(e),file=sys.stderr); sys.exit(75)
,signature)
             and not re.search(r'(?i)NOKEY|NOT OK|BAD|NOTTRUSTED',signature),'RPM_SIGNATURE')
        identity=run(tag+'_identity',[rpm,'-qp','--qf','%{NAME} %{VERSION}-%{RELEASE}.%{ARCH}\n',archive],secs=20).read_text().strip()
        need(identity==name+' '+version,'RPM_IDENTITY')
        package_paths(run(tag+'_paths',[rpm,'-qpl',archive],secs=30).read_text())
        # RPMs are signed by a preinstalled trusted RPM key; no scripts are executed.
        # Extract separately using GNU cpio, refusing absolute paths and ownership changes.
        cpio=packages/(tag+'.cpio');err=packages/(tag+'_convert.log')
        with cpio.open('xb') as out,err.open('xb') as e:
            p=subprocess.Popen([tools['rpm2cpio'],str(archive)],cwd=job,stdin=subprocess.DEVNULL,stdout=out,stderr=e,close_fds=True)
            try:
                end=time.monotonic()+120
                while p.poll() is None:
                    need(time.monotonic()<end and cpio.stat().st_size<=2*GIB,'CPIO_BOUND');check();time.sleep(.25)
            finally:
                if p.poll() is None:p.kill();p.wait(timeout=5)
        if p.returncode!=0:report['error_log']={'step':tag+'_convert','tail':error_tail(err)}
        need(p.returncode==0 and 0<cpio.stat().st_size<=2*GIB,'RPM2CPIO')
        stage=packages/tag;stage.mkdir()
        run(tag+'_extract',[tools['cpio'],'-idm','--no-absolute-filenames','--no-preserve-owner','-F',cpio],cwd=stage,secs=120)
        cpio.unlink()
        need((stage/'usr').is_dir() and not (stage/'usr').is_symlink(),'RPM_USR')
        for path in stage.rglob('*'):
            mode=path.lstat().st_mode
            need(stat.S_ISREG(mode) or stat.S_ISDIR(mode) or stat.S_ISLNK(mode),'RPM_SPECIAL_FILE')
            need(not mode&0o6000,'RPM_SETID')
            if path.is_symlink():
                target=(path.parent/Path(os.readlink(path))).resolve()
                need(stage in target.parents or target==stage or
                     str(target).startswith(('/usr/lib64/','/lib64/','/usr/lib/')),'RPM_LINK_SCOPE')
        # Copy only compiler/include/library trees, never docs or executable scripts in share.
        # Never merge through a symlink already present in the destination.
        for path in sorted((stage/'usr').rglob('*'),key=lambda p:len(p.parts)):
            rel=path.relative_to(stage)
            if rel.parts[1] not in ('include','lib','lib64','bin','libexec'):continue
            dest=prefix/rel
            need(all(not a.is_symlink() for a in dest.parents if prefix==a or prefix in a.parents),'RPM_MERGE_PARENT')
            if path.is_symlink():
                need(not dest.exists() and not dest.is_symlink(),'RPM_MERGE_COLLISION')
                dest.parent.mkdir(parents=True,exist_ok=True);dest.symlink_to(os.readlink(path))
            elif path.is_dir():
                need(not dest.is_symlink(),'RPM_MERGE_PARENT');dest.mkdir(parents=True,exist_ok=True)
            else:
                need(not dest.exists() and not dest.is_symlink(),'RPM_MERGE_COLLISION')
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
        shutil.rmtree(stage)
        report['rpm_packages'].append({'name':name,'version':version,'sha256':sha,'signature_verified':True})
    need((prefix/'usr/include/sqlite3.h').is_file(),'SQLITE_HEADER_MISSING')
    candidates=list((prefix/'usr/lib/gcc').glob('aarch64*/*/crtbeginS.o'))+list((prefix/'usr/lib64/gcc').glob('aarch64*/*/crtbeginS.o'))
    need(len(candidates)==1,'GCC_CRT_MISSING')
    gccdir=candidates[0].parent
    for p in list((prefix/'usr/lib64').glob('*.so'))+list(gccdir.glob('*.so')):
        if p.is_symlink() and not p.exists():
            target=Path('/usr/lib64')/Path(os.readlink(p)).name
            if target.is_file():p.unlink();p.symlink_to(target)
    flags=['-Xcc','-I'+str(prefix/'usr/include'),'-Xlinker','-L'+str(prefix/'usr/lib64'),
           '-Xlinker','-L'+str(gccdir),'-Xswiftc','-use-ld=lld',
           '-Xswiftc','-Xclang-linker','-Xswiftc','--gcc-toolchain='+str(prefix/'usr')]
    report['rpm_prefix_ready']=True
    return flags

def work(job, limit):
    os.umask(0o077)
    # Four brakes: the outer timeout, inherited OOM preference, idle scheduling,
    # and irreversible (for this process tree) NPROC soft+hard cap.
    Path('/proc/self/oom_score_adj').write_text('1000')
    os.sched_setscheduler(0,os.SCHED_IDLE,os.sched_param(0))
    resource.setrlimit(resource.RLIMIT_NPROC,(limit,limit))
    need(Path('/proc/self/oom_score_adj').read_text().strip()=='1000' and os.sched_getscheduler(0)==os.SCHED_IDLE and resource.getrlimit(resource.RLIMIT_NPROC)==(limit,limit),'BRAKE_READBACK')
    start=time.monotonic()
    def check():
        need(time.monotonic()-start<HARD-30,'TIME_LIMIT'); headroom(job)
    home=job/'home'; home.mkdir(mode=0o700)
    env={'HOME':str(home),'PATH':PATH,'LC_ALL':'C.UTF-8','TZ':'UTC','GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0','GIT_ASKPASS':'/bin/false'}
    report={'schema':'albumist-a133-lean-work-v1','app_commit':APP,'source_blob':blob(Path(__file__)),'scope':'trusted public pinned code, synthetic K0 only; no sandbox or hard group RAM limit','status':'BLOCKED','utc':stamp(),'brakes':{'oom_score_adj':1000,'scheduler':'SCHED_IDLE','nproc_uid_total':limit,'wall_seconds':HARD},'steps':{}}
    def run(name,args,cwd=job,secs=600,extra=None):
        check(); t=time.monotonic(); log=job/(name+'.log')
        with log.open('xb') as f:
            p=subprocess.Popen([str(x) for x in args],cwd=cwd,env={**env,**(extra or {})},stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,close_fds=True)
            try:
                while p.poll() is None:
                    if time.monotonic()-t>secs or log.stat().st_size>8*1024**2:
                        raise Blocked('STEP_LIMIT_'+name.upper())
                    check(); time.sleep(.5)
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=5)
                    except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
            report['steps'][name]={'exit':p.returncode,'seconds':round(time.monotonic()-t,3),'log_sha256':digest(log),'max_child_rss_kib_so_far':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
            if name=='k0': report['k0']=result_summary(log)
            need(p.returncode==0,'STEP_FAILED_'+name.upper())
        return log
    try:
        # Package availability is diagnostic only (C2); successful Swift smoke is decisive.
        rpm=shutil.which('rpm',path=PATH)
        if rpm:
            report['rpm_present']={}
            for x in PACKAGES:
                try:report['rpm_present'][x]=subprocess.run([rpm,'-q','--quiet',x],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=4).returncode==0
                except (OSError,subprocess.TimeoutExpired):report['rpm_present'][x]=None
        report['psi_present']=Path('/proc/pressure/memory').is_file()
        try:report['swap_active']=len(Path('/proc/swaps').read_text().splitlines())>1
        except OSError:report['swap_active']=None
        tarpath=job/'swift.tar.gz'; sig=job/'swift.sig'; key=job/'swift.asc'
        report['swift_archive_sha256']=get(URL,tarpath,2*GIB,check)
        get(URL+'.sig',sig,65536,check); get(KEY_URL,key,1024*1024,check)
        gpg=shutil.which('gpg',path=PATH); need(gpg,'GPG_MISSING')
        ghome=job/'gnupg'; ghome.mkdir(mode=0o700)
        args=[gpg,'--no-options','--batch','--no-autostart','--homedir',str(ghome)]
        run('key_import',args+['--import',key],secs=30)
        keys=run('key_fingerprint',args+['--with-colons','--fingerprint','--list-keys'],secs=30).read_text()
        need(any(line.split(':')[9]==KEY for line in keys.splitlines() if line.startswith('fpr:') and len(line.split(':'))>9),'SWIFT_KEY_PIN')
        verify_signature(run('signature',args+['--status-fd','1','--verify',sig,tarpath],secs=180).read_text())
        report['swift_signature_verified']=True
        dest=job/'swift-staging'; dest.mkdir(mode=0o700)
        with tarfile.open(tarpath,'r:gz') as tar: top=archive_ok(tar,dest,check)
        with tarfile.open(tarpath,'r:gz') as tar:
            for m in tar: check(); tar.extract(m,dest,filter='data')
        installed=job/'swift'; (dest/top).rename(installed)
        swift=installed/'usr/bin/swift'; need(swift.is_file(),'SWIFT_MISSING')
        env['PATH']=str(swift.parent)+':'+PATH
        swift_version(run('version',[swift,'--version'],secs=30).read_text())
        smoke=job/'smoke'; smoke.mkdir(); (smoke/'Tests'/'SmokeTests').mkdir(parents=True); (smoke/'Sources'/'CSQLite').mkdir(parents=True)
        (smoke/'Package.swift').write_text('// swift-tools-version: 6.0\nimport PackageDescription\nlet package = Package(name:"Smoke", targets:[.systemLibrary(name:"CSQLite"), .testTarget(name:"SmokeTests",dependencies:["CSQLite"])])\n')
        (smoke/'Sources'/'CSQLite'/'module.modulemap').write_text('module CSQLite [system] { header "shim.h" link "sqlite3" export * }\n')
        (smoke/'Sources'/'CSQLite'/'shim.h').write_text('#include <sqlite3.h>\n')
        (smoke/'Tests'/'SmokeTests'/'Smoke.swift').write_text('import Testing\nimport Foundation\nimport CSQLite\n@Test func smoke() { #expect(sqlite3_libversion_number() > 0); let t = TimeZone(identifier:"Europe/Berlin")!; #expect(t.secondsFromGMT(for:Date(timeIntervalSince1970:0)) == 3600) }\n')
        smoke_text=run('smoke',[swift,'test','--jobs','4'],cwd=smoke,secs=240).read_text()
        need(re.search(r'Test run with 1 test .*passed',smoke_text) and '✘' not in smoke_text,'SMOKE_MARKER')
        report['swift_smoke_passed']=True
        git=shutil.which('git',path=PATH) or str(root()/'research-conda/bin/git')
        need(Path(git).is_file(),'GIT_MISSING')
        app=job/'app'; app.mkdir()
        run('git_init',[git,'init','--quiet'],cwd=app,secs=30)
        run('git_fetch',[git,'-c','core.hooksPath=/dev/null','fetch','--no-tags','--depth=1','https://github.com/fuxinger/albumist-ios.git',APP],cwd=app,secs=180)
        run('git_checkout',[git,'-c','core.hooksPath=/dev/null','checkout','--detach','FETCH_HEAD'],cwd=app,secs=90)
        need(run('git_pin',[git,'rev-parse','HEAD'],cwd=app,secs=15).read_text().strip()==APP,'APP_PIN')
        report['generator_blobs']={p:blob(app/p) for p in GEN}
        run('build',[swift,'build','--build-tests','--jobs','4'],cwd=app,secs=1200)
        klog=run('k0',[swift,'test','--skip-build','--filter','RandomLibraryTests'],cwd=app,secs=600,extra={'ALBUMIST_STRESS_SEEDS':'300','SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH':'4'})
        report['k0']=result_summary(klog)
        need(report['k0']['summary_passed'] and report['k0']['seed_count_proven'] and report['k0']['failed_markers']==0,'K0_EVIDENCE_INCOMPLETE')
        report['status']='K0_PASSED'
    except Blocked as e:
        report['reason']=str(e)
    except (OSError,ValueError,subprocess.SubprocessError,tarfile.TarError) as e:
        report['reason']='WORK_'+type(e).__name__.upper()
    report['utc']=stamp()
    atomic(job/'work-result.json',report)
    return 0 if report['status']=='K0_PASSED' else 75


def publish(job,report,already_locked=False):
    r=root(); sys.path.insert(0,str(r)); import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    need(t.REMOTE=='ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git','REMOTE_SCOPE')
    ref=('refs/heads/oracle-'+ID+'-terminal').encode()
    with (r/'telemetry.lock').open('a') as lock:
        if not already_locked:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(ref not in client.get_refs(path),'TERMINAL_EXISTS')
        with tempfile.TemporaryDirectory(prefix='a133-result-',dir=r) as tmp:
            repo=Path(tmp)/'repo'; x=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH); x.close()
            dest=repo/('oracle-'+ID+'.json')
            with dest.open('x') as out: json.dump(report,out,sort_keys=True,indent=2); out.write('\n')
            porcelain.add(str(repo),paths=[str(dest)])
            ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
            commit=porcelain.commit(str(repo),message=b'A133 lean Swift K0 terminal',author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
            need(client.get_refs(path).get(ref)==commit,'REPORT_READBACK')


def supervise(job,limit):
    # GNU timeout is a separate session/group leader; all trusted work inherits it.
    # Control/telemetry retain normal scheduling and are outside this group.
    with (job/'worker.lock').open('x') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with (job/'worker.log').open('xb') as log:
            p=subprocess.Popen(['/usr/bin/timeout','--kill-after=10',str(HARD),sys.executable,str(job/'worker.py'),'--work',str(limit)],cwd=job,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
            identity=process(p.pid)
            need(identity is not None and identity['pgrp']==p.pid and identity['session']==p.pid,'GROUP_IDENTITY')
            atomic(job/'lease.json',{'group':identity,'source_blob':blob(job/'worker.py'),'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'utc':stamp()})
            stop=False; started=time.monotonic()
            while p.poll() is None:
                if (job/'stop.request').exists() or time.monotonic()-started>HARD+15 or memavailable()<RAM or shutil.disk_usage(job).free<DISK or os.fstat(log.fileno()).st_size>1024**2:
                    stop=True; os.killpg(p.pid,signal.SIGTERM)
                    try:p.wait(timeout=10)
                    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=5)
                    break
                time.sleep(1)
            empty=not group_members(p.pid)
            if not empty:
                live=process(p.pid)
                need(live is None or live==identity,'GROUP_IDENTITY_CHANGED')
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass  # group emptied in the meantime (R3)
                for _ in range(15):  # processes in disk I/O can take a moment after SIGKILL (R3)
                    time.sleep(1); empty=not group_members(p.pid)
                    if empty: break
            result=job/'work-result.json'
            report=json.loads(result.read_text()) if result.is_file() and result.stat().st_size<=65536 else {'status':'UNKNOWN','reason':'NO_WORK_TERMINAL','app_commit':APP,'source_blob':blob(job/'worker.py')}
            report.update(utc=stamp(),worker_exit=p.returncode,group_empty=empty,stopped=stop,full_isolation=False)
            if not empty or stop or p.returncode!=0:
                report['status']='STOPPED' if stop and empty else ('BLOCKED' if empty and report['status']=='BLOCKED' else 'UNKNOWN')
            atomic(job/'terminal.json',report)
    # Local terminal survives a Git failure; no restart. Reserved finish task may publish.
    try: publish(job,report)
    except Exception: return 75
    return 0 if report['status']=='K0_PASSED' else 75


def control(mode):
    job=root()/ID; lease=json.loads((job/'lease.json').read_text())
    need(lease['source_blob']==blob(job/'worker.py'),'WORKER_PIN')
    need(lease['boot_id']==Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'BOOT_CHANGED')
    if mode=='stop':
        need(not (job/'terminal.json').exists(),'ALREADY_TERMINAL')
        x=lease['group']; need(process(x['pid'])==x,'GROUP_IDENTITY_CHANGED')
        with (job/'stop.request').open('x') as out:out.write(stamp()+'\n')
        return 0  # request only, not terminal confirmation
    need(mode=='finish','ARGS')
    with (job/'worker.lock').open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        need(not group_members(lease['group']['pid']),'GROUP_NOT_EMPTY')
        report=json.loads((job/'terminal.json').read_text()); need(report['source_blob']==lease['source_blob'] and report['group_empty'] is True,'TERMINAL_PIN')
        publish(job,report,already_locked=True)
    return 0


def launch():
    os.umask(0o077); r=root(); job=r/ID
    gate(os.getuid(),os.uname().machine,{t:shutil.which(t,path=PATH) for t in BRAKES},memavailable(),min(shutil.disk_usage(r).free,shutil.disk_usage('/').free))
    # Existing owner approval expires before the server control-channel deadline.
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD+180)<dt.datetime(2026,12,21,15,23,tzinfo=dt.timezone.utc),'DEADLINE')
    count=own_threads_and_workers(); limit=nproc_limit(count,*resource.getrlimit(resource.RLIMIT_NPROC))
    job.mkdir(mode=0o700)  # exclusive, no retry or reuse
    shutil.copyfile(__file__,job/'worker.py'); (job/'worker.py').chmod(0o600)
    need(blob(job/'worker.py')==blob(Path(__file__)),'WORKER_PIN')
    with (job/'supervisor.log').open('xb') as out:
        p=subprocess.Popen(['/usr/bin/timeout','--kill-after=10',str(HARD+150),sys.executable,str(job/'worker.py'),'--supervise',str(limit)],cwd=job,stdin=subprocess.DEVNULL,stdout=out,stderr=out,start_new_session=True,close_fds=True)
    for _ in range(20):
        if (job/'lease.json').is_file(): break
        need(p.poll() is None,'LAUNCH_FAILED'); time.sleep(.25)
    need((job/'lease.json').is_file(),'LAUNCH_UNCONFIRMED')
    print('A133_LEAN_WORKER_LAUNCHED_NOT_COMPLETED',flush=True)
    return 0

if __name__=='__main__':
    try:
        if len(sys.argv)==3 and sys.argv[1] in ('--work','--supervise'):
            job=root()/ID
            need(Path(__file__).resolve()==job/'worker.py','WORKER_SCOPE')
            sys.exit((work if sys.argv[1]=='--work' else supervise)(job,int(sys.argv[2])))
        need(len(sys.argv)==1,'ARGS'); sys.exit(launch())
    except Blocked as e:
        print('A133_BLOCKED',str(e),file=sys.stderr); sys.exit(75)
