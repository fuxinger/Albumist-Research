# A139 Blindprüfung Protokoll r2

Anfrage A139-MODELLE-1-0/r1, Rücklieferung r2. Von Claude (Fragen-Strang) unverändert aus dem Bericht des blinden Prüfers übernommen, 15.12.2026; Claude hat S-1, S-2 und S-3 am Text und am App-Code nachgeprüft (zutreffend).

- Prüfer: Claude Opus 5.5 (claude-opus-5-5), frischer Unter-Agent, Denkstufe max, blind (Anfrage nur Zeilen 1–68 gelesen;
  keine frühere Prüfung, nicht r1, nicht die Master-Prüfung @11f481a)
- Geprüfter Commit: cfce0d6 (Albumist-Research, Zweig chatgpt/a139-protokoll-r2-20261215); App-Code am Pin 9d9197d
  (Taxonomie-Blob 702a01d = `ContentClassifiers.swift`, geprüft)
- Start: 2026-12-15 17:05 UTC, Ende 17:19 UTC
- Dauer: rund 15 Minuten, eine Runde (Grenze 30 Minuten eingehalten)
- Ungeprüft: siehe Abschnitt „Ungeprüft“ am Ende

## Ergebnis in einem Satz

Sechs schwere Punkte (S-1 bis S-6, S-6 bedingt): Zwei Entscheidungsregeln (S-1, S-2) machen einen Sieg eines wirklich
besseren Modells praktisch unmöglich; die Label-Auswahl (S-3), der fehlende Apple-Arm mit gleichem Kopf (S-4), das fehlende
Tor für sensible Dokumente (S-5) und die offene Modellwahl bei der Bildersuche (S-6) können ein falsches Modell gewinnen
lassen. Alle Rechnungen im Text stimmen. Keine Lizenz- oder Kostenverletzung gefunden.

## Schwere Befunde

### S-1 (schwer) Beobachtete FPR-Pflicht je Label macht einen T1-Sieg fast unmöglich, auch für ein besseres Modell
- Stelle: Protokoll §4 Absatz 1 („Kandidaten wählen … Schwelle mit maximalem Recall unter FPR <= beobachteter A1-FPR“)
  und Absatz 2 („beobachtete Kandidaten-FPR <= A1 pro Label/T2“); contract.json `observed_fpr_candidate_le_apple_a1`.
- Beleg: Die Kandidaten-Schwelle wird auf der Entwicklung auf DIESELBE FPR wie A1 gelegt. Auf dem Test ist dann je Label
  ungefähr ein Münzwurf, ob der Kandidat beobachtet <= A1 liegt; T1 verlangt das für alle 18 Labels. Rechnung
  (Fehlalarme, die nur ein Arm hat, als Poisson; eigene Rechnung des Prüfers, Skript nicht eingecheckt):

  | erwartete Fehlalarme je Label (nur Apple) | Kandidat gleich gut: alle 18 bestehen | Kandidat 20 % besser | 50 % besser |
  |---|---|---|---|
  | 0,1 | 20 % | 27 % | 44 % |
  | 0,5 | 0,4 % | 1,2 % | 6 % |
  | 1 | 0,05 % | 0,3 % | 3 % |
  | 5 | 0,003 % | 0,14 % | 8 % |

- Fall: Kandidat mit +15 pp Recall und genau gleicher wahrer FPR wie Apple scheitert fast sicher, weil bei irgendeinem
  Label zufällig ein Fehlalarm mehr fällt. Ergebnis „bleibt bei Apple“, obwohl das Modell klar besser ist. Bei T2 (ein
  Tor) ist es nur ein Münzwurf (rund 55 %), halbiert aber die Trefferquote ebenso.
- Vorschlag: beobachtete FPR-Pflicht nur für eine Sammelgröße (z. B. falsche Fotos je 50.000 über alle Album-Labels);
  je Label nur die Nicht-Unterlegenheits-Grenze. Kandidaten-Schwelle auf der Entwicklung vorab fest strenger wählen
  (z. B. Ziel 0,8 × A1-FPR). Vor dem Einfrieren die ganze Entscheidungsregel mit synthetischen Armen durchspielen
  (einer wirklich besser, einer gleich, einer schlechter) und Trefferquote und Fehlentscheidungsrate berichten.

