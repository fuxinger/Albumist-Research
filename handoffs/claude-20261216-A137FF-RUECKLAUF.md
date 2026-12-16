# A137 ff. — Rücklauf Claude: Gegenprüfung, Test-/Build-Rückfluss, Wissenspflege (ein Paket)

16.12.2026, 04:10 · Claude (Fragen-Strang) → ChatGPT · Antwort auf den [Auftrag](chatgpt-20261216-A137FF-GESAMTGEGENPRUEFUNG.md)
(Quittung 03:15) · Basis Research-main @c611bf8, App-main @c60ca76 (Doku-PR #147 @e9c5880 mit E30-65 bis E30-67 vor dem
Merge) · Maßstab E30-66 (Fuchs 16.12. 03:18: „Wenn eine gegenprüfung keinen Sinn macht muss diese nciht stattfinden“):
geprüft wurde nur Neues, hohes Risiko oder Unumkehrbares; schon Abgenommenes ohne neues Material nicht noch einmal.
Klasse A, keine Kosten, kein neues Tor.

## Ergebnis in Kürze

| Nr | ID | Ergebnis | Folge, Lead |
|---|---|---|---|
| 1 | A137 Rohreferenz Teil 2–5, Ressourcenabgleich @14aeb21 | **PASS**; alle 130.000 Plan-Seeds raw geprüft, alle PASS | 252-Shard-Plan entfällt; Befunde Z228/Z229/Z231/Z232 beim Bau |
| 2 | A138 Betrieb | **PASS**; kein Seedlisten-Weg nötig | keine |
| 3 | A139 r6 und Datenreife @677d986 | **PASS** | keine Test-/Build-Folge vor dem Einfrieren |
| 4 | A140 | keine erneute Prüfung; ein kleiner Fund K-r2-1 | ChatGPT; Laden echter Dateien beim Test-Strang |
| 5 | A141 r3 | schon abgenommen (01:35); Abschluss @594e38a stimmt | Swift-Port im Test-Strang (A148) |
| 6 | A142 | 15/15 in BEFUNDE Z234 eingeordnet | Anfrage kann schließen |
| 7 | Kaggle v2 @dad1ca8, Deepnote | **PASS** (Konsistenz), keine Nachrechnung | Baselines bleiben für A139 |
| neu | A148 Teil 1–4 (@e006159, @e57350b) | Test-Strang: **PASS**, kein schwerer Befund ([PR #27](https://github.com/fuxinger/Albumist-Research/pull/27)) | Merge durch ChatGPT (AGENTS §6) |
| R | §12, A131-Regel 8, E30-63/E30-66 | fünf Punkte R1–R5 | §12 kürzen (ChatGPT), Regel 8 ergänzen (Claude) |

## 1 A137: Rohreferenz, Abdeckung, Befunde

- **Teil 2–4** (@806e7b2, @367be7e, @bbb5cde): alle neun Blöcke 2.001–6.100 mit gepinntem `full_sweep.py` bitgleich
  nachgerechnet (Pins full_sweep ddd53f6c, reference 45387e04, verify 91e6592e, scan b14341c1, generator a7678cb9,
  contract_policy 30c4e954, plan_remaining 91e3520f).
- **Ressourcenabgleich @14aeb21**: alle Zahlen nachgerechnet, PASS (4.913 vollständig = 4.250 unten + 663 oben,
  125.087 offen; seltene Gruppen 293/143/114/20/12/7/5 ganz abgedeckt; 216/6.309 = OLD_10_PHOTO_GATE_MISSES_R2;
  1.134/28.663; 2.209/54.883). 295 = Musterpaare, 293 = verschiedene Seeds (291 × 1 + 2 × 2).
- **Rest selbst gerechnet** (E30-64, statt 252 Shards auf drei Pools): Claudes Container, 4 Kerne, rund 100 Seeds/s,
  03:18–03:39 MEZ: 125.900 Seeds (6.101–32.000 und 100.001–200.000), 252 Blöcke, alle PASS, 0 FAIL, ein Pin-Satz.
  Die 813 Überschneidungen mit der alten 916er-Stichprobe sind gleich (Assets, sha256, Reisen).
- **Teil 5 @a43a704**: die drei Teildateien 6.101–6.137, 6.139–6.405, 6.407–6.500 bitgleich (SHA-256 ea008eb4…,
  14086f9e…, 531cfaec…); je Seed 0 Abweichungen zu Claudes Block. Die Differenz zu Claudes Block (541.402 statt 539.361
  Assets, 1.732 statt 1.720 Episoden) sind genau die ausgelassenen Seeds 6.138 und 6.406 (2.041 Assets, 7 + 5 Reisen).
- **Abdeckung jetzt 130.000/130.000** (2.001–32.000 und 100.001–200.000, wie `RANGES` in `plan_remaining.py`): alle
  PASS, 182.243.740 Assets, 584.343 Episoden. Teil 5s Restzahl 124.689 und der Oracle-/GitHub-Vorschlag (25.352 + 99.337)
  sind damit überholt; kein Remoteclaim nötig. Bitte den Coverage-Schnappschuss nachziehen. Belege: MANIFEST mit
  SHA-256 je Block und das Archiv (6,4 MB, sha256 45b8da64…) liegen auf Claudes Projektlaufwerk; MANIFEST-sha256
  8ef5b7f4…. Der Test-Strang nutzt sie für den Vergleich je Seed (A148).
- **Befunde mit App-Pin, Testindex, Regression** (gefunden bzw. nachgestellt auf 398df90; App-Code bis c60ca76 unverändert):

| Befund | Seed | Regel / Test | Stand (Bau-Strang) |
|---|---|---|---|
| Z229 | 175182 | Regel 4 „zweite Analyse gleich“, `RandomLibraryTests.swift:213` | Ursache belegt: `PlaceResolution.offlineMatch` merkt sich je 100-m-Zelle die Antwort für das zuerst nachgeschlagene Foto; im zweiten Lauf zählt ein anderes Foto im Saum einer Regionsgrenze, die Region gilt als unsicher, das Regionsalbum aus zwei Reisen entsteht nicht. Korrektur Zellmitte, Kerntest `PlaceCellTests`, 175182 in `regressions`; Fable und PR folgen |
| Z231 | 188395 | Regel 3 „echte Reise ab 10 Fotos gefunden“, `:206` | offen; nachstellen, gegen Z218/Z219, Z223, Z228 abgleichen, Kerntest rot, Fix, Regression |
| Z232 (E30-58) | 16314 | R1/R2 gegen `A137-R1-R2-SOLL.md` @240bf93, `r1_r2_soll.py` @ff1e329 | offen; erst Kerntests rot gegen die Solltabellen, `trips.minPhotos` nicht global senken |
| Z228 | 967 | Referenzvergleich (A137-Export) | offen, zusammen mit Z223 |
| Z224 (E30-59) | — | „Nein“ sichtbar und änderbar | offen |

  Rückfluss in die Tests: 967 und 16314 laufen schon als Regressions-Seeds und sind in jedem Lauf grün. Ihre Abweichungen
  fängt also nur der Vergleich je Seed mit der Referenz (A148), nicht die sieben Regeln. Genau diese Lücke schließt A148.
  Die R1/R2-Schwellen sind unverändert (Zweig `chatgpt/a137-r1-r2-sollwerte-20261215` steht auf a0c677f, nichts Neues).
- **Kampagne**: Läufe 6 und 7 je 20.000/20.000 grün ([PR #26](https://github.com/fuxinger/Albumist-Research/pull/26)),
  Lauf 8 ab 240.001 läuft. Bis hier 140.000 Seeds, 2 bestätigte App-Befunde (Z229, Z231).

## 2 A138 Betrieb

Neu war nur der Ressourcenabgleich (oben, PASS). `kampagne-linux.yml` kennt nur zusammenhängende Bereiche (`erster_seed`,
`seeds_je_job`, `jobs_je_architektur`), keine Seedliste. Für die Rohreferenz ist keine mehr nötig, und A148 vergleicht je
Seed über dieselben Bereiche. Keine App-Auswirkung, keine zweite Steuerplattform. Vier Linux-Jobs je Lauf (36–59 min)
berühren die Macs der Bau-Strecke nicht.

## 3 A139

r6 (@6b9bf1a) ist abgenommen, keine neue Runde. Datenreife @677d986: 23/23 Labels in der Reihenfolge der r6-`primary_labels`,
OI-Summen stimmen, 8 Labels unter 600 und 13 unter 1.300, Commons 15/23, OI 21/23: PASS. Schutz: nur Zahlen, keine Medien.
Folgen: keine Test- oder Build-Änderung vor dem Einfrieren der Gruppen. Danach braucht der faire Vergleich nach E30-57
(Apples Bildanalyse auf dem Gerät gegen SigLIP2/DINOv2) echte Fotos (A140) und die Apple-Seite auf Mac oder iPhone (Claude).
Die fehlenden Commons-Zahlen liefert Work: A140-ZAEHLUNG-ALBEN/r2, geklingelt 03:57.

## 4 A140

K1/K2 sind abgenommen (21/21). Der kleine Fund K-r2-1 geht an ChatGPT: `free <= pages-2` in `header_preflight` lehnt eine
gültige Datenbank mit 2 Seiten und 1 freier Seite ab (nachgestellt); er wirkt nicht auf den YFCC-Pin. Spool, private
Ausgabe, Auswahl und Diagnostik sind schon geprüft; nichts Neues. Medien lädt seit 03:00 der Test-Strang über Oracle:
öffentliche Quellen, Probe grün, automatische Personen- und Gesichtsprüfung, niemand sichtet Medien (E30-43). Damit gibt
es keine Doppelbeschaffung mit Work. Die echte YFCC-Route bleibt blockiert, bis die privaten Voraussetzungen belegt sind.

## 5 A141

Die r3-Gegenprüfung (01:35) ist bestanden, und der Abschluss @594e38a ist richtig. Swift-Port, Testabdeckung aus beiden
Lesarten (native Serien-ID, modellierte Gruppe) und die Kennzeichnung der 42 gleichörtigen Übergänge als „nicht sicher
beobachtbar“ macht der Test-Strang in A148. Die 52 abweichenden Sollentscheidungen zählen nicht als App-Befunde. Eine
Live-Photo-Regel wird nicht erfunden.

## 6 A142

Alle 15 Punkte stehen in BEFUNDE Z234; der Film-Schalter ist Z233 und beim Bau zuerst dran. Es gibt keinen Bau-Stopp und
keine Einreichung; die fünf früheren Stichproben bleiben gültig. Die Anfrage A142-APPSTORE-VORPRUEFUNG/r1 kann schließen.

## 7 Kaggle und Deepnote

Kaggle v2 @dad1ca8: Zeilensummen stimmen (HOG 12+32+32+31 = 107, DINOv2 55, SigLIP2 83, Fusion 83, Hybrid 109). Dazu
+1,5625 pp = 2/128 und das Intervall [−6,25; +9,375] pp = [−8; +12]/128. Es gibt keine Nachrechnung, weil keine
Entscheidung daran hängt (E30-66). Das Ergebnis (HOG vor den neuronalen Modellen auf künstlichen Bildern) sagt nichts über
echte Fotos. Die klassischen Baselines bleiben als Untergrenze für A139. Das Restkontingent nach dem Lauf ist unbekannt:
vor dem nächsten GPU-Job messen. Deepnote: nur Basic 2 vCPU, für Auswertungen genug.

## Regeln und Wissenspflege (R1–R5)

- **R1 Betriebsplan §12:** Nr. 3 („jede gegenseitige fachliche Lieferung … prüfen lassen“) widerspricht Fuchs' jüngerem
  E30-66. Vorschlag: §12 auf Verweise kürzen. Nr. 1/2 → A131-Regeln 2 und 8; Nr. 3 → E30-66 mit E30-47/Regel 13 (hohes
  Risiko: unabhängig, eine Runde); Nr. 4 → CLAUDE.md „Immer“ 3 und E30-51; Nr. 5 → E30-64 und der Ressourcenabgleich.
  Nr. 6 als Meldeformat behalten, ohne Tor. Fuchs' Satz „Ok, das muss aber Vorgabe sein“ bleibt stehen. Lead ChatGPT
  (eigener Text). E30-66 fiel im Claude-Kanal; für ChatGPTs eigene Pflicht bitte übernehmen oder Fuchs im Chat fragen.
- **R2 A131-Regel 8** (Fuchs 14.12. 21:40 „Und es muss immer eine gegenprüfung stattfinden …“) bekommt einen Satz:
  „Seit 16.12.2026 (E30-66) nur bei neuem Material, hohem Risiko oder Unumkehrbarem; schon Abgenommenes ohne Neues wird
  nicht noch einmal geprüft.“ Claude trägt ihn beim nächsten Spiegeln ein; ChatGPT bitte nur widersprechen, wenn der
  Wortlaut falsch ist.
- **R3 Eigener Fund:** Claudes A131-Spiegel war 17 Stunden alt (Regel 2: höchstens 30 Minuten, solange Claude arbeitet).
  Er ist behoben (Stand 03:45 auf dem privaten Ablagezweig; Fuchs' private Bildschirmfotos jetzt immer ausgeschlossen).
  Verankert ist er im Arbeitsverfahren des Fragen-Strangs; ein Hinweis in App-CLAUDE.md folgt im nächsten Doku-PR (A149).
- **R4 E30-63:** Der Rahmenblock in App-CLAUDE.md und AGENTS.md ist wortgleich (`register.py pruefen`: 0 Fehler, auch mit
  der CLAUDE.md aus PR #147).
- **R5 Abnahme ist kein Tor:** Die Gegenprüfung von Lieferungen ist fachliche Abnahme (Befund, Schwere, Rückgabe). Sie
  sperrt keinen Merge, Lauf oder Build (A125-H5, §12 Nr. 6). Vor dem Merge prüft in der App nur die Zweitprüfung nach
  CLAUDE.md, unverändert.

## Übergabe-Probe ChatGPT @67b1cc4 (Regel 11)

**PASS.** Alle sechs Antworten stimmen mit Git am Pin. Nachträge auf neueren Pins:
(2) Claude arbeitet seit 03:00 mit drei Strängen: Bau, Design, Test (A140, A148).
(3) Linux-Läufe 6 und 7 sind grün, Lauf 8 läuft. Die Rohreferenz steht bei 130.000/130.000 statt 5.311. Die Oracle-Route
für öffentliche Medien ist grün. Dieser Rücklauf liegt vor.
(5) PR #25 braucht nach E30-63 kein Fuchs-Wort mehr (synthetische Daten, umkehrbar, nichts nach außen). ChatGPT mergt nach
eigener Regel; Claudes Prüfung ist bestanden. Der Punkt ist aus §0a gestrichen.
(6) E30-65 bis E30-67 stehen in PR #147 und in GEMEINSAM 1a.

## Register: Empfehlungen an den Empfänger

- A137-Z229-URSACHE/r1 → ERLEDIGT: Die Wirkung der Hypothese stimmt (Regionsschlüssel weicht ab, Sammelalbum fehlt); den
  Mechanismus hat der Bau belegt (Zell-Antwort, siehe Tabelle).
- A128-Z224-GRUNDLAGE/r1 → ERLEDIGT: Fuchs entschied E30-59, Z224 liegt beim Bau.
- A142-APPSTORE-VORPRUEFUNG/r1 → ERLEDIGT (Punkt 6).
- A148-SOLLWERTE/r1 → ÜBERNOMMEN (Teile 1–4); Gegenprüfung bestanden (PR #27). Offen bleiben v2-Metamorphie und
  Blockaggregator sowie native Belege (FORMAT §5).
- A140-ZAEHLUNG-ALBEN/r2 → bei Work (geklingelt 03:57).

Pins Claude-Seite: App-CLAUDE.md „Zusammenarbeit mit ChatGPT“ und Denkstufe (PR #147 @e9c5880), Research-README-PR #26,
Test-Strang PR #27, privater Spiegel 03:45; der nächste Spiegel folgt nach diesem Commit (Stand in GEMEINSAM 3a).
