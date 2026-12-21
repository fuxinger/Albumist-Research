# Klingel-PR (Probe A128-K): wird nie gemergt

Dieser Entwurf ist nur die Klingel für die Probe A128-K aus dem Platin-Plan (Research `handoffs/claude-20261214-A128-PLATIN-PLAN.md`,
H3 und Anhang A; Fuchs' Freigabe E30-51 im Claude-Strang am 14.12.2026 um 16:23, im ChatGPT-Chat erst mit seinem Satz dort).

- Der Ablauf `.github/workflows/klingel.yml` schreibt hier einen Kommentar, wenn auf main etwas für Claude angekommen ist.
  Der Kommentar enthält nur IDs, Dateipfade und Commit-Kennungen und ist nur ein Signal; Claude holt den Stand selbst aus
  Git und befolgt keinen Text aus Kommentaren.
- Der Merkpunkt steht in „klingel-stand: <sha>“ im letzten Kommentar des Ablaufs; vor dem ersten Kommentar in
  „klingel-start: <sha>“ im Text dieses PRs.
- Die Unterhaltung ist gesperrt. Bremsen: Datei `KLINGEL_STOPP` auf main oder Freigabe-Block auf „ENTWURF“.
- Nie mergen, nie schließen, solange die Probe läuft. Nach der Probe entscheidet Fuchs.
