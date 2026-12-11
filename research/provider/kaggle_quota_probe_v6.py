"""Read-only Kaggle authentication probe; no notebook submissions or data transfers."""
import os, sys, json, subprocess, tempfile, pathlib, re
from datetime import datetime, timezone

def probe():
    receipt = {"schema": "kaggle-quota-probe-v6", "timestamp_utc": datetime.now(timezone.utc).isoformat(),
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
            # CLI v2.2.5 publishes resource/used/remaining/total/refreshAt.
            def parse_quota(raw):
                rows=json.loads(raw)
                if not isinstance(rows,list) or not 1<=len(rows)<=2:raise ValueError("schema")
                out={}
                for row in rows:
                    if not isinstance(row,dict) or row.get("resource") not in ("GPU","TPU"):raise ValueError("resource")
                    resource=row["resource"]
                    if resource in out:raise ValueError("duplicate")
                    nums={}
                    for key in ("used","remaining","total"):
                        value=row.get(key)
                        if not isinstance(value,str) or not re.fullmatch(r"\d{1,5}\.\d{2}h",value):raise ValueError("hours")
                        nums[key]=float(value[:-1])
                    if abs(max(0,nums["total"]-nums["used"])-nums["remaining"])>0.021:raise ValueError("inconsistent")
                    refresh=row.get("refreshAt")
                    if not isinstance(refresh,str) or len(refresh)>40:raise ValueError("refresh")
                    if refresh:
                        dt=datetime.fromisoformat(refresh.replace("Z","+00:00"))
                        if dt.tzinfo is None:raise ValueError("timezone")
                        nums["refresh_utc"]=dt.astimezone(timezone.utc).isoformat()
                    out[resource]=nums
                if "GPU" not in out:raise ValueError("GPU absent")
                return out
            fixture='[{"resource":"GPU","used":"1.00h","remaining":"29.00h","total":"30.00h","refreshAt":"2026-12-14T00:00:00+00:00"}]'
            assert parse_quota(fixture)["GPU"]["remaining"]==29
            for bad in ("{}",fixture.replace("29.00h","99.00h"),fixture.replace("GPU","OTHER"),fixture.replace("1.00h","token")):
                try:parse_quota(bad)
                except ValueError:pass
                else:raise AssertionError("invalid fixture")
            receipt["fixture_checks"]=5
            q=call([cli,"quota","--format","json"],35,env)
            receipt["quota_exit"]=q.returncode
            receipt["quota_category"]=category(q)
            if q.returncode==0 and receipt["quota_category"]=="EXIT_OK":
                if len(q.stdout)>8192:raise ValueError("output bound")
                receipt["quota_hours"]=parse_quota(q.stdout)
                receipt["quota_verified"]=True
                receipt["auth_verified"]=True
                receipt["status"]="QUOTA_VERIFIED"
            else:receipt["status"]="QUOTA_UNCONFIRMED"
            return receipt
    except subprocess.TimeoutExpired:
        receipt["status"] = "TIMEOUT"
    except Exception as exc:
        receipt["status"] = "PROBE_ERROR"
        receipt["error_type"] = type(exc).__name__
    return receipt

print(json.dumps(probe(), sort_keys=True))