### S-2 (schwer) Die FPR-Grenze prüft b/n statt der Differenz; bei Apple-FPR über 0,1 % ist sie nie zu bestehen
- Stelle: §4 „Konfidenz …“: „Konservative obere Grenze mindestens die exakte einseitige Clopper-Pearson-Obergrenze für
  b/n … für Entscheidung max(diese, korrigierte Bootstrap-Obergrenze)“.
- Beleg: b = Fehlalarme nur des Kandidaten. Die Grenze von b/n ist immer >= b/n. Ein anderes Modell macht andere Fehler,
  b/n ist dann etwa seine eigene FPR. Liegt Apples FPR am Arbeitspunkt über 0,1 % (bei T2 sehr wahrscheinlich, bei
  harten Negativen auch bei T1), wird der Kandidat dorthin eingestellt, und das Tor ist rot, egal wie groß n ist.
  Rechnung (Clopper-Pearson einseitig, K = 18): n = 10.000, b = 30 → 0,49 %; b = 10 → 0,22 %; selbst bei einer
  eigenen Kandidaten-FPR von nur 0,05 % braucht es rund 28.000 bekannte Negative je Label, bei 0,08 % rund 190.000.
- Fall: n = 10.000 Negative, Apple FPR 0,5 % (50 Fehlalarme), Kandidat FPR 0,3 % (30 andere): netto 0,2 pp BESSER,
  b/n = 0,3 % > 0,1 % → rot. Der Text nennt die Grenze „FPR-Differenz (Kandidat minus Apple)“, gerechnet wird etwas
  anderes.
- Vorschlag: Nicht-Unterlegenheit der gepaarten Differenz (b−c)/n mit einem Verfahren, das bei 0 Diskordanzen nicht
  entartet (Tango-Score-Intervall für gepaarte Anteile oder exaktes unbedingtes Intervall). Die Mindestzahl Negative
  weiter aus dem Fall b = c = 0 ableiten.

### S-3 (schwer) Drei der 18 primären Labels macht die App nie zu Themenalben; reisetypische Album-Themen fehlen
- Stelle: §1 „Taxonomie“, Liste „Primär“; contract.json `primary_labels`.
- Beleg (App 9d9197d): `Sources/AlbumistCore/Proposals/ProposalEngine.swift`, `incidentalThemes` enthält `home.furniture`,
  `home.garden`, `food.drink`: diese werden nie Themenalben (nur Suche). Dagegen können `nature.sunset`,
  `misc.architecture`, `misc.landmark`, `misc.art`, `animal.wildlife`, `vehicle.motorcycle`, `work.construction`,
  `home.renovation` Alben werden, stehen aber ohne Begründung unter „keine konfirmatorische Aussage“ (die Begründung
  „Personen“ trifft nur auf sport.*, misc.event, misc.clothing, food.restaurant zu). Nachgerechnet mit Skript gegen den Blob.
- Fall: Kandidat gewinnt +6 pp Makro-Recall, getragen von +30 pp bei Möbeln, Garten und Getränken, und verliert bei
  jedem echten Album-Label bis knapp 5 pp (die Regel erlaubt das). Ergebnis: Ausnahme-Entwurf für ein Modell, das die
  Themenalben schlechter macht.
- Vorschlag: primäre Labels = alle Blätter, die Themenalben werden können und personenfrei messbar sind (u. a.
  Sonnenuntergang, Architektur, Sehenswürdigkeit, Kunst, Wildtiere); Such-Labels als eigene, nachrangige Aufgabe.
  Den A1-Arbeitspunkt im Protokoll selbst festschreiben (siehe M-1).

### S-4 (schwer) Es fehlt der stärkste faire Apple-Arm: Apples Merkmale mit demselben gelernten Kopf
- Stelle: §2 Tabelle; Absatz „B1/B2 … C1/C2/D … A2: … begrenzte monotone Kalibrierung“.
- Beleg: C1/C2/D bekommen einen auf der Entwicklung trainierten L2-Kopf, Apple nur eine Schwelle auf den alten
  Rohsignalen (A2). Apple liefert ohne Modellgewichte (a) alle rund 1.300 Label-Werte von `ClassifyImageRequest`
  (in der App schon berechnet, `VisionAnalyzer.swift` Z. 336) und (b) den Bild-Fingerabdruck
  (`GenerateImageFeaturePrintRequest`). Mit demselben L2-Kopf ist das der faire Gegner von „DINOv2 + Kopf“.
