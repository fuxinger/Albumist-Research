"""A133-ORACLE-PREFLIGHT: one read-only host observation, private result only.
No sudo, install, job start, resize, IAM, retry, or new automation.
Existing short private runner owns telemetry.lock during this task.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

TASK = "a133-oracle-preflight-v1"
SHELL = "#!/usr/bin/env bash\n# Read-only host observations. No installation, network, jobs, or permission changes.\nset -eu\nexport LC_ALL=C\nprintf 'schema=albumist-compute-preflight-v1\\n'\nprintf 'utc=%s\\n' \"$(date -u +%FT%TZ)\"\nprintf 'architecture=%s\\n' \"$(uname -m)\"\nawk -F= '/^(ID|VERSION_ID)=/ {gsub(/\"/,\"\",$2); if($2 ~ /^[A-Za-z0-9._-]+$/) print \"os_\" tolower($1) \"=\" $2}' /etc/os-release\nprintf 'logical_cpus=%s\\n' \"$(getconf _NPROCESSORS_ONLN)\"\nawk '/^MemTotal:/{print \"memory_total_kib=\" $2} /^MemAvailable:/{print \"memory_available_kib=\" $2}' /proc/meminfo\ndf -Pk / | awk 'NR==2 {print \"root_total_kib=\" $2; print \"root_available_kib=\" $4}'\nprintf 'cgroup_fs=%s\\n' \"$(stat -fc %T /sys/fs/cgroup 2>/dev/null || echo unknown)\"\nfor controller in cpu memory pids; do\n  if grep -qw \"$controller\" /sys/fs/cgroup/cgroup.controllers 2>/dev/null; then\n    printf 'controller_%s=present\\n' \"$controller\"\n  else\n    printf 'controller_%s=unverified\\n' \"$controller\"\n  fi\ndone\nif command -v findmnt >/dev/null; then\n  opts=$(findmnt -n -o OPTIONS --target / 2>/dev/null || true)\n  case \",$opts,\" in *,prjquota,*|*,pquota,*) echo 'root_project_quota_mount_option=present';; *) echo 'root_project_quota_mount_option=unverified';; esac\n  printf 'root_filesystem=%s\\n' \"$(findmnt -n -o FSTYPE --target / 2>/dev/null || echo unknown)\"\nelse\n  echo 'root_project_quota_mount_option=unverified'\n  echo 'root_filesystem=unknown'\nfi\nfor tool in systemctl systemd-run systemd-analyze swift python3 git gpg xfs_quota timeout; do\n  if command -v \"$tool\" >/dev/null; then printf 'tool_%s=present\\n' \"$tool\"; else printf 'tool_%s=absent\\n' \"$tool\"; fi\ndone\nif command -v systemctl >/dev/null && command -v timeout >/dev/null; then\n  version=$(timeout 5 systemctl --version 2>/dev/null | awk 'NR==1 && $1==\"systemd\" {print $2}' || true)\n  printf 'systemd_version=%s\\n' \"${version:-unknown}\"\n  if units=$(timeout 5 systemctl list-units 'albumist-compute-*.service' --state=active,activating,deactivating --no-legend --plain --no-pager 2>/dev/null); then\n    printf 'known_compute_units=%s\\n' \"$(printf '%s\\n' \"$units\" | awk 'NF{n++} END{print n+0}')\"\n  else\n    echo 'known_compute_units=unknown'\n  fi\nfi\nif [ \"$(id -u)\" = 0 ]; then echo 'caller_root=yes'; else echo 'caller_root=no'; fi\nif getent passwd albumist-compute >/dev/null 2>&1; then echo 'compute_identity=present'; else echo 'compute_identity=unverified'; fi\n# Absence of a known unit is not complete worker inventory or permission proof.\necho 'scope=observations-only; no job, installation, or authorization'\n"
SHELL_SHA256 = "8b1fce4f147b2f3e96f71814d88fdccf86a18ebb0b70112fbba95ea0bd7866bd"
TOOLS = ("systemctl", "systemd-run", "systemd-analyze", "swift", "python3", "git", "gpg", "xfs_quota", "timeout")
NUMBERS = {"logical_cpus", "memory_total_kib", "memory_available_kib", "root_total_kib", "root_available_kib"}
TOKENS = {"architecture", "os_id", "os_version_id", "cgroup_fs", "root_filesystem"}
CHOICES = {"schema": {"albumist-compute-preflight-v1"},
           "scope": {"observations-only; no job, installation, or authorization"},
           "caller_root": {"yes", "no"},
           "compute_identity": {"present", "unverified"},
           "root_project_quota_mount_option": {"present", "unverified"}}
CHOICES.update({"controller_" + k: {"present", "unverified"} for k in ("cpu", "memory", "pids")})
CHOICES.update({"tool_" + k: {"present", "absent"} for k in TOOLS})


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse(raw):
    need(len(raw) <= 8192, "OUTPUT_BOUND")
    out = {}
    for line in raw.splitlines():
        key, sep, value = line.partition("=")
        need(sep and key not in out, "OUTPUT_FORMAT")
        if key in NUMBERS:
            need(re.fullmatch(r"[0-9]{1,14}", value), "NUMBER")
            value = int(value)
        elif key in TOKENS:
            need(re.fullmatch(r"[A-Za-z0-9._-]{1,64}", value), "TOKEN")
        elif key in CHOICES:
            need(value in CHOICES[key], "CHOICE")
        elif key in ("systemd_version", "known_compute_units"):
            need(value == "unknown" or re.fullmatch(r"[0-9]{1,8}", value), "OPTIONAL_VALUE")
        elif key == "utc":
            need(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value), "UTC")
            dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            raise ValueError("UNEXPECTED_FIELD")
        out[key] = value
    need((NUMBERS | TOKENS | set(CHOICES) | {"utc"}) <= set(out), "MISSING_FIELD")
    need(out["logical_cpus"] > 0 and 0 <= out["memory_available_kib"] <= out["memory_total_kib"] and 0 <= out["root_available_kib"] <= out["root_total_kib"], "BOUNDS")
    return out


def observe():
    need(hashlib.sha256(SHELL.encode()).hexdigest() == SHELL_SHA256, "SHELL_PIN")
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin", "LC_ALL": "C"}
    p = subprocess.run(["/usr/bin/bash", "-s"], input=SHELL, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL, env=env, timeout=25, check=True)
    return parse(p.stdout)


def publish(report, t):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    need(t.REMOTE == "ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git", "REMOTE_SCOPE")
    ref = ("refs/heads/oracle-" + TASK + "-terminal").encode()
    client, path = get_transport_and_path(t.REMOTE, ssh_command=t.SSH)
    need(ref not in client.get_refs(path), "TERMINAL_EXISTS")
    with tempfile.TemporaryDirectory(prefix="compute-preflight-", dir=str(t.R)) as tmp:
        repo = Path(tmp) / "repo"
        r = porcelain.clone(t.REMOTE, str(repo), branch="main", ssh_command=t.SSH)
        r.close()
        dest = repo / ("oracle-" + TASK + ".json")
        payload = json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
        need(len(payload) <= 16384, "REPORT_BOUND")
        with dest.open("x") as out:
            out.write(payload)
        porcelain.add(str(repo), paths=[str(dest)])
        ident = b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit = porcelain.commit(str(repo), message=b"Private read-only compute preflight result", author=ident, committer=ident)
        porcelain.push(str(repo), t.REMOTE, refspecs=[t.BRANCH + b":" + ref], ssh_command=t.SSH)
        need(client.get_refs(path).get(ref) == commit, "REPORT_READBACK")


def main():
    sys.path.insert(0, str(Path.home() / ".albumist-oci"))
    import telemetry as t
    os.umask(0o077)
    now = dt.datetime.now(dt.timezone.utc)
    need(os.getuid() != 0 and now + dt.timedelta(seconds=180) < t.DEADLINE, "SCOPE")
    b = Path(__file__).read_bytes()
    report = dict(schema="albumist-a133-host-preflight-v1", task=TASK,
                  source_blob=hashlib.sha1(("blob %d" % len(b)).encode() + b"\0" + b).hexdigest(),
                  shell_sha256=SHELL_SHA256, started_utc=now.isoformat(),
                  scope="host observations only; availability via fixed PATH; no admin or isolation proof",
                  dispatch_authorized=False, worker_inventory_verified=False, cost_verified=False,
                  installation_performed=False, cloud_changes=False)
    try:
        report["observations"] = observe()
        report["status"] = "HOST_OBSERVED"
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        report.update(status="HOST_OBSERVATION_BLOCKED", error_type=type(e).__name__)
    report["utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    publish(report, t)
    print("PREFLIGHT_PRIVATE_REPORT_PUBLISHED", report["status"])
    return 0 if report["status"] == "HOST_OBSERVED" else 75


if __name__ == "__main__":
    sys.exit(main())
