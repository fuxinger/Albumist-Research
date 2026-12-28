#!/usr/bin/env bash
# Das Swift-Abbild der Linux-Läufe, aus der ersten von drei Quellen, die es hergibt (Befund Z605, 27.12.2026).
#
# Bis dahin stand es als `container:` im Ablauf. Dort gibt es nur eine Quelle, und GitHub holt sie vor dem ersten Schritt:
# Lehnte sie ab, rechnete der Lauf nicht (Docker Hub am 16.12.2026, Lauf 23, „unauthorized“; der AWS-Spiegel am 27.12.2026,
# Lauf 52096511512, „toomanyrequests: Data limit exceeded“). Alle drei liefern dasselbe Abbild, denn geholt wird es nach
# seiner Prüfsumme (swift:6.4-noble, x64 und ARM; Docker prüft sie beim Laden).
#
#   swift_abbild.sh holen      holt das Abbild und startet daraus den Container „swift“ für die weiteren Schritte
#   swift_abbild.sh <Skript>   führt das Skript eines Schritts darin aus: `shell: bash …/swift_abbild.sh {0}`
#
# Der Container sieht den Arbeitsordner und den Zwischenordner des Läufers unter denselben Pfaden, und jeder Schritt bekommt seine
# Umgebung; so gelten $GITHUB_OUTPUT und $GITHUB_STEP_SUMMARY wie sonst. Schritte mit `uses:` laufen auf dem Läufer selbst.
set -euo pipefail

SUMME=sha256:bebbd782deedca01bba833c13bc9c59fdedfe021d6ef297d257e2ea316998a64
QUELLEN=(public.ecr.aws/docker/library/swift docker.io/library/swift mirror.gcr.io/library/swift)
RUNDEN=3
PAUSE=${SWIFT_ABBILD_PAUSE:-30} # Sekunden zwischen zwei Runden; die Tests setzen 0

holen() {
  local runde quelle
  for ((runde = 1; runde <= RUNDEN; runde++)); do
    for quelle in "${QUELLEN[@]}"; do
      if docker pull --quiet "$quelle@$SUMME"; then
        echo "SWIFT_ABBILD von $quelle (Runde $runde)"
        # Im Container rechnet root, die Ordner gehören dem Läufer: Ohne den Vermerk lehnt git sie ab („dubious ownership“, Ende 128),
        # und A141 lieferte in Lauf 13 nichts (28.12.2026). Bei `container:` hatte GitHub den Vermerk selbst gesetzt.
        docker run --detach --init --name swift --env GIT_CONFIG_COUNT=1 --env GIT_CONFIG_KEY_0=safe.directory \
          --env GIT_CONFIG_VALUE_0='*' --volume "$GITHUB_WORKSPACE:$GITHUB_WORKSPACE" --volume "$RUNNER_TEMP:$RUNNER_TEMP" \
          "$quelle@$SUMME" sleep infinity
        return
      fi
      echo "::warning title=Swift-Abbild::$quelle gibt das Abbild nicht her (Runde $runde von $RUNDEN)"
    done
    ((runde == RUNDEN)) || sleep "$PAUSE"
  done
  echo "::error title=Swift-Abbild::Keine der ${#QUELLEN[@]} Quellen gibt das Abbild her; gerechnet wurde nichts"
  return 1
}

ausfuehren() {
  local name umgebung=()
  while read -r name; do
    case "$name" in
      # Gehört dem Läufer, nicht dem Schritt; im Container gelten seine eigenen Werte.
      PATH | HOME | USER | LOGNAME | SHELL | SHLVL | PWD | OLDPWD | HOSTNAME | TMPDIR | LANG | LC_* | XDG_* | SWIFT_* | _) ;;
      *) umgebung+=(--env "$name") ;;
    esac
  done < <(compgen -e)
  exec docker exec --workdir "$PWD" "${umgebung[@]}" swift bash --noprofile --norc -eo pipefail "$1"
}

case "${1:-}" in
  holen) holen ;;
  '') echo "swift_abbild.sh: holen oder ein Skript" >&2; exit 2 ;;
  *) ausfuehren "$1" ;;
esac
