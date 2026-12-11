"""Read-only Kaggle authentication probe; no notebook submissions or data transfers."""
import os, sys, json, subprocess, tempfile, pathlib, re
from datetime import datetime, timezone

def probe():
    receipt = {"schema": "kaggle-auth-probe-v5", "timestamp_utc": datetime.now(timezone.utc).isoformat(),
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
            inst = call([py, "-m", "pip", "install", "--index-url", "https://pypi.org/simple", "--no-cache-dir", "--only-binary=:all:", "--retries", "0", "--timeout", "15", "kaggle==2.2.5", "six==1.17.0"], 100, safe_env)
            if inst.returncode:
                receipt["status"] = "CLI_INSTALL_FAILED"
                return receipt
            env = dict(safe_env, KAGGLE_API_TOKEN=token)
            cli = str(home/"venv"/"bin"/"kaggle")
            def category(p):
                msg=(p.stdout+"\n"+p.stderr).lower()
                checks=[
                    ("MISSING_SIX",("no module named 'six'",'no module named "six"')),
                    ("IMPORT_ERROR",("modulenotfounderror","importerror")),
                    ("HTTP_401",("401 client error","401 unauthorized","status code 401","status=401")),
                    ("HTTP_403",("403 client error","403 forbidden","status code 403","status=403")),
                    ("AUTH_REQUIRED",("authentication required","invalid token","not authenticated","unauthorized","could not find kaggle")),
                    ("TLS_ERROR",("sslerror","certificate verify failed")),
                    ("NETWORK_ERROR",("connectionerror","connection refused","name resolution","network is unreachable")),
                    ("THROTTLED",("429 client error","too many requests")),
                    ("CLI_ARGUMENT",("unrecognized arguments","invalid choice")),
                    ("RUNTIME_ERROR",("traceback",)),
                ]
                for name,patterns in checks:
                    if any(x in msg for x in patterns):return name
                return "EXIT_OK" if p.returncode==0 else "UNCLASSIFIED_EXIT"
            # Check CLI import/version before using the credential.
            v=call([cli,"--version"],20,safe_env)
            receipt["cli_version_exit"]=v.returncode
            receipt["cli_version_category"]=category(v)
            if v.returncode:
                receipt["status"]="CLI_RUNTIME_BLOCKED"
                return receipt
            # Quota requires authenticated account; no job creation.
            q=call([cli,"quota"],35,env)
            receipt["quota_exit"]=q.returncode
            receipt["quota_category"]=category(q)
            # Do not expose raw rows; allow only accelerator names and numeric hours/percent.
            receipt["quota_rows_count"]=sum(1 for line in q.stdout.splitlines() if re.search(r"\b(GPU|TPU)\b",line,re.I) and re.search(r"\d",line))
            receipt["quota_verified"]=q.returncode==0 and receipt["quota_category"]=="EXIT_OK" and receipt["quota_rows_count"]>0
            a=call([cli,"kernels","list","--mine","--page-size","1"],35,env)
            receipt["auth_exit"]=a.returncode
            receipt["auth_category"]=category(a)
            valid_list=("ref" in a.stdout.lower() and "title" in a.stdout.lower()) or "no kernels found" in a.stdout.lower()
            receipt["auth_verified"]=receipt["quota_verified"] or (a.returncode==0 and receipt["auth_category"]=="EXIT_OK" and valid_list)
            receipt["status"]="AUTH_OK" if receipt["auth_verified"] else "AUTH_UNCONFIRMED"
            return receipt
    except subprocess.TimeoutExpired:
        receipt["status"] = "TIMEOUT"
    except Exception as exc:
        receipt["status"] = "PROBE_ERROR"
        receipt["error_type"] = type(exc).__name__
    return receipt

print(json.dumps(probe(), sort_keys=True))
