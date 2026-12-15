"""Local candidate: bounded compute admission and durable single-job journal.
No network, queue writes, service installation, subprocess launch or OCI actions.
All evidence must be authenticated outside this module; a plan is not a grant.
"""
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import tempfile

DEADLINE = dt.datetime(2027, 1, 6, 22, 59, tzinfo=dt.timezone.utc)
CAPS = {"build": 1800, "app-test": 7200, "mass-test": 21600}
FLAGS = ("scope_verified", "trial_cost_verified", "isolation_verified",
         "disk_quota_verified", "stop_verified", "inventory_verified",
         "toolchain_verified", "legacy_workers_stopped", "result_path_verified")
FIELDS = {"id", "profile", "app_commit", "entry_sha256", "runtime_sha256",
          "input_sha256", "seconds", "cpu_threads", "memory_mib", "scratch_mib"}
TERMINAL = {"SUCCEEDED", "FAILED", "STOPPED", "TIMED_OUT"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def bounded_int(value, low, high):
    require(type(value) is int and low <= value <= high, "invalid bound")
    return value


def utc(value):
    require(isinstance(value, dt.datetime) and value.utcoffset() is not None, "clock")
    return value.astimezone(dt.timezone.utc)


def plan(job, evidence, now):
    """Return a proposed unit only; not a running worker or authorization."""
    now = utc(now)
    require(type(job) is dict and set(job) == FIELDS, "job schema")
    name = job["id"]
    require(isinstance(name, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", name), "id")
    profile = job["profile"]
    require(isinstance(profile, str) and profile in CAPS, "profile")
    for key, width in (("app_commit", 40), ("entry_sha256", 64), ("runtime_sha256", 64), ("input_sha256", 64)):
        require(isinstance(job[key], str) and re.fullmatch(r"[a-f0-9]{%d}" % width, job[key]), "pin")
    seconds = bounded_int(job["seconds"], 1, CAPS[profile])
    cpu = bounded_int(job["cpu_threads"], 1, 1024)
    ram = bounded_int(job["memory_mib"], 128, 1048576)
    disk = bounded_int(job["scratch_mib"], 128, 1048576)
    require(all(evidence.get(k) is True for k in FLAGS), "unverified prerequisite")
    age = now - utc(evidence["verified_at"])
    require(dt.timedelta(0) <= age <= dt.timedelta(minutes=5), "stale evidence")
    end = min(DEADLINE, utc(evidence["trial_end"]))
    require(now + dt.timedelta(seconds=seconds + 120) < end, "deadline")
    require(cpu <= bounded_int(evidence["available_cpu_threads"], 1, 1024), "cpu reserve")
    require(ram + 8192 <= bounded_int(evidence["available_memory_mib"], 1, 1048576), "ram reserve")
    require(disk + 15360 <= bounded_int(evidence["available_disk_mib"], 1, 1048576), "disk reserve")
    # Fixed paths, no shell, separate OS identity, no Git credentials or network.
    work = f"/var/lib/albumist-compute/{name}"
    entry = f"/opt/albumist-compute/jobs/{name}/entry.py"
    unit = f"""[Unit]
Description=Albumist reviewed compute job {name}
[Service]
Type=exec
User=albumist-compute
Group=albumist-compute
ExecStart=/usr/bin/python3 -I {entry}
WorkingDirectory={work}
Environment=HOME={work}
Environment=PATH=/opt/albumist-compute/swift/bin:/usr/bin:/bin
Environment=SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH={cpu}
UMask=0077
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
PrivateNetwork=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
CapabilityBoundingSet=
ReadWritePaths={work}
CPUQuota={cpu * 100}%
MemoryMax={ram}M
MemorySwapMax=0
TasksMax=256
RuntimeMaxSec={seconds}s
TimeoutStopSec=15s
KillMode=control-group
SendSIGKILL=yes
Restart=no
StandardInput=null
StandardOutput=journal
StandardError=journal
"""
    return {"candidate_only": True, "dispatch_authorized": False,
            "job": dict(job), "unit_name": f"albumist-compute-{name}.service", "unit": unit,
            "deadline_utc": end.isoformat(), "start_before_utc": min(end - dt.timedelta(seconds=seconds + 120),
                utc(evidence["verified_at"]) + dt.timedelta(minutes=5)).isoformat()}


class Journal:
    """Local durable reference; not wired to the Oracle queue or systemd.
    All state transitions hold the same lock. No automatic retries or lease expiry.
    Production terminal evidence must come from the trusted supervisor, not the job.
    """
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = self.root / "journal.json"
        self.lock = self.root / "journal.lock"

    def _change(self, fn):
        with self.lock.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if self.path.exists():
                require(not self.path.is_symlink() and self.path.stat().st_size <= 1024*1024, "journal invalid")
                data = json.loads(self.path.read_text())
                require(type(data) is dict and set(data) == {"active", "jobs"} and type(data["jobs"]) is dict, "journal schema")
            else:
                data = {"active": None, "jobs": {}}
            result = fn(data)
            fd, name = tempfile.mkstemp(dir=self.root)
            try:
                with os.fdopen(fd, "w") as f:
                    json.dump(data, f, sort_keys=True, allow_nan=False)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(name, self.path)
                d = os.open(self.root, os.O_DIRECTORY)
                try:
                    os.fsync(d)
                finally:
                    os.close(d)
            finally:
                if os.path.exists(name):
                    os.unlink(name)
            return result

    def claim(self, job, evidence, now):
        now = utc(now)
        candidate = plan(job, evidence, now)
        name = candidate["job"]["id"]
        require(now < utc(dt.datetime.fromisoformat(candidate["start_before_utc"])), "expired claim")
        def change(d):
            require(d["active"] is None and name not in d["jobs"] and len(d["jobs"]) < 128, "lease or id unavailable")
            d["active"] = name
            d["jobs"][name] = {"state": "CLAIMED", "job": candidate["job"], "utc": now.isoformat()}
            return "CLAIMED"
        return self._change(change)

    def transition(self, name, state, now, *, terminal_verified=False, result_sha256=None):
        now = utc(now)
        def change(d):
            require(d["active"] == name and name in d["jobs"], "lease owner")
            r = d["jobs"][name]
            require(now >= utc(dt.datetime.fromisoformat(r["utc"])), "clock reversal")
            old = r["state"]
            allowed = {"CLAIMED": {"RUNNING", "STOP_REQUESTED", "UNKNOWN"},
                       "RUNNING": {"STOP_REQUESTED", "UNKNOWN"} | TERMINAL,
                       "STOP_REQUESTED": {"UNKNOWN"} | TERMINAL,
                       "UNKNOWN": TERMINAL}
            require(state in allowed.get(old, set()), "invalid transition")
            if state in TERMINAL:
                require(terminal_verified is True, "terminal proof missing")
                require(isinstance(result_sha256, str) and re.fullmatch(r"[a-f0-9]{64}", result_sha256), "result pin")
                r["result_sha256"] = result_sha256
                d["active"] = None
            r.update(state=state, utc=now.isoformat())
            return state
        return self._change(change)
