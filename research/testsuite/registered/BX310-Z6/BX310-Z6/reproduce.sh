#!/bin/bash
set -eu
cd "$(dirname "$0")"; S="$1"; (cd "$S";sha256sum -c "$OLDPWD/source_hashes.txt"); B=$(mktemp -d);trap 'rm -rf "$B"' EXIT
bash build.sh "$S" "$B/original"
bash build.sh "$S" "$B/fast" candidate
bash build_slow.sh "$S" "$B/slow" candidate
python run.py "$B/original/run" "$B/fast/run" "$B/slow/run";python check.py
