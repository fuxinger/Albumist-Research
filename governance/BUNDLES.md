# Gebündelte Forschungsplanung ab BX256

Stand BX255, 2026-12-09. Ausführungsplanung (keine Änderung des Originalmandats, der Roadmap-Paketdefinitionen oder Abnahmen). 47 geplante Pakete / 235 Arbeitspunkte, 14 organisatorische Blöcke, sechs frühere Teilcheckpoints mit offenen Nachweisen. Kein Zeitgewinn garantiert; keine Obergrenze.

## Block 1: BX256–270 — OCR, Modellkombination und Fotointelligenz
Pakete: BX256–260, BX261–265, BX266–270.

Gemeinsame Arbeit: Gemeinsamer Medienkorpus, OCR-/Embedding-/Qualitäts- und Video-Features, Revisionen, Lizenzmanifest, kontrollierte Ablationen; einmalige zulässige Extraktion je festem Modell/Datensatz.

Abgrenzung und Nachweise: BX226–255 offene Modell-, Naturdaten-, native, kommerzielle und menschliche Nachweise mitführen; DINOv2 Smoke nicht als Qualitätsbenchmark zählen. BX266–270 separate Gegenprüfung.

## Block 2: BX271–290 — Reiseerkennung, GPS-Rekonstruktion und Bewegung
Pakete: BX271–275, BX276–280, BX281–285, BX286–290.

Gemeinsame Arbeit: Einheitlicher Reise-/Trajektorienkorpus mit getrennten Quellfamilien, zeitlichen und räumlichen Störungen; Vergleich von Original, zulässigen externen Baselines und eigenen probabilistischen/hierarchischen Methoden.

Abgrenzung und Nachweise: Historische Reise- und Clusteringtests prüfen; GPS-Ausfall nicht als Nähe interpretieren. Keine Optimierung an Holdouts.

## Block 3: BX291–305 — Ortsverständnis, Reiseidentität und Hybridverfahren
Pakete: BX291–295, BX296–300, BX301–305.

Gemeinsame Arbeit: Gemeinsamer Orts-/Reisegraph, Kapitel- und Identitätsfälle, wiederkehrende Reisen und inkrementelle Änderungen; Ablation der Hybridverfahren.

Abgrenzung und Nachweise: Block 2 Ergebnisse als Kandidaten, nicht als automatische Wahrheit; unabhängige Gegenexperimente BX301–305.

## Block 4: BX306–325 — Albumerkennung, Gruppierung und Kuratierung
Pakete: BX306–310, BX311–315, BX316–320, BX321–325.

Gemeinsame Arbeit: Gemeinsame Testbibliotheken mit unabhängigen Album-/Ereignis-/Motivlabels; Retrieval, Mitgliedschaft, Vielfalt und vollständige Abdeckung getrennt bewerten.

Abgrenzung und Nachweise: Block 1 und 2/3 Feature-/Ereignisevidenz nutzbar, Fehlerpropagation explizit prüfen. Keine zirkulären Labels aus eigenen Albumvorschlägen.

## Block 5: BX326–345 — Persönliche Albumintelligenz und Hierarchien
Pakete: BX326–330, BX331–335, BX336–340, BX341–345.

Gemeinsame Arbeit: Lokale Präferenz-/Korrektur- und Änderungsfälle, Hierarchien, Relevanz und reversible Ergänzung.

Abgrenzung und Nachweise: Offene reale Nutzerprüfung BX246–250 gemeinsam planen. Eigene Feedback-Bias-/Drift-Gegenbeispiele erhalten, separate personenbezogene Freigaben beachten; BX341–345 unabhängige Integration.

## Block 6: BX346–370 — Gemeinsame Intelligenzarchitektur und Suche
Pakete: BX346–350, BX351–355, BX356–360, BX361–365, BX366–370.

Gemeinsame Arbeit: Gemeinsames Evidenzschema, wiederverwendbare Feature- und Retrievalschnittstellen, Anfragekorpus, Ranking und Ressourcenmessung.

Abgrenzung und Nachweise: Semantische Behauptungen nicht aus bloßen Ähnlichkeiten ableiten. Originalsuche und Claude U7A03 beibehalten als Referenz; native Performance und Datenschutz gesondert messen.

## Block 7: BX371–385 — Filmreferenzen, Dramaturgie und Medienauswahl
Pakete: BX371–375, BX376–380, BX381–385.

