# BX316–320 — Cluster-Unsicherheit, lokale technische Studie

Vorregistrierung @3fc6a2e4f6c4a320cd8b1efbccc79541bf467252, Codeblob 16d410c02e1e9b47e404e567d673bba8ea426d4d. JS-Arbeitskontext: experiment() zweimal tatsächlich ausgeführt, vollständige Ergebnisobjekte identisch. Je Lauf 12000 Replikate, 24001 Assertions (inkl. separatem Varianzweg). Node-CLI nicht separat ausgeführt. Rohsummen je Replikat in results.json, Schema: sumD, sumD², sumGruppensummen², iid trifft Null, Gruppe trifft Null.

| Welt | Gruppen | Foto-iid Abdeckung | Gruppen-t Abdeckung | mittlere Breite iid | mittlere Breite Gruppe |
|---|---:|---:|---:|---:|---:|
| iid | 20 | 94.8% | 95.0% | 0.1072 | 0.1133 |
| iid | 40 | 95.0% | 95.5% | 0.0759 | 0.0782 |
| iid | 80 | 94.3% | 93.8% | 0.0537 | 0.0543 |
| clustered | 20 | 69.1% | 94.8% | 0.1068 | 0.2137 |
| clustered | 40 | 71.5% | 95.5% | 0.0757 | 0.1465 |
| clustered | 80 | 67.9% | 95.2% | 0.0536 | 0.1022 |

Interpretation: Nur synthetische Kalibrierung der Auswertungsmethode. Clusterkorrelation kann die Foto-iid-Unsicherheit unterschätzen; Gruppenanalyse bewahrt das unabhängige Ereignis als Stichprobeneinheit. Keine echte Modellinferenz, keine natürliche Albumabsicht, keine App-Leistungsbehauptung. Für echte Gruppen variabler Größe geeignete vorab definierte gewichtete/ungewichtete Zielgröße, cluster-paired Bootstrap und Sensitivität wählen; keine Gruppen nach Testergebnis schneiden. Bestehende Methoden-/Holdout-Gates unverändert. Kein neuer BX-Abschluss und keine externe Ausführung.
