#!/usr/bin/env bash
# Read-only host observations. No installation, network, jobs, or permission changes.
set -eu
export LC_ALL=C
printf 'schema=albumist-compute-preflight-v1\n'
printf 'utc=%s\n' "$(date -u +%FT%TZ)"
printf 'architecture=%s\n' "$(uname -m)"
awk -F= '/^(ID|VERSION_ID)=/ {gsub(/"/,"",$2); if($2 ~ /^[A-Za-z0-9._-]+$/) print "os_" tolower($1) "=" $2}' /etc/os-release
printf 'logical_cpus=%s\n' "$(getconf _NPROCESSORS_ONLN)"
awk '/^MemTotal:/{print "memory_total_kib=" $2} /^MemAvailable:/{print "memory_available_kib=" $2}' /proc/meminfo
df -Pk / | awk 'NR==2 {print "root_total_kib=" $2; print "root_available_kib=" $4}'
printf 'cgroup_fs=%s\n' "$(stat -fc %T /sys/fs/cgroup 2>/dev/null || echo unknown)"
for controller in cpu memory pids; do
  if grep -qw "$controller" /sys/fs/cgroup/cgroup.controllers 2>/dev/null; then
    printf 'controller_%s=present\n' "$controller"
  else
    printf 'controller_%s=unverified\n' "$controller"
  fi
done
if command -v findmnt >/dev/null; then
  opts=$(findmnt -n -o OPTIONS --target / 2>/dev/null || true)
  case ",$opts," in *,prjquota,*|*,pquota,*) echo 'root_project_quota_mount_option=present';; *) echo 'root_project_quota_mount_option=unverified';; esac
  printf 'root_filesystem=%s\n' "$(findmnt -n -o FSTYPE --target / 2>/dev/null || echo unknown)"
else
  echo 'root_project_quota_mount_option=unverified'
  echo 'root_filesystem=unknown'
fi
for tool in systemctl systemd-run systemd-analyze swift python3 git gpg xfs_quota timeout; do
  if command -v "$tool" >/dev/null; then printf 'tool_%s=present\n' "$tool"; else printf 'tool_%s=absent\n' "$tool"; fi
done
if command -v systemctl >/dev/null && command -v timeout >/dev/null; then
  version=$(timeout 5 systemctl --version 2>/dev/null | awk 'NR==1 && $1=="systemd" {print $2}' || true)
  printf 'systemd_version=%s\n' "${version:-unknown}"
  if units=$(timeout 5 systemctl list-units 'albumist-compute-*.service' --state=active,activating,deactivating --no-legend --plain --no-pager 2>/dev/null); then
    printf 'known_compute_units=%s\n' "$(printf '%s\n' "$units" | awk 'NF{n++} END{print n+0}')"
  else
    echo 'known_compute_units=unknown'
  fi
fi
if [ "$(id -u)" = 0 ]; then echo 'caller_root=yes'; else echo 'caller_root=no'; fi
if getent passwd albumist-compute >/dev/null 2>&1; then echo 'compute_identity=present'; else echo 'compute_identity=unverified'; fi
# Absence of a known unit is not complete worker inventory or permission proof.
echo 'scope=observations-only; no job, installation, or authorization'
