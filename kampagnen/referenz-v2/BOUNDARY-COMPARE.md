# A148 / A141 r4: Grenzfallvergleich und seedbare Varianten

> Stand 22.12.2026 (A177): Sollwerte, die durch die Regeln vom 17. bis 22.12.2026 anders sind, stehen in
> [REGELN-A177.md](REGELN-A177.md). Wo dieser Text abweicht, gilt jene Tabelle. Pins und Testzahlen unten sind der alte Stand.
16.12.2026. Nur synthetische Metadaten, lokale Research-Prüfung. Keine App-Ausführung, kein Testtor, keine Kosten. Aufbau auf PANEL-R4.md @3c33531; dessen 18 Fälle und Pins bleiben unverändert.

## Vergleich
- boundary_compare.py @1692af8efdcae77a22503285c2622c4f234a4c2b, Blob 55b3fc2908f6007e5a8d82a3da9ba899972901f2.
- test_boundary_compare.py @4c5d7ec83891353ec6e62d6af1673db38ecda610, Blob 5d7a0e11649059bb9c1fccd195ab9cf2c003c5e9.
- Eigenständige Auswertung für a141-boundary-manifest/1 (18 feste Fälle) und a141-variant-manifest/1 (ein seedbarer Fall je Manifest). Keine Ableitung der neuen E30-69-Sollwerte aus dem historischen v1-Oracle.
- Vorprüfung des unabhängig bereitgestellten Manifest-SHA256, der vier Dateien je Fall, Fixture-Provenienz, Truth und Generatorstatistik. App bekommt nur input/ und actions/, nie reference/ oder truth/. observations/<case>.json liefert a148-core-observation/1 aus dem tatsächlichen Lauf. contexts/<case>.json muss getrennt vom unabhängigen Harness belegt werden.
- a148-boundary-context/1, data_class=synthetic, case, app_commit, input_sha256, actions_sha256, observation_sha256 (rohe Exportbytes), evidence_kind (native_reported oder test_double), flags mit exakt diesen booleschen Angaben:
  build_verified, input_replayed, clock_geocoder_controlled, home_context_controlled, classification_complete, core_scope_complete, core_config_five, proposal_scope_complete, r2_active, shared_actor_controlled.
  Flags belegen nur dann tatsächlich eine Voraussetzung, wenn der unabhängige Harness dazu einen überprüfbaren Run-/Build-/Kontextbeleg hat. Das Werkzeug prüft Bindung und Schema, nicht die tatsächliche Ausführung. native_reported ist keine Attestation.
- Vergleicht Home-/Reise-/Ortalbum-Zuordnung, exakte unabhängige Reisegruppen, 4/5-Core-Grenze, namenlose Ortsalben. Neue Varianten prüfen auch Core-Grenzen 1/9/10. Shared-Mitglieder werden nur insoweit aus der exakten Erwartung projiziert, wie ihre Zuordnung unbestimmt ist; bekannte Home-Mitglieder bleiben prüfbar. Reine Shared-Gruppen ungemessen. R2-abhängige Vorschlagsvergleiche nur bei belegter R2-Aktivität und vollständigem Scope. Geplante Actions sind kein ausgeführter Verlauf: Fälle mit Aktionsplan bis zur nativen Trace-Erweiterung UNMEASURED.
- Ergebnis: getrennte PASS/FINDING/UNMEASURED/EXECUTION_FAILURE-Zähler, Evidence-Klassen, Checks, unbekannte Bedingungen, Fehlergründe, Manifest-/Export-/Kontext-/Records-Hashes. Fehlender Export ist MISSING_EXPORT, fehlender Kontext UNMEASURED, falsche Pins kein PASS. Neuer Ausgabe-Pfad ohne Überschreiben. Keine Produktfreigabe aus einem Block.

## Seedbare Generator-Erweiterung
r4_variants.py @946e4957a3faacc1adc8781d5ffa6536f7d83159, Blob f1907b9c9ca5539807d9043a1dd373330a6a35f1; Tests @36481dde47d63edb7130ce4c685475e1955fd3e5, Blob 231cc660b71d2fc41d3552b3aa40a87eca15610b. Alle vier oben genannten Dateien exakt lokal/Git abgeglichen.
14 Profile: years-3/5/10, gap-0/1/2, shots-1/9/10, size-3000/50000, home-14/30, unnamed-varied. SplitMix64 (UInt64-Seed), begrenzte Variation von Tag und Aufnahmezahl, keine behauptete reale Häufigkeitsverteilung. Je Manifest ein Profil und Seed, eigener Schema-/Profil-Namespace; nie mit A137/r3 oder dem festen Panel summieren. Vorprüfung der Partition, Orts-/Actor-/Ereignisbindung, eindeutigen Aufnahmezeitpunkte, Heimatbestätigungsart, Datumsspannen, Profilbedingungen und Reisezeit (+30-min-Testdesignpuffer). Auch hier getrennte reference/truth und input/actions.
Tatsächlich lokal alle 14 Profile mit Seeds 0–13 in Profilreihenfolge erzeugt und geprüft: 53.653 Assets, 36 Episoden, 47 Ortswechselchecks, 14 Reisezeit-PASS. Darunter 50.000 Assets in einem Fall. Das sind synthetische Generatorwerte, keine durch die App ausgewerteten Fotos und keine neuen Kampagnen-Seeds. G1/G2/G4/G8/G10 breiter abgedeckt, noch kein vollständiger r4-Zufallsgenerator für alle G1–G10; weitere reale Kontext-/Lifecycle-/Zeit-/Medienvarianten und Swift-Port fehlen.

## Ausführung
```sh
python r4_variants.py gap-2 42 /tmp/new-variant --app-commit <app-pin> --generator-blob f1907b9c9ca5539807d9043a1dd373330a6a35f1 --spec-blob <spec-pin>
python boundary_compare.py /tmp/new-variant /tmp/observations /tmp/contexts /tmp/new-report.json --manifest-sha256 <independently-pinned-manifest-sha256> --comparison-commit 1692af8efdcae77a22503285c2622c4f234a4c2b
```
Für den festen 18-Fälle-Satz gleiches Vergleichskommando mit dessen Manifest. Für r3/v2-Block weiterhin block_compare.py. Gepinnte Abhängigkeiten siehe FORMAT §7. Vor nativem Start alle tatsächlichen Build-/Generator-/Spec-/Manifest-Pins verifizieren. Es wurden in diesem Chat keine nativen Exporte erzeugt.
## Lokale Tests und Einschränkung
10/10 test_boundary_compare am ursprünglichen Comparator sauber grün (30,614 s). Nach Variante-Anschluss: fünf Variantentests in zwei Einzelaufrufen sauber grün (4/4 in 0,180 s, 1/1 inkl. 50k in 13,994 s). Finaler Comparator: die 10 Boundary-Tests meldeten alle ok und unittest OK (33,890 s); äußerer Container-Aufruf erreichte danach sein Zeitlimit, sauberer Prozess-Exit dieses Wiederholungslaufs nicht separat bestätigt. Ein vorheriger kombinierter Aufruf war ebenfalls abgebrochen, nicht als sauberer Gesamtlauf gewertet. Positiv-/Negativtests nutzen Testdoubles, keine native App. 15 neue Testmethoden meldeten grün; kein neuer 15/15-Nativnachweis. Gezielte native Gegenprüfung, Swift-Port, echte Mutanten und Kampagnen bleiben offen.
