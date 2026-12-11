"""Change only this user's existing Albumist private queue cron interval.
No root, service restart, cloud provisioning, or additional scheduler.
"""
import os
from pathlib import Path
import subprocess

def read_cron():
    return subprocess.run(["crontab", "-l"], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=10).stdout

def replacement(data, root):
    marker = b"# albumist-private-task-v1"
    suffix = (" * * * * /usr/bin/timeout --kill-after=5 240 "
              + str(root / "venv/bin/python") + " "
              + str(root / "private_task_runner.py") + " >"
              + str(root / "private-task-last.log") + " 2>&1 ").encode() + marker
    old = b"7,22,37,52" + suffix
    new = b"*/2" + suffix
    lines = data.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n").endswith(marker)]
    if len(matches) != 1:
        raise ValueError("expected exactly one private runner schedule")
    i = matches[0]
    raw = lines[i].rstrip(b"\r\n")
    if raw == new:
        return data
    if raw != old:
        raise ValueError("unexpected installed schedule; leave unchanged")
    lines[i] = new + lines[i][len(raw):]
    return b"".join(lines)

def main():
    if os.getuid() == 0:
        raise RuntimeError("root not permitted")
    root = Path.home() / ".albumist-oci"
    if not (root / "private_task_runner.py").is_file():
        raise RuntimeError("existing runner missing")
    before = read_cron()
    after = replacement(before, root)
    if before != after:
        if read_cron() != before:
            raise RuntimeError("crontab changed concurrently")
        subprocess.run(["crontab", "-"], input=after, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
    if read_cron() != after:
        raise RuntimeError("crontab readback mismatch")
    print("PRIVATE_POLL_2_MINUTES_VERIFIED")
if __name__ == "__main__":
    main()