- Fall: DINOv2 + Kopf schlägt A1/A2 um 8 pp; „Vision-Werte + gleicher Kopf“ hätte dieselben 8 pp gebracht. Das
  Protokoll liefert einen Ausnahme-Entwurf für ein fremdes Modell (Lizenz, 22–86 MB), obwohl Apple mit einem winzigen
  Kopf reicht.
- Vorschlag: Arme A2-K (L2-Kopf auf dem vollen Vision-Labelvektor) und A2-F (L2-Kopf auf Vision-FeaturePrint), gleiche
  Gruppen, gleiche CV, gleiche Tie-Break-Regel. „Eigenes Modell klar besser“ nur, wenn es auch A2-K und A2-F schlägt.
  Gewinnt A2-K/A2-F gegen A1, heißt das „bleibt bei Apple, neue Regel“, keine Ausnahme.

### S-5 (schwer) T2 hat kein Tor für sensible Dokumente (Bankkarte, Ausweis), um die es der App geht
- Stelle: §1 T2; §4 „T2 Dokument-Untertypen separat, keine wesentliche Verschlechterung verborgen“ (ohne Zahl);
  §3 „personenbezogene Dokumente trotz Lizenz ausschließen“.
- Beleg: `PreviewPicker.swift` (Kopf von `PreviewRank`): Die Dokument-Erkennung hält Bankkarten und Ausweise aus Vorschau,
  Titelbild und Film (Build 36: Bankkarte mit lesbarer Nummer in der Vorschau). Ein übersehenes Dokument wird womöglich
  gezeigt. T2 hat nur ein Gesamt-Tor; Untertypen ohne Zahl, und Karten/Ausweise fehlen wegen Personendaten vermutlich
  ganz im Datensatz.
- Fall: Kandidat gewinnt T2 mit +8 pp auf Belegen und Formularen, erkennt Karten aber schlechter als Apples `isUtility`.
  Niemand misst es; trotzdem Ausnahme-Entwurf.
- Vorschlag: Pflicht-Stratum „Karte/Ausweis-artig“ aus gemeinfreien Musterkarten oder synthetischen Attrappen ohne echte
  Daten, je Untertyp eine Zahl (z. B. untere Grenze Recall-Differenz >= −2 pp). Fehlt das Stratum, darf ein T2-Sieg Apples
  Erkennung nur ergänzen (ODER), nie ersetzen; die ODER-Variante „A1 oder Kandidat“ als eigenen Arm messen.

### S-6 (schwer, bedingt) Die Suche nach Bildern und harten Negativen darf ein verglichenes Modell benutzen
- Stelle: §3 „Maschinenlabels nur Kandidatensuche“; Nachtrag Fuchs Punkt 1 (schwierige Gegenbeispiele, „ähnlich
  aussehend“); „Keine manuelle Bildsichtung“.
- Beleg: Das Protokoll verbietet nur, Etiketten aus Vorhersagen zu bilden, nicht die Auswahl. Ohne Sichtung von Hand
  werden Positive und „ähnlich aussehende“ Negative bei 100.000 Bildern fast sicher mit einem Bild-Text- oder
  Einbettungsmodell gesucht. Ist das SigLIP/CLIP/DINO (oder Apple), sind die Positiven für genau dieses Modell leicht
  und die harten Negativen für genau dieses Modell schwer.
- Fall: A140 sucht Hunde-Bilder per SigLIP-Ähnlichkeit; B1 findet „seine“ Positiven leichter und gewinnt T1 um 6 pp,
  ohne auf echten Mediatheken besser zu sein.
- Vorschlag: Für Suche und Hard-Negative-Mining kein verglichenes Modell und keines derselben Familie; Suchmodell und
  Suchweg je Bild im Manifest; Ergebnisse getrennt je Suchweg berichten. Bei Open-Images-Negativen beachten, dass sie
  meist aus Vorschlägen eines Google-Klassifikators stammen (siehe M-3).

## Mittlere Befunde

