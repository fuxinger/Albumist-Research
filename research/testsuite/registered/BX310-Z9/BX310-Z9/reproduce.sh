#!/bin/bash
set -eu
cd "$(dirname "$0")"; S="$1"; (cd "$S";sha256sum -c "$OLDPWD/source_hashes.txt"); (cd "$S/../..";sha256sum -c "$OLDPWD/caller_source_hashes.txt"); B=$(mktemp -d);trap 'rm -rf "$B"' EXIT
bash build.sh "$S" "$B/orig"; bash build.sh "$S" "$B/strict" candidate
python run.py "$B/orig/run" "$B/strict/run"; python caller.py "$B/orig/run" "$B/strict/run"; python check.py
