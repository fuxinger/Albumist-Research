"""Read-only Kaggle authentication probe; no notebook submissions or data transfers."""
import os, sys, json, subprocess, tempfile, pathlib, re
from datetime import datetime, timezone

def probe():
    receipt = {"schema": "kaggle-auth-probe-v1", "timestamp_utc": datetime.now(timezone.utc).isoformat(),
               "cli_pin": "2.2.5", "gpu_jobs_submitted": 0, "research_data_transferred": False,
               "auth_verified": False, "quota_verified": False}
    token = os.environ.get("KAGGLE_API_TOKEN", "").strip()
    if not token:
        receipt["status"] = "TOKEN_NOT_INJECTED"
        return receipt
    if sys.version_info < (3, 11):
        receipt["status"] = "PYTHON_VERSION_UNSUPPORTED"
        return receipt
    try:
        with tempfile.TemporaryDirectory(prefix="albumist-kaggle-") as root:
            home = pathlib.Path(root)
            cfg = home / "config"
            cfg.mkdir(mode=0o700)
            safe_env = {k: os.environ[k] for k in ("PATH","LANG","LC_ALL","SSL_CERT_FILE","SSL_CERT_DIR","REQUESTS_CA_BUNDLE") if k in os.environ}
            safe_env.update({"HOME": root, "KAGGLE_CONFIG_DIR": str(cfg), "PIP_CONFIG_FILE": os.devnull, "PIP_DISABLE_PIP_VERSION_CHECK": "1", "PIP_NO_INPUT":"1"})
            def call(args, timeout, env):
                return subprocess.run(args, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
            v = call([sys.executable, "-m", "venv", str(home/"venv")], 45, safe_env)
            if v.returncode:
                receipt["status"] = "VENV_FAILED"
                return receipt
            py = str(home/"venv"/"bin"/"python")
            inst = call([py, "-m", "pip", "install", "--index-url", "https://pypi.org/simple", "--no-cache-dir", "--only-binary=:all:", "--retries", "0", "--timeout", "15", "kaggle==2.2.5"], 100, safe_env)
            if inst.returncode:
                receipt["status"] = "CLI_INSTALL_FAILED"
                return receipt
            env = dict(safe_env, KAGGLE_API_TOKEN=token)
            cli = str(home/"venv"/"bin"/"kaggle")
            a = call([cli, "kernels", "list", "--mine", "--page-size", "1"], 35, env)
            receipt["auth_exit"] = a.returncode
            combined = (a.stdout+"\n"+a.stderr).lower()
            auth_error = any(s in combined for s in ("unauthorized", "forbidden", "not authenticated", "could not find kaggle", "authenticate", "401 client error", "403 client error", "invalid token", "traceback"))
            valid_list = ("ref" in a.stdout.lower() and "title" in a.stdout.lower()) or "no kernels found" in a.stdout.lower()
            receipt["auth_verified"] = a.returncode == 0 and not auth_error and valid_list
            receipt["status"] = "AUTH_OK" if receipt["auth_verified"] else "AUTH_UNCONFIRMED"
            if receipt["auth_verified"]:
                q = call([cli, "quota"], 35, env)
                receipt["quota_exit"] = q.returncode
                # Only allowlisted numeric accelerator rows; never print raw output.
                rows = []
                for line in q.stdout.splitlines():
                    if re.fullmatch(r"[\s|+\-:.,0-9A-Za-z%/]+", line) and re.search(r"\b(GPU|TPU)\b", line, re.I) and re.search(r"\d",line):
                        if len(line) < 180 and token not in line:
                            rows.append(line.strip())
                receipt["quota_rows"] = rows[:8]
                receipt["quota_verified"] = q.returncode == 0 and bool(rows)
            return receipt
    except subprocess.TimeoutExpired:
        receipt["status"] = "TIMEOUT"
    except Exception as exc:
        receipt["status"] = "PROBE_ERROR"
        receipt["error_type"] = type(exc).__name__
    return receipt

print(json.dumps(probe(), sort_keys=True))