Gemeinsame Arbeit: Gemeinsame lizenzgeprüfte Referenzreisen, Szenen-/Rollenannotation, Storyboards und Auswahlverfahren.

Abgrenzung und Nachweise: Filmreferenzen tatsächlich beurteilen; offene Video-/Ästhetik-/Nutzerstudien gezielt mitführen. Nicht aus Filmvorlieben Tatsachenbehauptungen machen.

## Block 8: BX386–400 — Schnitt, Kameraführung und Kartenanimation
Pakete: BX386–390, BX391–395, BX396–400.

Gemeinsame Arbeit: Gemeinsame Schnitt-/Bewegungs-/Karten-Timeline, Bildausschnitt- und Ereignisgrenzen, renderbare Prototypen und visuelle Gegenprüfung.

Abgrenzung und Nachweise: Vorherige BX245-Z1 Motivschutz- und BX255 PTS-Ergebnisse nutzen; geografische Evidenz aus Block 3; separate Abnahme von Schnitt, Bildführung und Karte.

## Block 9: BX401–415 — Musik, Geschichten und Filmvarianten
Pakete: BX401–405, BX406–410, BX411–415.

Gemeinsame Arbeit: Gemeinsame Timeline, Story-Fakten, autorisierte Musik-/Rhythmusreferenzen, Varianten und Blindvergleiche.

Abgrenzung und Nachweise: Keine Musik- oder Audiofunktion für Scope 1.0 aus Forschung ableiten; Rechte und Evidenzbindung unabhängig prüfen.

## Block 10: BX416–425 — Rendering, HDR, Export und Filmvergleich
Pakete: BX416–420, BX421–425.

Gemeinsame Arbeit: Gemeinsame Render-/Export-Fixtures, native Format- und Qualitätsprüfungen, fertige Filmvarianten und kommerzieller Vergleich.

Abgrenzung und Nachweise: Native Geräte-/Codec-/HDR-Tests nicht als Linux-Tests ausgeben; unabhängiger Spitzenproduktvergleich.

## Block 11: BX426–440 — Designreferenzen, Informationsarchitektur und Designsystem
Pakete: BX426–430, BX431–435, BX436–440.

Gemeinsame Arbeit: Gemeinsame UI-Referenzanalyse, Aufgaben-/Nutzerflussmodelle, Prototypen und visuelle Konsistenz.

Abgrenzung und Nachweise: Designanforderungen früh als Querschnitt berücksichtigen, keine ungeprüfte Produktänderung.

## Block 12: BX441–460 — Interaktion, Emotion, Zugänglichkeit und Designintegration
Pakete: BX441–445, BX446–450, BX451–455, BX456–460.

Gemeinsame Arbeit: Gemeinsame klickbare Prototypen und Nutzeraufgaben, Motion, Accessibility und Lokalisierung.

Abgrenzung und Nachweise: Barrierefreiheit von Beginn an als Querschnitt, nicht erst am Ende. Tatsächliche Nutzertests und BX456–460 unabhängige Gesamtprüfung.

## Block 13: BX461–475 — Positionierung, Innovation und Wirtschaftlichkeit
Pakete: BX461–465, BX466–470, BX471–475.

Gemeinsame Arbeit: Gemeinsames Wettbewerbsregister, differenzierende Fähigkeiten und Kosten-/Nutzenannahmen.

Abgrenzung und Nachweise: Wettbewerbsinformationen in früheren Blöcken laufend sammeln; Markt-/Preisannahmen datieren und verifizieren, keine finanzielle oder Produktfreigabe.

## Block 14: BX476–490 — Performance, unabhängige Gesamtprüfung und Übergabe
Pakete: BX476–480, BX481–485, BX486–490.

Gemeinsame Arbeit: Übergreifende Architektur-, Ressourcen- und Risikoregister; unabhängige Resttests und konsolidierte Übergabe.

Abgrenzung und Nachweise: BX481–485 fachlich unabhängige Prüfung, nicht nur Rechenkontrolle. Frühere offene Originalmandate und Claude U2 behalten; reife Ergebnisse früher übergeben. Keine abschließende Freigabe aus Paketnummern.

