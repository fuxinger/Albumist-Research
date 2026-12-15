# A137 R1/R2 – beschlossene Sollwerte vor dem Bau (E30-51)

Fuchs, ChatGPT-Chat am 15.12.2026 (erfasst 17:55 MEZ), wörtlich:
> Meine Entscheidung zu A137: R1 – 28-Tage-Grenze streichen; R2 – eigene Reisealbumvorschläge ab 5 eigenständigen georeferenzierten Aufnahmen, andere Schwellen unverändert. Bitte entsprechend festhalten und Sollwerte vorbereiten.

Diese Entscheidung ersetzt die offenen R1/R2-Positionen in ABGLEICH.md und H5-Z223-Z228.md, nicht die offenen Fragen zu Antwortgeltung/Erneuerung. Keine neue App-E-Nummer vergeben (Claude). Keine operative Freigabe aus Git. Lead App: Claude; ChatGPT: unabhängige Sollwerte.

## R1: Rückfrage, nicht Reise-Erkennung

Vier getrennte Aufenthaltsbeginne am selben Ziel innerhalb des bestehenden 365-Tage-Fensters reichen. Die Mindestspanne entfällt vollständig. Bestehende Ortszuordnung (15 km), mindestens eine erkannte Reise, bereits beantwortete Orte und E30-50 (drei kurze Aufenthalte, 5 km) bleiben unverändert. Keine Reise allein wegen Wiederholung ausblenden (E30-53). Eine Frage je wiederkehrendem Ziel genügt. Dauer/Geltung und Erneuerung einer Antwort nicht neu entscheiden.

| Fall | Rückfrage bei unbestätigtem Ziel, mindestens einer Reise |
|---|---|
| 3 getrennte Aufenthalte | nein nach bestehender Kandidatenregel |
| 4 getrennte Aufenthalte, Spanne 15 / 27 / 28 / 29 Tage | ja in allen vier Fällen |
| 4 getrennte Aufenthalte, Spanne exakt 365 / 366 Tage | ja / nein (bestehende inklusive 365×24h-Grenze, keine Änderung) |
| 5 Aufenthalte, nur die jüngsten vier im Fenster | ja |
| Ein Aufenthalt mit vielen Fotos oder Teilstücken | kein künstliches Hochzählen; echte Trennung separat prüfen |
| 4 Aufenthalte, keine erkannte Reise / bereits beantwortet | nein / nein nach bisheriger Regel |

Bestehender H5-Fall z207-1: vier Reisen und alle 128 Urlaubsfotos sichtbar, mindestens eine Rückfrage; keine vorläufige R1-Ausnahme mehr. H5-Modul, gezielter Test und Integrationstest entsprechend auf diesem Zweig aktualisiert. Der allgemeine v1-Vergleich fordert die Rückfrage bereits in sauberen Fällen.

## R2: nur Schwelle eigener Reisealbumvorschläge

Bei einer sonst als eigenes Album qualifizierten Reise reichen fünf eigenständige georeferenzierte Aufnahmen. Burst zählt einmal, GPS-lose sowie ausgeschlossene/ignorierte Aufnahmen zählen nicht zur Schwelle; bisherige Mitgliedschafts-/Medienregeln nicht ändern. Kein automatischer Schreibvorgang. Album erst nach unveränderter Vorschau/Bestätigung. Reise-Erkennung unverändert (Default 5); kurze Routinebesuche und die Schwellen für Orts-, Stadt-, Länder-, Monats- und sonstige Alben unverändert. Film, Kauf, Ring, Rückgängig: bestehende Regeln unverändert; abgeleitete Zähler dürfen die zusätzlichen richtigen Vorschläge widerspiegeln, keine Änderung ihrer Formel oder Gratisgrenzen.

| Fall (sonst qualifiziert) | Eigenes Reisealbumangebot |
|---|---|
| 4 / 5 / 6 / 9 / 10 / 11 eigenständige GPS-Aufnahmen | nein / ja / ja / ja / ja / ja |
| 10 Bilder in einer Serie | nein (eine Aufnahme) |
| 4 unabhängige + 1 Serie mit 10 Bildern | ja (fünf Aufnahmen) |
| 4 GPS + 1 ohne GPS oder 1 ausgeschlossene GPS-Aufnahme | nein |
| 5 GPS + 1 ohne GPS | ja; Mitgliedschaft nach bisherigen Regeln |
| Routine, nicht erkannte Reise, deaktivierte Reiseangebote | kein eigenes Angebot |

