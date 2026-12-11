#!/usr/bin/env bash
# Unprivileged, bounded, sanitized telemetry to the owner's private log repository.
set -euo pipefail
umask 077
test "$(id -u)" != 0
R="$HOME/.albumist-oci"
P="$R/venv/bin/python"
test -x "$P"
test -s "$R/logs_deploy"
test -f "$R/pull_runner.py"
test "$(date -u +%s)" -lt "$(date -u -d '2027-01-06 22:59:00 UTC' +%s)"
exec 9>"$R/telemetry-install.lock"
flock -n 9
command -v ssh >/dev/null
command -v crontab >/dev/null
systemctl is-active --quiet crond
D="$(mktemp -d "$R/telemetry-install.XXXXXX")"
trap 'rm -rf -- "$D"' EXIT
"$P" -m pip --isolated --disable-pip-version-check --no-input --timeout 20 --retries 1 download --index-url https://pypi.org/simple --no-deps --only-binary=:all: --dest "$D" dulwich==0.22.8
W=("$D"/dulwich-0.22.8-*.whl)
test "${#W[@]}" -eq 1
printf '%s  %s\n' 5b79b94726c3f4a9e5a830c649376fd0963236e73142a4290bac6bc9fc9cb120 "$W" | sha256sum -c
"$P" -m pip --isolated --disable-pip-version-check --no-input --timeout 20 --retries 1 install --index-url https://pypi.org/simple --only-binary=:all: "$W"
"$P" -m pip check
printf '%s\n' '[ssh.github.com]:443 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl' > "$R/logs_known_hosts"
cat > "$D/telemetry.py" <<'PY'
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import tempfile
from dulwich import porcelain
import oci

R = Path.home() / ".albumist-oci"
DEADLINE = dt.datetime(2027,1,6,22,59,tzinfo=dt.timezone.utc)
REMOTE = "ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git"
BRANCH = b"refs/heads/main"
SSH = " ".join(shlex.quote(x) for x in [
    "ssh", "-F", "/dev/null", "-i", str(R/"logs_deploy"),
    "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
    "-o", "StrictHostKeyChecking=yes", "-o", "UserKnownHostsFile="+str(R/"logs_known_hosts"),
    "-o", "GlobalKnownHostsFile=/dev/null", "-o", "HostKeyAlgorithms=ssh-ed25519",
    "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=2"
])
def read_status():
    try:
        p = R/"status.json"
        if p.stat().st_size > 32768:
            return {}
        d = json.loads(p.read_text())
        return d if isinstance(d,dict) else {}
    except (OSError,ValueError):
        return {}

def main():
    now=dt.datetime.now(dt.timezone.utc)
    if now >= DEADLINE:
        return
    with (R/"telemetry.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        d=read_status()
        state=d.get("status")
        if state not in ("READY","BLOCKED","EXPIRED"):
            state="UNKNOWN"
        stamp=d.get("time")
        try:
            age=int((now-dt.datetime.fromisoformat(stamp)).total_seconds())
        except (TypeError,ValueError):
            age=None
        completed=d.get("completed")
        if type(completed) is not int or not 0 <= completed <= 128:
            completed=None
        s={"schema":"albumist-oci-telemetry-v1","utc":now.isoformat(),
           "bridge_status":state,"bridge_age_seconds":age,
           "completed_health_tasks":completed,
           "oci_sdk":oci.__version__,"architecture":os.uname().machine,
           "logical_cpus":os.cpu_count(),
           "root_free_gib":round(shutil.disk_usage("/").free/2**30,2),
           "git_installed":bool(shutil.which("git")),
           "scope":"health-only; no raw logs or research payloads"}
        # Fresh temporary checkout, never force push, stage only one fixed file.
        with tempfile.TemporaryDirectory(prefix="telemetry-",dir=str(R)) as tmp:
            repo=Path(tmp)/"repo"
            r=porcelain.clone(REMOTE,str(repo),branch="main",ssh_command=SSH)
            r.close()
            p=repo/"oracle-master-status.json"
            if p.is_symlink() or (p.exists() and not p.is_file()):
                raise ValueError("unsafe target")
            p.write_text(json.dumps(s,sort_keys=True,indent=2)+"\n")
            porcelain.add(str(repo),paths=[str(p)])
            ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
            commit=porcelain.commit(str(repo),message=b"Oracle master health status",author=ident,committer=ident)
            result=porcelain.push(str(repo),REMOTE,refspecs=[BRANCH+b":"+BRANCH],ssh_command=SSH)
            # Verify actual remote HEAD even if push reports no explicit error.
            from dulwich.client import get_transport_and_path
            client,path=get_transport_and_path(REMOTE,ssh_command=SSH)
            if client.get_refs(path).get(BRANCH)!=commit:
                raise RuntimeError("remote receipt mismatch")
        print("TELEMETRY_PUSH_OK",commit.decode("ascii"))

if __name__=="__main__":
    try:
        main()
    except Exception as e:
        print("TELEMETRY_BLOCKED",type(e).__name__,file=sys.stderr)
        sys.exit(75)
PY
install -m 600 "$D/telemetry.py" "$R/telemetry.py"
timeout 120 "$P" "$R/telemetry.py"
# Only install recurring job after verified remote push. Preserve all unrelated entries.
export LC_ALL=C
if ! crontab -l > "$D/cron" 2> "$D/cron.err"; then
  grep -qi 'no crontab for' "$D/cron.err" || exit 1
fi
sed '/# albumist-oci-telemetry-v1$/d' "$D/cron" > "$D/new"
printf '*/15 * * * * /usr/bin/timeout 120 %s %s >%s 2>&1 # albumist-oci-telemetry-v1\n' "$P" "$R/telemetry.py" "$R/telemetry-last.log" >> "$D/new"
crontab "$D/new"
echo TELEMETRY_CRON_OK
