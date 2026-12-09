#!/bin/sh
set -eu
# $1 exact extracted historical source root; $2 original BX136 PIN_VERIFIKATION.json
python extract.py "$1" "$2"
S="$1/Sources/AlbumistCore"
swiftc -parse-as-library "$S/Domain/Identifiers.swift" "$S/Domain/MediaAsset.swift" "$S/Trips/TripIdentity.swift" TripTypes.swift main.swift -o /tmp/albumist_identity_probe
OPENBLAS_NUM_THREADS=1 python run.py /tmp/albumist_identity_probe
python check.py
