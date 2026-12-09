#!/bin/bash
set -eu
cd "$(dirname "$0")"; S="$1"; (cd "$S";sha256sum -c "$OLDPWD/source_hashes.txt"); B=$(mktemp -d);trap 'rm -rf "$B"' EXIT
bash build.sh "$S" "$B/orig"; bash build.sh "$S" "$B/z6" candidate
python run.py "$B/orig/run" "$B/z6/run"; python check.py