**Wichtige Kopplung für Claude:** App-Pin 9d9197dcc3c8f996c4e65336a4bc42ecd064470a, OrganizationSettings.swift:114–120, ProposalEngine.swift:311–316 und 396, RecurringPlaces.swift:361, LibraryProfile.swift:74–83. Der bisherige gemeinsame trips.minPhotos=10 wird auch für Orts-/Routine-/wiederkehrende Orte genutzt. Nicht global auf 5 setzen. Nur die Schwelle für eigene Reisealben trennen; bestehende Settings-/Migrationssemantik, Nutzerentscheidungen und Ortsalbumgrenzen prüfen. R1: RecurringPlaces.swift:263–307. Store-Wortlaut (docs/launch/APP_STORE_DE.md:20–22) nachziehen, falls nötig. Keine neue Film- oder Kaufentscheidung.

## Referenz und Abnahme

[r1_r2_soll.py](r1_r2_soll.py), Commit ff1e329e72aabe96f42b36241532e666070919a0, Blob a1a43b2b155f7586a68f530c8d712c2dee5ffbac, SHA256 1cd94fc8c839ce86ea76c34f2066a6fee102334fa8307f63e82528f4defda11d: lokal Python 3 ausgeführt, 3/3 Testmethoden, 25 literal festgelegte Fälle je in Original- und umgekehrter Reihenfolge (50 Assertions), zwei ungültige Eingaben abgewiesen. Exakter Git-Blob mit lokalem Testfile gleich. Policy-Orakel, keine Segmentierung, kein Swift-Lauf. Nur synthetische Daten.

H5-R1-Patch auf demselben Zweig zurückgelesen; die vorhandene H5-Gesamtsuite hier nicht erneut ausgeführt. Claude führt sie aus und ergänzt Swift-Grenztests (rot vor Bau, grün danach). A137 v1 unterscheidet Reisealbumvorschlag nicht explizit von erkannter Reise, hat keine Burst-ID und keine negative Nutzerantwort; daher R2 nicht als v1-Differenztest behaupten. Separate gezielte Swift-Beobachtung des Vorschlagstyps und der Mitglieder auf identischen Eingaben; kein erfundenes PASS. Zusätzlich mindestens je ein Kontrollfall unveränderter Orts-/Routinealbumgrenze bei 5–9 und 10 Aufnahmen, Tagesreise, manuell geteilte Reise, Settings-Rundreise, Ring/Kauf/Undo sowie vor/nach bestehender Nutzerantwort. Tests vor zentraler Änderung nach E30-51, Stufe A und vorhandene App-Tore; kein neues Tor. Gegenprüfung/Integration durch Claude offen. Keine App-Änderung, kein Merge dieses Zweigs, kein externer Lauf.

## Lokale Nachprüfung nach Fuchs' „Go“ (15.12.)

Drei Dateien aus Git lesend übernommen und vor Ausführung per Git-Blob-SHA-1 bytegenau bestätigt: `r1_r2_soll.py` a1a43b2b155f7586a68f530c8d712c2dee5ffbac, `h5_z223_z228.py` b4cd0a503d7484ee81685fbedc67af5e41056321, `test_h5_z223_z228.py` 574f7c35ce59a66dd6815de6d4cf82df62908037. Lokaler Befehl `python -m unittest -v r1_r2_soll test_h5_z223_z228`: **15/15 Testmethoden grün**, einschließlich 22 H5-Fixtures, R1-Frage nach vier Aufenthalten in 15 Tagen und unveränderter Routine-/Heimatkontrollen.

Zusätzlicher unabhängiger Policy-Gegencheck gegen die alten Schwellen: R1=28 Tage hätte die drei positiven Fälle four-15, four-27 und sliding verfehlt; R2=10 hätte die fünf Fälle five, six, nine, four-plus-burst und five-plus-no-gps verfehlt. Damit reagieren die Sollfälle auf beide beabsichtigten Änderungen. Das ist keine Swift-Fehlerreproduktion; übrige Fälle bleiben bei der isolierten Schwellenänderung gleich.

Lokaler Git-DNS-Abruf weiterhin nicht möglich. Vollständige v1-Integrationssuite mit sechs Originalexporten, Registerprüfung und Claude-Gegenprüfung bleiben offen. Kein App-Code, kein Job, keine Kosten. Keine neuen A139/A140-Gegenbefunde auf main beim Abruf.
