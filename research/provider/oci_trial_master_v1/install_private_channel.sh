#!/usr/bin/env bash
set -euo pipefail
umask 077
test "$(id -u)" != 0
test "$(date -u +%s)" -lt "$(date -u -d '2027-01-06 22:59:00 UTC' +%s)"
R="$HOME/.albumist-oci"
P="$R/venv/bin/python"
test -x "$P"
test -f "$R/telemetry.py"
test -s "$R/logs_deploy"
systemctl is-active --quiet crond
exec 9>"$R/private-channel-install.lock"
flock -n 9
D="$(mktemp -d "$R/private-install.XXXXXX")"
trap 'rm -rf -- "$D"' EXIT
curl --proto '=https' --tlsv1.2 -fsS --max-time 60 https://raw.githubusercontent.com/fuxinger/Albumist-Research/96e10ffc2b98200d2fef5c95845b580ea125f736/research/provider/oci_trial_master_v1/private_task_runner.py -o "$D/private_task_runner.py"
"$P" - "$D/private_task_runner.py" <<'PY'
import hashlib,pathlib,sys
b=pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()=="2618410640f2c8426540d4f11a2d59b9654a8d0c"
compile(b,sys.argv[1],"exec")
PY
install -m 600 "$D/private_task_runner.py" "$R/private_task_runner.py"
export LC_ALL=C
if ! crontab -l > "$D/cron" 2> "$D/err"; then
  grep -qi 'no crontab for' "$D/err" || exit 1
fi
sed '/# albumist-private-task-v1$/d' "$D/cron" > "$D/new"
printf '7,22,37,52 * * * * /usr/bin/timeout --kill-after=5 240 %s %s >%s 2>&1 # albumist-private-task-v1\n' "$P" "$R/private_task_runner.py" "$R/private-task-last.log" >> "$D/new"
crontab "$D/new"
echo PRIVATE_TASK_CRON_INSTALLED
if timeout --kill-after=5 240 "$P" "$R/private_task_runner.py" > "$R/private-task-last.log" 2>&1; then
  echo PRIVATE_TASK_FIRST_POLL_DONE
else
  echo PRIVATE_TASK_FIRST_POLL_BLOCKED_CHECK_PRIVATE_RECEIPT
fi
