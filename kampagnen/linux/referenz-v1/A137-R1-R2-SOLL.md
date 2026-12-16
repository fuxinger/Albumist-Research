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


## Z266 – Abgrenzung Aufenthalt und Reisealbum (16.12.2026, Auftrag A137-Z266-SOLLWERT/r1)

**Entscheidung offen, Empfehlung, noch kein ausführbarer Sollwert.** Grundlage: E30-58 (vier getrennte Aufenthalte am selben Ziel, 365 Tage, keine Mindestspanne), E30-69 (zwei weit entfernte Ziele bei höchstens drei fotofreien Tagen ohne möglichen Heimbeleg eine Reise), E30-72 (Urlaube nicht still ausblenden). [Auftrag](../../../anfragen/offen/A137-Z266-SOLLWERT-r1.md), Blob 5f7d9c379e6efb52677f3837225f975b5628a080. Die R1-Regel definiert nicht eindeutig, ob ein Aufenthalt am Nebenort einer zusammengelegten Reise unabhängig von ihrem Hauptort zählt. E30-69 entscheidet die Reisegruppierung, nicht ausdrücklich diese Zählung.

Empfehlung: je tatsächlich unterscheidbarem Aufenthalt am Ziel einmal zählen, unabhängig davon, ob sein Album eigenständig oder mit einem anderen Ziel zusammengelegt ist. Kein künstliches Hochzählen bloßer Teilstücke desselben Aufenthalts. Seed 16314: drei frühere Barcelona-Aufenthalte, vierter in einer zusammengelegten Tokio/Barcelona-Reise; alle Fotos bereits sichtbar, Rückfrage fehlt laut Auftrag. Für die folgenden synthetischen Kontrollen: drei frühere qualifizierende Aufenthalte in B innerhalb 365 Tagen, neue Aufenthalte A und B an weit entfernten Orten, alle übrigen R1-Bedingungen erfüllt, keine Nutzerantwort. Der Heimbeleg muss zeitlich und räumlich möglich sein.

| Heimtage zwischen A und B (physische Wahrheit) | Möglicher Heimfoto-Beleg | Reisegruppierung nach E30-69 | Empfohlene B-Zählung / R1 |
|---:|---|---|---|
| 0 | nein | eine Reise | 4 / Frage |
| 0 | ja, Heimkehr am selben Tag mit plausibler Chronologie | E30-69-Zusammenlegepflicht entfällt; getrennt prüfen | 4 / Frage |
| 1 | nein | eine Reise | 4 / Frage |
| 1 | ja | Zusammenlegepflicht entfällt; getrennt prüfen | 4 / Frage |
| 2 | nein | eine Reise (Z266) | 4 / Frage |
| 2 | ja | Zusammenlegepflicht entfällt; getrennt prüfen | 4 / Frage |

Bei 0 vollen Heimtagen ist ein Foto am Rückkehr-/Abreisetag nur bei möglicher Reisezeit gültig; unmögliche Chronologie ist kein positiver Zeuge. Aus der Ausnahme in E30-69 folgt allein keine allgemeine Pflicht zur Trennung. Negativkontrollen: drei statt vier tatsächlich getrennte B-Aufenthalte; vier B-Fotogruppen eines einzigen Aufenthalts; vierte Ankunft außerhalb des 365-Tage-Fensters; bereits beantwortetes Ziel. Keine R1-Pflichtfrage in diesen Fällen (übrige Bedingungen unverändert). Keine neue Schwelle, kein neuer Distanzwert. Vor Fuchs' Entscheidung wird die Referenz nicht auf diese Empfehlung umgestellt.

**Frage an Fuchs:** Soll jeder eigenständig unterscheidbare Aufenthalt an einem Ziel für „Bist du hier öfter?“ einmal zählen, auch wenn dieses Ziel nur Teil eines gemeinsamen Reisealbums mit anderen Zielen ist? Empfehlung: Ja. So bleiben die von E30-69 gewünschte Reisegruppierung und die R1-Rückfrage unabhängig. Danach die sechs Fälle und Negativkontrollen in die Referenz übernehmen; Claude setzt Kerntest und Fix um. Kein App-Code, keine Kampagne, kein Testlauf behauptet.

## Z266 – Entscheidung und Lieferung (16.12.2026)
Fuchs im ChatGPT-Chat: „Ok“ unmittelbar auf die Empfehlung zur Umsetzung der unabhängigen Aufenthaltszählung. Als Zustimmung zu Z266 verstanden: Jeder eigenständig unterscheidbare Aufenthalt am Ziel zählt einmal für R1, unabhängig vom gemeinsamen Reisealbum. Keine neue E30-Nummer vergeben. E30-58 und E30-69 bleiben unverändert.

Die sechs oben beschriebenen Nachbarfälle erhalten als Sollwert vier B-Aufenthalte und die R1-Rückfrage (sofern übrige Voraussetzungen erfüllt). Bei Heimfoto beide Gruppierungsvarianten prüfen, nur bei tatsächlich möglichem Heimbeleg. Kein künstliches Hochzählen bloßer Teilstücke. Reisegruppierung selbst bleibt unverändert. 

[Policy-Orakel und Tests @55ff24f](https://github.com/fuxinger/Albumist-Research/commit/55ff24f53b76ab4d9364bafe34bed1d9bee44b57), Blob e535db59fb25c2b64a6acf7385512344bc2665b4. Lokale Ausführung im Container: cd /tmp/a137-z266 && python -B -m unittest -v r1_r2_soll z266_soll; 8/8 Testmethoden, davon 5 neu, 0,001 s, OK. git hash-object: Original r1_r2_soll.py a1a43b2b155f7586a68f530c8d712c2dee5ffbac, neues Modul e535db59fb25c2b64a6acf7385512344bc2665b4, beide exakt wie Git. Sechs konditionale Policy-Fälle, neun Gruppierungsvarianten, Hauptort-Filter als Negativkontrolle, Mehrfachfragmente, 365/366 Tage, bereits beantwortet/keine Reise, fehlende Kontextverifikation und widersprüchliche Aufenthalts-ID. Keine GPS-Fixture oder Segmentierungswahrheit aus App-Ausgaben, keine native Ausführung oder App-Abnahme. Native unabhängige Identitäts-/Kontextbindung, Kerntest und Fix durch Claude. Kein App-Code, keine externe Kampagne.
