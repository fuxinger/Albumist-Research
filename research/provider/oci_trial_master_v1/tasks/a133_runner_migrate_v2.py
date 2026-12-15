"""A133-ORACLE-INSTALL/r2: candidate migration of the existing user runner.
Invoked once by the old private runner under its private-task and telemetry locks.
No new runner process, no root, no new credentials, no journal changes.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

OLD='2618410640f2c8426540d4f11a2d59b9654a8d0c'
NEW='c1df48a7731b713024583e6be9180c12fc2cfcc7'
COMMIT='9e9efc6fd41e495d115025b38c09f1c214365533'
URL='https://raw.githubusercontent.com/fuxinger/Albumist-Research/'+COMMIT+'/research/provider/oci_trial_master_v1/private_task_runner_v2.py'
DEADLINE=dt.datetime(2026,12,21,15,23,tzinfo=dt.timezone.utc)
MARK=' # albumist-private-task-v1'
ID='a133-runner-migrate-v2'

def need(ok,reason):
    if not ok: raise ValueError(reason)
def blob(b):
    return hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()
def replace_cron(old,root):
    expected='7,22,37,52 * * * * /usr/bin/timeout --kill-after=5 240 '+str(root/'venv/bin/python')+' '+str(root/'private_task_runner.py')+' >'+str(root/'private-task-last.log')+' 2>&1'+MARK
    lines=old.splitlines(keepends=True)
    matches=[i for i,line in enumerate(lines) if line.rstrip('\r\n').endswith(MARK)]
    need(len(matches)==1 and lines[matches[0]].rstrip('\r\n')==expected,'CRON_PIN')
    i=matches[0]
    # Two-minute nominal cadence. Existing runner has nonblocking task/telemetry
    # flock and 180s per-task timeout; overlapping polls do not execute tasks twice.
    lines[i]=lines[i].replace('7,22,37,52 * * * * ','1-59/2 * * * * ',1)
    return ''.join(lines)

def main():
    need(os.getuid()!=0 and len(sys.argv)==1 and dt.datetime.now(dt.timezone.utc)<DEADLINE,'SCOPE')
    os.umask(0o077)
    home=Path(pwd.getpwuid(os.getuid()).pw_dir);root=home/'.albumist-oci'
    need(root.is_dir() and root.resolve()==root and root.stat().st_uid==os.getuid(),'ROOT_SCOPE')
    state=root/'private-task-state.json';runner=root/'private_task_runner.py'
    need(all(p.is_file() and not p.is_symlink() and p.stat().st_uid==os.getuid() for p in (state,runner)),'FILES')
    need(state.stat().st_size<=131072 and runner.stat().st_size<=262144,'BOUND')
    journal=json.loads(state.read_text())
    need(isinstance(journal,dict) and len(journal)<128 and journal.get(ID,{}).get('status')=='STARTED','OLD_RUNNER_CONTEXT')
    old=runner.read_bytes();need(blob(old)==OLD,'OLD_PIN')
    with urllib.request.urlopen(URL,timeout=20) as f:
        need(f.geturl()==URL,'REDIRECT');new=f.read(262145)
    need(len(new)<=262144 and blob(new)==NEW,'NEW_PIN')
    compile(new,str(runner),'exec')
    crontab=shutil.which('crontab',path='/usr/bin:/bin:/usr/sbin:/sbin');need(crontab,'CRONTAB')
    env={'HOME':str(home),'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','LC_ALL':'C'}
    def read_cron():
        p=subprocess.run([crontab,'-l'],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,check=True)
        need(len(p.stdout)<=65536,'CRON_BOUND')
        return p.stdout.decode('utf-8')
    def install_cron(value):
        subprocess.run([crontab,'-'],input=value.encode(),env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=15,check=True)
    before=read_cron();after=replace_cron(before,root)
    # Exclusive durable rollback copies. Never modify or prune the journal.
    backup=root/'a133-runner-migrate-v2-backup';backup.mkdir(mode=0o700)
    for name,value in [('runner.py',old),('crontab.txt',before.encode())]:
        with (backup/name).open('xb') as f:f.write(value);f.flush();os.fsync(f.fileno())
    def install_runner(data):
        fd,tmp=tempfile.mkstemp(dir=root,prefix='.runner-v2-')
        try:
            with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
            os.replace(tmp,runner)
            fd=os.open(root,os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    need(read_cron()==before and blob(runner.read_bytes())==OLD,'CONCURRENT_CHANGE')
    install_runner(new)
    try:
        install_cron(after)
        need(read_cron()==after and blob(runner.read_bytes())==NEW,'READBACK')
    except Exception:
        # Never overwrite concurrent unrelated crontab changes.
        current=read_cron()
        if current==after:install_cron(before)
        elif current!=before:raise ValueError('ROLLBACK_CRON_CONFLICT')
        need(blob(runner.read_bytes())==NEW,'ROLLBACK_RUNNER_CONFLICT')
        install_runner(old)
        need(read_cron()==before and blob(runner.read_bytes())==OLD,'ROLLBACK_UNCONFIRMED')
        raise
    print('A133_RUNNER_V2_INSTALLED_JOURNAL_RETAINED',flush=True)

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('A133_RUNNER_MIGRATE_BLOCKED',type(e).__name__,file=sys.stderr);sys.exit(75)
