#!/usr/bin/env bash
# A137-SWIFT/r1: Swift-Export im Austauschformat v1 (a137-library/1, a137-result/1) aus einem App-Stand.
# Wendet export-v1.patch (nur neue Testdateien) auf einen sauberen App-Checkout an, baut die Tests, exportiert und
# prüft, dass jedes Ergebnis den SHA-256 genau der Bytes seiner Fixture-Datei trägt. Nur synthetische Daten.
# Aufruf: export.sh <App-Checkout> <Ausgabeordner> [erster_seed=1] [anzahl_seeds=16] [z207=1]
set -euo pipefail
app=$(cd "$1" && pwd); out=$(mkdir -p "$2" && cd "$2" && pwd)
first=${3:-1}; count=${4:-16}; z207=${5:-1}
here=$(cd "$(dirname "$0")" && pwd)
test="Tests/AlbumistEngineTests"
cd "$app"
if [ -n "$(git status --porcelain)" ]; then echo "::error::App-Checkout nicht sauber; der Export braucht genau einen Commit" >&2; exit 2; fi
git apply --check "$here/export-v1.patch"
git apply "$here/export-v1.patch"
export ALBUMIST_EXPORT_DIR="$out"
export ALBUMIST_EXPORT_APP_COMMIT; ALBUMIST_EXPORT_APP_COMMIT=$(git rev-parse HEAD)
export ALBUMIST_EXPORT_GENERATOR_BLOB_RANDOM; ALBUMIST_EXPORT_GENERATOR_BLOB_RANDOM=$(git rev-parse "HEAD:$test/RandomLibraryTests.swift")
export ALBUMIST_EXPORT_GENERATOR_BLOB_Z207; ALBUMIST_EXPORT_GENERATOR_BLOB_Z207=$(git hash-object "$test/ReferenceExportV1+Z207.swift")
export ALBUMIST_EXPORT_FIXTURE_BLOB; ALBUMIST_EXPORT_FIXTURE_BLOB=$(git hash-object "$test/ReferenceExportV1Tests.swift")
export ALBUMIST_EXPORT_FIRST_SEED="$first" ALBUMIST_EXPORT_SEEDS="$count" ALBUMIST_EXPORT_Z207="$z207"
swift build --build-tests
swift test --skip-build --filter ReferenceExportV1Tests
python3 -I - "$out" <<'PY'
import hashlib, json, sys
from pathlib import Path
out = Path(sys.argv[1]); n = 0
for lib in sorted(out.glob('*.library.json')):
    res = lib.with_name(lib.name.replace('.library.json', '.result.json'))
    if hashlib.sha256(lib.read_bytes()).hexdigest() != json.loads(res.read_bytes())['fixture_sha256']:
        sys.exit(f'Fingerabdruck passt nicht: {lib.name}')
    n += 1
print(f'{n} Fixtures, alle Fingerabdrücke stimmen')
PY
