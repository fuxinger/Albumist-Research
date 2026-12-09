#!/bin/bash
set -eu
cd "$(dirname "$0")"
S="$1"; (cd "$S"; sha256sum -c "$OLDPWD/source_hashes.txt")
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
./build.sh "$S" "$B"; python generate.py; "$B/run" < cases.json > results.json; python check.py