### M-1 (mittel) Der A1-Arbeitspunkt für Themenalben steht nicht im Protokoll
- Stelle: §1 T1 („Claude pinnt exakte App-Adapter- und Downstream-Regel“).
- Beleg (9d9197d): Themenalbum nur bei `Reliability >= .likely` (`OrganizationSettings.swift` Z. 156), das heißt
  Rohwert >= 0,8 auf einem zugeordneten Vision-Label (`ContentClassifiers.swift` Z. 312); dazu nur Blätter
  (`leafCategoriesOnly`), keine Bildschirmfotos, mindestens 5 Tage, mindestens max(15, 2,5 ‰) Fotos, höchstens 8 Themen
  (`ProposalEngine.swift` ab Z. 1046). Die 0,35 und 0,55 spielen für Alben keine Rolle.
- Vorschlag: genau diese Regel als A1 ins Protokoll und in contract.json; Album-Ebene (welche Themen entstehen) als
  Zusatzauswertung.

### M-2 (mittel) T2 im Protokoll entspricht nicht dem App-Ablauf (OCR, Bildschirmfotos, Folgen eines Fehlalarms)
- Stelle: §1 T2 („identische erlaubte OCR-/Barcode-/Metadaten-Signale im Downstream für alle“).
- Beleg: In der App wird Text nur gelesen, wenn das Bild schon als Dokument gilt (`needsTextRecognition`,
  `AnalysisContracts.swift` Z. 265–268). Ein Foto, das als Dokument gilt und dessen Text nichts erklärt, wird
  `.sensitive` und nie gezeigt (`PreviewRank`). Bildschirmfotos erkennt die App an PhotoKit-Metadaten
  (`MediaAsset.isScreenshotLike`), nicht am Bild. A1 für T2 ist: `isUtility == true` oder ein Label aus `documentLabels`
  mit Rohwert >= 0,5 (`looksLikeDocument` setzt VisionAnalyzer nie).
- Fall: Ein Kandidat mit mehr Fehlalarmen bei Landschaftsfotos mit Schildern versteckt diese Fotos aus Titelbild und
  Film; das Protokoll zählt das nur als „FPR“, nicht als verlorene Titelbilder.
- Vorschlag: je Arm die App-Folge nachrechnen (eigene OCR-Auslösung, `PreviewRank` photo/document/sensitive);
  Bildschirmfotos aus der Bild-Wahrheit von T2 nehmen oder für alle gleich per Metadaten behandeln.

### M-3 (mittel) „Bekannte Negative“ sind praktisch nur harte, maschinell vorgeschlagene Negative
- Stelle: §3 („Fehlendes Label unbekannt, nie negatives Label“, Open Images Confidence 0, keine Sichtung von Hand), §4.
- Beleg: Ohne Sichtung kommen bekannte Negative fast nur aus menschlich verneinten Open-Images-Labels. Laut Open-Images-
  Aufsatz (Kuznetsova u. a., arXiv 1811.00982, Abschn. 2.3) sind das geprüfte Vorschläge eines Klassifikators
  (Validierung/Test: Google-Klassifikator, Vorschläge nur ab Wert 0,5; Training: Stichprobe über Wert-Perzentile); andere
  Labels sind „unknown“. Die Negativen sind also schwer und nicht repräsentativ. Die 0,1-pp-Grenze und die Präzision je
  Prävalenz in §4 setzen aber repräsentative Negative voraus. (Die Download-Seite selbst sagt dazu nichts.)
- Fall: Apples FPR auf diesen Negativen liegt z. B. bei 2 %; dann gilt S-2 erst recht, und die „49 falschen Fotos je
  50.000“ haben mit dem gemessenen Wert nichts zu tun.
- Vorschlag: zwei Negativ-Pools mit eigener Zählung (repräsentativ / hart), Tore nur auf dem repräsentativen; je Quelle
  berichten; vor dem Einfrieren zählen, wie viele bekannte Negative je Label es wirklich gibt.

### M-4 (mittel) Bonferroni auch über Bedingungen, die alle erfüllt sein müssen, kostet unnötig Fallzahl
- Stelle: §4 „simultane Bonferroni-Grenzen … inkl. aller Kandidaten/Referenzen, Label, Aufgaben und … Haupt-/Temporal-/
  Robustheitsvergleiche“.
