#!/bin/bash
set -eu
cd "$(dirname "$0")"; S="$1"; (cd "$S";sha256sum -c "$OLDPWD/source_hashes.txt"); B=$(mktemp -d);trap 'rm -rf "$B"' EXIT
bash build.sh "$S" "$B/orig"; OPENBLAS_NUM_THREADS=1 python run.py "$B/orig/run"; python check.py
