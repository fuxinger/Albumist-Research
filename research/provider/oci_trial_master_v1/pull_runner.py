#!/usr/bin/env python3
"""Unprivileged OCI bridge v1. Only a fixed health task; never executes remote code."""
import argparse
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.request

QUEUE = "https://raw.githubusercontent.com/fuxinger/Albumist-Research/main/research/provider/oci_trial_master_v1/queue.json"
ROOT = Path.home() / ".albumist-oci"
DEADLINE = dt.datetime(2027, 1, 6, 22, 59, tzinfo=dt.timezone.utc)
MARK = "# albumist-oci-bridge-v1"
LIMIT = 32768

def now():
    return dt.datetime.now(dt.timezone.utc)

def write_json(path, obj):
    fd, name = tempfile.mkstemp(dir=str(path.parent))
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(obj, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def validate(q):
    if not isinstance(q, dict) or set(q) != {"schema", "tasks"} or q["schema"] != "albumist-oci-queue-v1":
        raise ValueError("queue schema")
    tasks = q["tasks"]
    if not isinstance(tasks, list) or len(tasks) > 32:
        raise ValueError("queue size")
    ids = set()
    for t in tasks:
        if not isinstance(t, dict) or set(t) != {"id", "kind"}:
            raise ValueError("task schema")
        if not isinstance(t["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", t["id"]) or t["id"] in ids:
            raise ValueError("task ID")
        if t["kind"] != "health":
            raise ValueError("task not permitted")
        ids.add(t["id"])
    return tasks

def fetch():
    req = urllib.request.Request(QUEUE, headers={"User-Agent": "Albumist-OCI-Bridge/1", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=15) as response:
        if response.geturl() != QUEUE:
            raise ValueError("unexpected redirect")
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("queue exceeds limit")
    return validate(json.loads(raw))

def health():
    return {"architecture": os.uname().machine, "logical_cpus": os.cpu_count(),
            "available_disk_gib": round(shutil.disk_usage(ROOT).free / 2**30, 2),
            "python": sys.version.split()[0], "git_available": bool(shutil.which("git")),
            "github_queue_read": True, "model_tests_started": False}

def poll():
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (ROOT / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        status = {"time": now().isoformat(), "status": "BLOCKED", "model_tests_started": False}
        try:
            if now() >= DEADLINE:
                status["status"] = "EXPIRED"
            else:
                tasks = fetch()
                donefile = ROOT / "completed.json"
                done = json.loads(donefile.read_text()) if donefile.exists() else {}
                if not isinstance(done, dict) or len(done) > 128:
                    raise ValueError("completion journal invalid or full")
                for t in tasks:
                    if t["id"] in done:
                        continue
                    if len(done) >= 128:
                        raise ValueError("completion journal full")
                    done[t["id"]] = health()
                    write_json(donefile, done)
                status.update(status="READY", completed=len(done),
                              last_health=next(reversed(done.values()), None))
        except (OSError, ValueError, TypeError) as e:
            status["reason"] = type(e).__name__
        write_json(ROOT / "status.json", status)
        print(json.dumps(status, sort_keys=True))
        return 0 if status["status"] in ("READY", "EXPIRED") else 75

def install():
    if now() >= DEADLINE:
        raise SystemExit("trial bridge expired")
    if os.getuid() == 0:
        raise SystemExit("refusing root")
    if not shutil.which("crontab") or subprocess.run(["systemctl", "is-active", "--quiet", "crond"]).returncode:
        raise SystemExit("crond unavailable: no persistent runner installed")
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    ROOT.chmod(0o700)
    target = ROOT / "pull_runner.py"
    if Path(__file__).resolve() != target.resolve():
        temp = ROOT / ".runner-new"
        shutil.copyfile(__file__, temp)
        temp.chmod(0o600)
        os.replace(temp, target)
    if poll():
        raise SystemExit("initial poll blocked: cron not installed")
    env = dict(os.environ, LC_ALL="C")
    old = subprocess.run(["crontab", "-l"], capture_output=True, text=True, env=env)
    if old.returncode and "no crontab for" not in old.stderr.lower():
        raise SystemExit("cannot safely read crontab")
    lines = [line for line in old.stdout.splitlines() if not line.endswith(MARK)]
    cmd = " ".join(shlex.quote(s) for s in [sys.executable, str(target), "poll"])
    if "%" in cmd or "\n" in cmd:
        raise SystemExit("unsupported cron path")
    lines.append("*/15 * * * * " + cmd + " >/dev/null 2>&1 " + MARK)
    subprocess.run(["crontab", "-"], input="\n".join(lines)+"\n", text=True, check=True, env=env)
    print("BRIDGE_INSTALLED: health-only; cron every 15 minutes; no upload; no worker/model launch")

def selftest():
    valid = {"schema": "albumist-oci-queue-v1", "tasks": [{"id": "test", "kind": "health"}]}
    assert validate(valid) == valid["tasks"]
    for task in [{"id":"test","kind":"shell"}, {"id":"../x","kind":"health"},
                 {"id":"test","kind":"health","command":"whoami"}]:
        try:
            validate(dict(valid, tasks=[task]))
        except ValueError:
            continue
        raise AssertionError("unsafe task accepted")
    print("4 schema controls passed; no network or models")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["install", "poll", "status", "selftest"])
    a = p.parse_args()
    if a.action == "install":
        selftest()
        install()
    elif a.action == "poll":
        sys.exit(poll())
    elif a.action == "status":
        print((ROOT / "status.json").read_text())
    else:
        selftest()