- Beleg: Müssen alle Bedingungen gleichzeitig grün sein (alle Labels, alle Referenzen, Haupt- UND Zeit- UND 256-Teil),
  hält jede einzelne bei vollem Alpha die Fehlentscheidungsrate ein (Schnitt-Vereinigungs-Test, Berger 1982). Korrigieren
  muss man nur über das „oder“: welcher Kandidat. Mit K ≈ 945 (5 Kandidaten × 3 Referenzen × 21 Endpunkte × 3 Teile)
  braucht der Null-Fehler-Fall 9.842 bekannte Negative je Label und Teil, mit K = 5 nur 4.786 (nachgerechnet mit
  `zeroEventMinimum`).
- Vorschlag: Bonferroni nur über die Kandidaten (und über Aufgaben, falls Fuchs Fehlentscheidungen über beide Aufgaben
  zusammen begrenzen will); die Und-Bedingungen je mit vollem Alpha.

### M-5 (mittel) Der zeitliche Prüfteil ist an Apples neuestes Modell gebunden und damit kaum füllbar
- Stelle: §3 „Temporalteil … nach jüngstem dokumentiertem Stand/Proxy aller verglichenen Arme“; §4 „Falls … keine
  zeitliche Bestätigung … kein unbeschränkter Sieger“.
- Beleg: Jüngster Stand ist das iOS-27-Modell (Herbst 2026): nur Bilder, die danach aufgenommen und erstmals
  veröffentlicht wurden, also wenige Monate. Dass Apple Testbilder gesehen hat, begünstigt nur Apple, also nur die
  vorsichtige Seite; für einen falschen Kandidaten-Sieg zählt nur, ob die Kandidaten sie gesehen haben.
- Fall: 20.000 zeitlich gesperrte Bilder mit je Label tausenden bekannten Negativen nach Sept. 2026 gibt es nicht; jeder
  Sieg bleibt „beschränkt“, und es ist offen, ob „beschränkt“ einen Ausnahme-Entwurf erlaubt.
- Vorschlag: Stichtag = jüngster Stand der Kandidaten-Arme (z. B. DINOv3, SigLIP2); Apple-Kontamination nur als Grenze
  berichten. Festschreiben: ohne bestandenen zeitlichen Teil kein Ausnahme-Entwurf, nur „unentschieden“.

### M-6 (mittel) A3 läuft auf den Macs der Bau-Strecke vermutlich gar nicht; die Folge für die Entscheidung ist offen
- Stelle: §2 A3; §4 „Falls A3 nicht verfügbar … kein unbeschränkter Sieger“; §7 Ergebnisarten.
- Beleg: WWDC26-Sitzung 241 bestätigt Bildanhänge im lokalen Modell (Quelle unten). Die Mac-Läufer von GitHub sind
  virtuelle Maschinen; laut Entwicklerforum lässt sich Apple Intelligence in einer macOS-VM nicht einschalten
  (`.deviceNotEligible`), der Simulator nutzt das Modell des Macs. A3 ist zudem keine App-Funktion von 1.0.
- Fall: A3 nicht messbar → nach §4 nie ein unbeschränkter Sieger → die Studie kann trotz Aufwand nur „unentschieden“
  oder „beschränkt“ liefern.
- Vorschlag: vorab entscheiden, ob A3 für 1.0 blockiert. Empfehlung: A3 nur erkundend; Entscheidung gegen A1, A2, A2-K,
  A2-F. Den Mac-Kurzbeweis zuerst nur auf `.availability` laufen lassen (wenige Minuten).

### M-7 (mittel) Schwellenwahl am Extremwert: ein falsch etikettiertes Negativ bestimmt die Kandidaten-Schwelle
- Stelle: §4 „Wenn A1 FPR=0: keine Entwicklungs-FP zulassen, ggf. alles ablehnen“.
- Beleg: Bei A1-Rohwert >= 0,8 hat A1 auf der Entwicklung oft 0 Fehlalarme. Dann liegt die Kandidaten-Schwelle über dem
  höchsten Negativ-Wert. Ohne Sichtung von Hand ist dieses Negativ oft ein Etikettfehler (z. B. ein Hund im Hintergrund).
  A1 hat keine gelernte Schwelle und ist davon nicht betroffen.