## Übergreifender Ausführungsvertrag
- Originalroadmap und Methodik unverändert. Jedes BX bleibt einzeln nachvollziehbar; Sicherung und Prüfsumme nach je fünf Arbeitspunkten, auch innerhalb eines Blocks. Bei fehlendem BX245-Master getrennte verifizierte Delta-Kette, keine behauptete Konsolidierung.
- Gemeinsam nutzbare Rohdaten/Feature-Artefakte per Quelle, Modellrevision, Preprocessing, Hash, Lizenz und Split dokumentieren; nur bei exakt gleichem Vertrag wiederverwenden. Entwicklungsdaten getrennt von unabhängigen Holdouts; übergreifende Quellfamilien-Trennung. Nach Sichtung eines Holdouts neue unabhängige Tests für neue Hypothesen. Ein gemeinsam genutzter Datensatz ist keine unabhängige Replikation. Jede Methode tatsächlich ausführen soweit möglich und zulässig, fair abstimmen; nicht ausgeführte Kandidaten als offen. Keine Doppeltzählung.
- Offene BX226–255 Nachweise als eigener Rückstand, nicht aus den regulären Blöcken entfernen. Priorität tatsächliche DINOv2-/SigLIP2-/zulässige Modellvergleiche mit rechtmäßig verfügbaren natürlichen Daten, danach native, reale Nutzer- und kommerzielle Vergleiche, ohne unabhängige Forschung unnötig zu blockieren. DINOv2-Smoke ist keine Qualitätsabnahme.
- Gemeinsames Referenzregister und Testinfrastruktur; keine automatischen kostenpflichtigen Läufe, kein Originalrepo-Write/CI. Manuelle Forschungsläufe nach bestehender Kostenprüfung; Connector-Dispatch bisher nicht möglich. Native und kommerzielle Tests separat zuordnen, nicht fingieren. Claude U2 unverändert, bestehende Owner-Regeln; keine künstlichen Claude-Ressourcenregeln. Reife Teilübergaben, nicht erst am Ende.
- Abhängigkeiten und neue Ergebnisse können die Reihenfolge verändern. Ein Block ist nicht automatisch abgeschlossen, wenn alle Teilcheckpoints vorliegen. Originale FND/I/V/F/R25, 176 Rollen, 499 Verweise bleiben bindend. Historischer BX145-Konflikt offen. Kein BX490-Zwang.

## Fortschritt BX270
Block 1 hat drei Teilcheckpoints, keine wissenschaftliche Gesamtfreigabe. Alle offenen Nachweise BX226–270 im aktuellen roadmap.json/STATUS.md aktiv. Die ursprüngliche Bündelzuordnung bleibt unverändert, da sie einen Planungsstand BX255 darstellt; 13 nachfolgende Blöcke und 44 geplante Pakete verbleiben. Nächster unabhängig ausführbarer Block 2 BX271–290. Die sechs vor Block 1 offenen und drei neuen Teilcheckpoints werden nicht als abgeschlossen gezählt.

## Fortschritt BX290
Block 2 hat vier Teilcheckpoints, keine vollständige Reiseerkennungsabnahme. Neue offene Nachweise und Blocker in roadmap.json/STATUS.md. 12 nachfolgende Blöcke, 40 geplante Pakete. Block 3 BX291–305 nächster unabhängiger Schwerpunkt; keine doppelte Anrechnung früherer Vergleichstests.

## Fortschritt BX290
Block 2: vier Teilcheckpoints, keine Gesamtfreigabe. Block 3 BX291–305 als nächster unabhängig bearbeitbarer Block; 12 nachfolgende Blöcke, 40 geplante Pakete. 13 Teilcheckpoints mit offenen Nachweisen gemäß aktueller roadmap.json/STATUS.md. Ursprüngliche Bündelzuordnung unverändert.

## Fortschritt BX305
Block 3 mit drei Teilcheckpoints bearbeitet, keine wissenschaftliche Gesamtfreigabe. 16 Teilcheckpoints, 37 geplante Pakete/185 Punkte, 11 weitere Blöcke. Block 4 BX306–325 nächster unabhängig ausführbarer Schwerpunkt. Originalroadmap und offene Nachweise einschließlich Block 3 (roadmap.json) behalten; keine künstliche Obergrenze.

## Fortschritt BX310
Block 4 begonnen, BX306–310 Teilcheckpoint, nächste BX311–315. 17/53 Teilcheckpoints, 36 weitere geplante Pakete. Alle alten Gates offen; kein Abschluss von Block 4. Originale und U2 unverändert.
