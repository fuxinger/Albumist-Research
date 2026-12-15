"""A133 INSTALL phase I candidate. No dispatch, installation, or host writes."""
import json
import os
import re
import resource
import shutil
import subprocess
from pathlib import Path

PATH = '/usr/bin:/bin:/usr/sbin:/sbin'
PACKAGES = 'git gcc-c++ libcurl-devel libedit-devel libuuid-devel libxml2-devel ncurses-devel python3-devel rsync sqlite-devel unzip zip glibc-devel'.split()
TOOLS = 'unshare setsid taskset prlimit tar gzip timeout nice rpm getent gpgv python3 chrt loginctl systemctl getenforce'.split()
CONTROLLERS = {'cpu', 'memory', 'pids'}
GIB = 1024**3


def command(tool, *args):
    exe = shutil.which(tool, path=PATH)
    if not exe:
        return None
    try:
        p = subprocess.run([exe, *args], stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           env={'PATH': PATH, 'LC_ALL': 'C'}, timeout=4, check=False)
        if p.returncode or len(p.stdout) > 16384:
            return None
        return p.stdout.decode('utf-8', errors='strict').strip()
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def read(path):
    try:
        with open(path, encoding='utf-8') as f:
            s = f.read(16385)
        return s.strip() if len(s) <= 16384 else None
    except (OSError, UnicodeError):
        return None


def token(value):
    return value if isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9._+-]{1,128}', value) else None


def number(value):
    return int(value) if isinstance(value, str) and re.fullmatch(r'[0-9]{1,18}', value) else None


def observe():
    uid = os.getuid()
    data = {'unprivileged': uid != 0, 'architecture': token(command('uname', '-m')),
            'kernel': token(command('uname', '-r'))}
    # Never attempt a namespace probe as root.
    data['tools'] = {x: shutil.which(x, path=PATH) is not None for x in TOOLS}
    data['packages'] = {x: command('rpm', '-q', '--quiet', x) is not None for x in PACKAGES}
    data['user_namespaces'] = number(read('/proc/sys/user/max_user_namespaces'))
    data['selinux'] = token(command('getenforce'))
    data['net_ns'] = uid != 0 and command('unshare', '-U', '-r', '-n', 'true') == ''
    data['mount_pid_ipc_ns'] = uid != 0 and command('unshare', '-U', '-r', '-n', '-m', '-p', '-i', '--propagation', 'private', '--fork', '--kill-child', '--mount-proc', 'true') == ''
    user = command('getent', 'passwd', str(uid))
    fields = user.split(':') if user else []
    data['home_free'] = None
    if len(fields) == 7 and fields[2] == str(uid):
        try:
            home = Path(fields[5])
            if home.is_absolute() and home.resolve(strict=True) == home and home.stat().st_uid == uid and home.is_dir():
                data['home_free'] = shutil.disk_usage(home).free
        except OSError:
            pass
    data['root_free'] = shutil.disk_usage('/').free
    mem = read('/proc/meminfo') or ''
    m = re.search(r'^MemAvailable:\s+(\d+) kB$', mem, re.M)
    data['ram_available'] = int(m[1])*1024 if m else None
    data['cpus'] = len(os.sched_getaffinity(0))
    data['nproc_soft'], data['nproc_hard'] = resource.getrlimit(resource.RLIMIT_NPROC)
    swaps = read('/proc/swaps')
    data['swap_active'] = None if swaps is None else len(swaps.splitlines()) > 1
    psi = read('/proc/pressure/memory')
    data['memory_psi'] = bool(psi and psi.startswith('some ') and '\nfull ' in psi)
    user_state = command('loginctl', 'show-user', str(uid), '-p', 'State', '--value')
    linger = command('loginctl', 'show-user', str(uid), '-p', 'Linger', '--value')
    sessions = command('loginctl', 'show-user', str(uid), '-p', 'Sessions', '--value')
    data['user_state'] = user_state if user_state in {'offline','lingering','online','active','closing'} else None
    data['linger'] = linger if linger in {'yes','no'} else None
    data['session_count'] = len(sessions.split()) if sessions is not None else None
    # systemd-analyze resolves drop-ins. Unknown/default is not a verified value.
    conf = command('systemd-analyze', 'cat-config', 'systemd/logind.conf') or ''
    values = re.findall(r'^\s*KillUserProcesses\s*=\s*(yes|no)\s*$', conf, re.M)
    data['kill_user_processes'] = values[-1] if values else None
    cg = read('/proc/self/cgroup') or ''
    m = re.fullmatch(r'0::(/[^\n]*)', cg)
    data['own_cgroup_v2'] = bool(m)
    group = Path('/sys/fs/cgroup/user.slice') / f'user-{uid}.slice' / f'user@{uid}.service'
    data['user_controllers'] = sorted(CONTROLLERS & set((read(group/'cgroup.controllers') or '').split()))
    data['user_subtree'] = sorted(CONTROLLERS & set((read(group/'cgroup.subtree_control') or '').split()))
    data['subtree_writable_hint'] = os.access(group/'cgroup.subtree_control', os.W_OK)
    data['manager_state'] = token(command('systemctl', '--user', 'is-system-running'))
    return data


def assess(d):
    """Strictly a qualification hint. Cannot authorize any operation."""
    reasons = []
    def need(ok, reason):
        if not ok:
            reasons.append(reason)
    need(d['unprivileged'] and d['architecture'] == 'aarch64', 'HOST_IDENTITY')
    need(bool(d['kernel']) and d['selinux'] in {'Enforcing','Permissive','Disabled'}, 'KERNEL_SELINUX_UNKNOWN')
    need(all(d['tools'].get(t) is True for t in TOOLS), 'TOOL_MISSING')
    need(all(d['packages'].get(p) is True for p in PACKAGES), 'PKG_MISSING')
    need((d['user_namespaces'] or 0) > 0 and d['net_ns'], 'NS_USER_NET')
    need(d['mount_pid_ipc_ns'], 'NS_MOUNT_PID_IPC')
    need((d['home_free'] or 0) >= 15*GIB and d['root_free'] >= 15*GIB, 'DISK_RESERVE')
    need((d['ram_available'] or 0) >= 8*GIB and d['cpus'] >= 2, 'RAM_CPU_RESERVE')
    # Conservative qualification bound, not a measured per-user thread inventory.
    need(d['nproc_soft'] >= 512 and d['nproc_hard'] >= 512, 'NPROC_UNPROVEN')
    need(d['swap_active'] is False and d['memory_psi'], 'MEMORY_PRESSURE_UNPROVEN')
    need(d['own_cgroup_v2'] and set(d['user_controllers']) == CONTROLLERS and set(d['user_subtree']) == CONTROLLERS and d['subtree_writable_hint'], 'CGROUP_DELEGATION_UNPROVEN')
    need(d['manager_state'] in {'running','degraded'} and d['linger'] == 'yes', 'MANAGER_LIFETIME_UNPROVEN')
    return {'schema':'albumist-rootless-gate-candidate-v1', 'status':'BLOCKED' if reasons else 'QUALIFICATION_HINT_ONLY',
            'reasons': reasons, 'dispatch_authorized':False, 'installation_performed':False,
            'hard_limits_verified':False, 'sandbox_verified':False}


if __name__ == '__main__':
    # Local-only candidate; no private publish or existing queue integration.
    print(json.dumps(assess(observe()), sort_keys=True))