- Fall: Ein einziges falsch verneintes Hundebild drückt den Hunde-Recall des Kandidaten um 20 pp.
- Vorschlag: vorab feste, robuste Regel (z. B. Schwelle aus dem Mittel der k höchsten Negativ-Werte, plus
  Empfindlichkeitsrechnung ohne das höchste Negativ); Etikett-Rauschen je Quelle schätzen (Übereinstimmung zweier Quellen).

### M-8 (mittel) Qualität auf dem iPhone wird nie geprüft, nur Zeit und Energie
- Stelle: §5 Schritt 2 (Mac gegen Simulator, 99 %), §6 (iPhone nur Gerätetore).
- Beleg: Mac-Läufer und Simulator rechnen auf derselben Mac-CPU; die 99-%-Übereinstimmung sagt nichts über das iPhone
  (Neural Engine, FP16, INT8). Das gilt für Apple und für die Kandidaten.
- Vorschlag: im iPhone-Schritt (§6) zusätzlich je Arm rund 1.000 öffentliche Entwicklungsbilder offline rechnen und
  >= 99 % gleiche Entscheidungen wie auf dem Mac verlangen; tatsächliche Vorschaugrößen auf dem iPhone mitmessen.

### M-9 (mittel) Die Entscheidung gilt nur für Fotos ohne Menschen, die App entscheidet über alle
- Stelle: §1 („keine Aussage über ausgeschlossene Personenmotive“), §3 Personen- und Gesichtsfilter.
- Beleg: Der Ausschluss ist für das öffentliche Repo richtig, aber ein ausgetauschtes Modell klassifiziert in der App
  auch Fotos mit Menschen (Essen am Tisch, Boot mit Familie).
