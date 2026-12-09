#!/bin/bash
set -eu
cd "$(dirname "$0")"; S="$1"; (cd "$S"; sha256sum -c "$OLDPWD/source_hashes.txt"); B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
bash build.sh "$S" "$B/original";bash build.sh "$S" "$B/candidate" candidate
python run.py "$B/original/run" "$B/candidate/run"; python check.py
