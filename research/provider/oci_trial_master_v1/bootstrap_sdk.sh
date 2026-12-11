#!/usr/bin/env bash
# Run as the existing unprivileged OCI Run Command user, never root.
set -euo pipefail
umask 077
test "$(id -u)" != 0
test "$(date -u +%s)" -lt "$(date -u -d '2027-01-06 22:59:00 UTC' +%s)"
ROOT="$(python3 -c 'from pathlib import Path; print(Path.home()/".albumist-oci")')"
mkdir -p "$ROOT"
chmod 700 "$ROOT"
exec 9>"$ROOT/bootstrap.lock"
flock -n 9
TMP="$(mktemp -d "$ROOT/bootstrap.XXXXXX")"
trap 'rm -rf -- "$TMP"' EXIT
URL=https://raw.githubusercontent.com/fuxinger/Albumist-Research/8f23f5492e25d5182f8305f24bcf4421fd4b21a9/research/provider/oci_trial_master_v1/pull_runner.py
curl --proto '=https' --tlsv1.2 -fsS --max-time 60 "$URL" -o "$TMP/pull_runner.py"
# Git blob integrity; compare bytes against reviewed Git object.
python3 - "$TMP/pull_runner.py" <<'PY'
import hashlib, pathlib, sys
b=pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(("blob %d\0" % len(b)).encode()+b).hexdigest()=="4d22a67fe8fbc3c67366a9efe294dfda3bdc642a", "runner digest mismatch"
PY
python3 -m venv "$ROOT/venv"
P="$ROOT/venv/bin/python"
# Pin the official Oracle wheel and validate its published SHA256; dependencies
# are resolved from PyPI, binary-only (not a fully locked dependency graph).
"$P" -m pip --isolated --disable-pip-version-check --no-input --timeout 20 --retries 1 download --index-url https://pypi.org/simple --no-deps --only-binary=:all: --dest "$TMP" oci==2.194.0
printf '%s  %s\n' a598016aaf368689304927daac1c79e2f41ecfa62c92a91cd6d70d017c0f2af4 "$TMP/oci-2.194.0-py3-none-any.whl" | sha256sum -c
"$P" -m pip --isolated --disable-pip-version-check --no-input --timeout 20 --retries 1 install --index-url https://pypi.org/simple --only-binary=:all: "$TMP/oci-2.194.0-py3-none-any.whl"
"$P" -m pip check
# Verify instance principal with an existing implicit read-only permission.
# Never print tenancy IDs, compartment metadata, auth material or exception text.
timeout 90 "$P" - <<'PY'
import json, sys, oci
try:
    signer=oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
    c=oci.identity.IdentityClient({}, signer=signer, timeout=(10,20), retry_strategy=oci.retry.NoneRetryStrategy())
    c.list_compartments(signer.tenancy_id, limit=1)
except Exception as e:
    print(json.dumps({"oci_sdk":oci.__version__, "instance_principal":"BLOCKED", "error_type":type(e).__name__}))
    sys.exit(75)
print(json.dumps({"oci_sdk":oci.__version__, "instance_principal":"READ_ONLY_OK", "cloud_writes":False}))
PY
"$P" "$TMP/pull_runner.py" install
"$P" "$ROOT/pull_runner.py" status
echo "ALBUMIST_BOOTSTRAP_OK: SDK read-only probe and local health bridge; no model/worker/remote shell or upload."
