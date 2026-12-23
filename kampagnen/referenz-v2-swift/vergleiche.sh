#!/bin/bash
# Die fünf Vergleiche der App mit der unabhängigen Referenz (A177). Nur Linux, nur ausgedachte Daten, kein Tor.
# Aufruf: vergleiche.sh <App-Checkout, sauber> <Research-Checkout> <neuer Ausgabeordner> [Startwerte, z. B. 1-60]
# swift muss im PATH liegen. Exitcode 1 = ein Vergleich hat Funde, Ungemessenes oder null Bestandene; Einzelheiten je .log.
set -u
APP=$(realpath "$1"); R=$(realpath "$2")/kampagnen; OUT=$(realpath -m "$3"); SEEDS=${4:-1-60}
C=$(git -C "$APP" rev-parse HEAD); V=$(git -C "$R" rev-parse HEAD); ref="$R/referenz-v2"; prog="$R/referenz-v2-swift"
mkdir -p "$OUT"; rot=0
lauf() { local n=$1; shift; "$@" > "$OUT/$n.log" 2>&1; local rc=$?; [ $rc = 0 ] || rot=1; echo "$n: Ende $rc, $(tail -c 220 "$OUT/$n.log" | tr '\n' ' ')"; }
lauf panel env PYTHONPATH="$ref/v1" python3 -B "$ref/prepare_panel.py" "$OUT/eingabe" --app-commit "$C" \
  --generator-blob "$(git hash-object "$ref/panel_r4.py")" --spec-blob "$(git hash-object "$ref/PANEL-R4.md")"
lauf grenzfaelle python3 -B "$prog/grenzfaelle.py" --app "$APP" --panel "$OUT/eingabe" \
  --manifest-sha256 "$(sha256sum "$OUT/eingabe/manifest.json" | cut -d' ' -f1)" --out "$OUT/grenzfaelle" \
  --vergleich "$ref" --referenz "$ref/v1" --comparison-commit "$V" --vorschlaege
lauf alben python3 -B "$prog/alben.py" --app "$APP" --chatgpt "$ref" --referenz "$ref/v1" --out "$OUT/alben"
for p in lebenszyklus spaetfotos inhalte; do
  lauf $p python3 -B "$prog/$p.py" --app "$APP" --app-commit "$C" --out "$OUT/$p" --seeds "$SEEDS" --vergleich "$ref" --comparison-commit "$V"
done
exit $rot
