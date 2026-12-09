# BX230 – kompakte Evidenzablage
Zusätzliche Ablage am 2026-12-09, kein neuer Forschungspunkt und keine neue Modellabnahme. Originalarchiv SHA256 655e4e57313e7855a3f70b4c9c011bb1f3eff2d9edea4d316b5f38708086a926, erneut 23/23 interne Manifestpositionen geprüft.
- SHA256SUMS.original.txt, pincheck.json, predecessor.log und first_failure.log: byteidentische Kopien aus BX230, Git-Blob-IDs vor Commit gegen lokale Originale verglichen.
- input_fingerprints.csv und model_snapshot.json: kompakte, aus BX229/results.json übertragene Daten (23 Eingabefingerabdrücke, Modellparameter, Schwellen, Versionsangaben, Stereo-Gegenprobe), keine Originaldatei-Kopien. Bei Streit gilt das durch Manifest verifizierte Original.
- Vollständige 840 Paarwert-Zeilen, Kreuzprüfungsdetails und weitere Logs bleiben im externen Masterarchiv. Keine Modellgewichte oder Bilddaten im Repo.
- Für die Wiederaufnahme können diese Daten zusammen mit probe.py, crosscheck.py und decisions.csv benutzt werden; nicht als neues unabhängiges Testset behandeln.
Keine CI-Workflows oder Rechenjobs eingerichtet. GitHub-Speicherung löst die Modellgewichts-/Laufzeitblockade nicht; hierfür wären gesondert genehmigte Ausführungsumgebungen bzw. bereitgestellte zulässige Modellartefakte nötig.

Nachtrag 2026-12-09: Forschungs-Testläufe im separaten Repo sind laut Owner erlaubt; das CI-Verbot gilt für das produktive Albumist-Repo. Kosten- und Artefaktrechte bleiben zu prüfen. Historischer Ausführungsstand unverändert.
