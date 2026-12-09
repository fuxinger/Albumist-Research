#!/bin/sh
set -eu
python extract.py "$1" "$2"
S="$1/Sources/AlbumistCore"
swiftc -parse-as-library "$S/Domain/Identifiers.swift" PreviewFragment.swift main.swift -o /tmp/albumist_preview_probe
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py /tmp/albumist_preview_probe
python check.py