- Vorschlag: Ein Ausnahme-Entwurf nennt diese Lücke als Bedingung; vor einer Integration eine Messung mit Personenfotos
  (z. B. privat nach E30-44 mit Fuchs' Freigabe), sonst keine Ausnahme.

### M-10 (mittel) Scheitert Apples Utility-Prüfung auf Mac oder Simulator, gewinnt Apple T2 automatisch
- Stelle: §4 „auf positiven bekannten Labels … Apple-Fehler als Treffer; auf negativen … Apple-Fehler als TN“.
- Beleg: Die App selbst rechnet damit, dass `CalculateImageAestheticsScoresRequest` scheitert (Z200, `utilityCheckFailed`)
  und fragt, ob das auch auf den Simulatoren der UI-Läufe passiert (`VisionAnalyzer.swift` Z. 352–354, Z211). In der App
  heißt ein Fehlschlag „nicht angesehen“ (`PreviewRank.unknown`), im Protokoll „Apple hat recht“.
- Fall: Auf dem Mac-Läufer scheitert die Prüfung bei 15 % der Bilder; diese 15 % zählen für Apple als richtig, kein
  Kandidat kann T2 gewinnen, und A1 ist nicht mehr die App.
- Vorschlag: im Mac-Kurzbeweis die Fehlerquote dieser Anfrage messen; über z. B. 1 % ist T2-A1 in dieser Umgebung nicht
  messbar (kein Vergleich statt Apple-Bonus). Bildfehler getrennt nach Arm und Ursache berichten.

## Kleine Befunde

- K-1 design-checks.mjs enthält nur Funktionen, keine der 15 genannten Prüfungen; `node design-checks.mjs` gibt nichts
  aus. Die „15/15“ im Anfrage-Kopf ist aus dem Commit nicht nachvollziehbar. Die Zahlen selbst stimmen (unten).
- K-2 contract.json ist unvollständig gegenüber dem Text: es fehlen Makro-Recall als T1-Endpunkt, die b/n-Regel,
  K/Alpha, Bootstrap-Zahl und Seeds (139, „A139-r2“), die 256-Grenze (5 pp), die 300 bekannten Negativen, T2-Untertypen,
  die Nebenaufgaben-Schwellen (Titelbild, Serien).
- K-3 A2 heißt im Text „keine geänderte Produktregel“, ist aber eine neue Schwelle; klarstellen, dass ein A2-Sieg
  „bleibt bei Apple, neue Schwelle“ heißt.
- K-4 Titelbild: Albumtitel ist in der App das neueste passende Foto (`PreviewPicker.newest`, `coverCandidates`:
  Favoriten, dann neu; Ästhetik nur als Grenze < 0), nur der Film sortiert nach Ästhetik (`TripPhotos.showingOrder`).
  Frei lizenzierte Präferenz-Etiketten sind selten; die Nebenaufgabe wird wohl ohne Entscheidung bleiben (das Protokoll
  sagt das richtig).
- K-5 Die App wertet auch Standbilder von Videos aus (`VisionAnalyzer.swift` Z. 330); im Protokoll nicht erwähnt.
- K-6 Der Fallback-Weg der App (keine Vorschau → `.highQualityFormat`/`.exact` 512 aus dem lokalen Original) fehlt in M5.
- K-7 „Derselbe Mac“: GitHub-Läufer sind wechselnde VMs; Runner-Image und Hardware je Block ins Manifest, Apple und
  Kandidaten je Bildblock im selben Job.
- K-8 DINOv3-Lizenz: Meta darf die Bedingungen einseitig ändern, bei Kündigung muss das Modell gelöscht werden; für eine
  ausgelieferte App ein Produktrisiko, im Ausnahme-Entwurf zu nennen.

## Nachgerechnet (alles stimmt)

- 50 IDs, 8 Eltern, 42 Blätter, 18 + 24 Blätter, Liste in contract.json gleich der Swift-Liste (Skript gegen Blob 702a01d).
- 2 % von 50.000, Recall 100 %, FPR 5 %: 1.000 TP, 2.450 FP, Präzision 28,99 %; +1 pp = 490, +0,1 pp = 49.
- Null-Fehler-Grenze bei 300 Negativen 0,994 pp; Mindestzahl 2.995 (K = 1), 5.884 (K = 18), 8.367 (K = 216).
- Zeiten 20/50/100/250 ms × 50.000 = 16,7/41,7/83,3/208,3 min; Energie 0,69–2,08 Wh und 1,39–4,17 Wh.
- MobileCLIP-Parameter und Herstellerzeiten (S0 11,4 M / 1,5 ms, S1 21,5 M / 2,5 ms, S2 35,7 M / 3,6 ms, B 10,4 ms)
  wie auf der Modellkarte; Gewichte FP16/INT8/INT4 = 2/1/0,5 Byte je Parameter richtig.
- App-Angaben richtig: Vorfilter 0,1 (plus „precise“-Ausnahme, im Protokoll nicht genannt, für Alben ohne Wirkung),
  Taxonomie 0,35, Bänder 0,55/0,8, Vorschau 512 × 512 aspect-fit `.fastFormat`/`.fast` ohne Netz, FeaturePrint nicht im
  produktiven Pfad.

## Webprüfungen (mit Quelle)

- WWDC26 „What's new in the Foundation Models framework“ (Sitzung 241): das lokale Modell bekommt Bildfähigkeiten,
  Bildanhänge beliebiger Größe, größere Bilder kosten mehr Token. https://developer.apple.com/videos/play/wwdc2026/241/
- Foundation Models im Simulator nur, wenn der Mac Apple Intelligence hat und eingeschaltet; in einer macOS-VM ließ sich
  Apple Intelligence nicht einschalten, `.deviceNotEligible` (Forumsbericht eines Nutzers, keine Apple-Aussage zu VMs).
  https://developer.apple.com/forums/thread/787199
- MobileCLIP v1 Core ML: Modellkarte „License: apple-ascl“. https://huggingface.co/apple/coreml-mobileclip
- MobileCLIP2: Apple Machine Learning Research Model License, nur Forschung, schließt „product development or use in any
  commercial product“ aus. https://huggingface.co/apple/MobileCLIP2-S0/blob/main/LICENSE
- DINOv3: Weitergabe nur mit Lizenzkopie und sichtbarem „Built with DINOv3“, kein Reverse Engineering, einseitige
  Änderung möglich. https://ai.meta.com/resources/models-and-libraries/dinov3-license/
- SigLIP2 base patch16 224: „License: apache-2.0“, trainiert auf WebLI. https://huggingface.co/google/siglip2-base-patch16-224
- DINOv2 small: „License: apache-2.0“. https://huggingface.co/facebook/dinov2-small
- Open Images: Negative = von Menschen verneinte Klassifikator-Vorschläge, übrige Labels unbekannt.
  https://arxiv.org/pdf/1811.00982 (Abschn. 2.3); Download-Seite ohne Aussage dazu:
  https://storage.googleapis.com/openimages/web/download_v7.html

## Ungeprüft

- Bewusst nicht gelesen: Anfrage ab Zeile 69, r1, Nachtrag @efef978, Master-Prüfung @11f481a.
- Ob alle Vision-Kennungen der Taxonomie und von `documentLabels` (z. B. „printed_page“, „invoice“) unter iOS 27 existieren;
  der App-Test `taxonomyUsesKnownIdentifiers` deckt nur die Taxonomie. Nur auf dem Mac prüfbar.
- Ob Vision auf einer macOS-VM dieselben Werte wie auf dem iPhone liefert; Apple-Intelligence in GitHub-VMs nur per
  Forumsbericht belegt, nicht selbst gemessen.
- WWDC26-Sitzung 237 nicht geöffnet; Gewichtslizenz von MobileCLIP v1 im GitHub-Repo nicht geprüft (nur HF-Karte).
- A140-Bestand und echte Diskordanzen gibt es noch nicht; Power nur mit Annahmen gerechnet (Poisson, unabhängige Fehler).
- Nebenaufgaben (Titelbild, Serien) und die Höhe der Gerätegrenzen in §6 (100 MB, 150 MB, 50 ms, +20 %) nur grob.
- Die Zahl K ≈ 945 in M-4 ist meine Schätzung der Familie aus dem Text, nicht aus dem Protokoll.

## Liste nach Schwere (je eine Zeile)

- S-1 schwer: beobachtete FPR <= A1 für alle 18 Labels bei gleich eingestellter Schwelle → besseres Modell scheitert fast sicher.
- S-2 schwer: FPR-Tor rechnet b/n statt (b−c)/n → bei Apple-FPR über 0,1 % nie zu bestehen.
- S-3 schwer: 3 primäre Labels werden nie Alben (`incidentalThemes`), reisetypische Album-Themen fehlen → falscher Sieger möglich.
- S-4 schwer: kein Arm „Apple-Merkmale + gleicher Kopf“ (Vision-Labelvektor, FeaturePrint) → unnötige Ausnahme möglich.
- S-5 schwer: kein Tor für Karten/Ausweise in T2 → Sieger kann sensible Dokumente schlechter erkennen.
- S-6 schwer (bedingt): Bildersuche/Hard-Negative-Mining mit einem verglichenen Modell nicht verboten → Verzerrung.
- M-1 mittel: A1-Arbeitspunkt (Rohwert >= 0,8, Album-Regeln) steht nicht im Protokoll.
- M-2 mittel: T2 bildet OCR-Auslösung, `.sensitive`-Folge und Bildschirmfoto-Metadaten der App nicht ab.
- M-3 mittel: bekannte Negative sind fast nur harte Klassifikator-Vorschläge (Open Images) → Tore und Präzision verzerrt.
- M-4 mittel: Bonferroni auch über Und-Bedingungen → fast doppelte Fallzahl ohne Nutzen.
- M-5 mittel: zeitlicher Teil an Apples neuestes Modell gebunden → kaum füllbar; Stichtag der Kandidaten reicht.
- M-6 mittel: A3 auf GitHub-VMs vermutlich nicht verfügbar → vorab klären, ob A3 blockiert.
- M-7 mittel: Schwelle am Extremwert, ein Etikettfehler bestimmt sie.
- M-8 mittel: Qualitätsgleichlauf auf dem iPhone fehlt (nur Zeit/Energie).
- M-9 mittel: nur personenfreie Fotos gemessen; Ausnahme muss das als Bedingung tragen.
- M-10 mittel: Fehlschlag der Apple-Utility-Prüfung zählt als Apple-Treffer → T2 verzerrt.
- K-1 bis K-8 klein: Prüfskript ohne Prüfungen, Vertrag unvollständig, A2-Begriff, Titelbild-Logik, Videos,
  Fallback-Weg, „derselbe Mac“, DINOv3-Lizenzrisiko.
