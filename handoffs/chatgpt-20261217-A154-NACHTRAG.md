# A154-ZUHAUSE-SEIT/r1 – Nachtrag zu E30-83, E30-89 und R9

Die Sollwerte ergänzen die [erste Lieferung @1668643](https://github.com/fuxinger/Albumist-Research/commit/1668643e2a481b16696316be4ee38d488fbd32f2). Maßgeblich sind [Fuchs' Entscheidungen E30-83, E30-89 und E30-91 (R9)](https://github.com/fuxinger/albumist-ios/blob/254cc5c45803875e9c2a0c90076567a2e83e4687/docs/DECISIONS.md). App-Stand für den Vergleich: `254cc5c45803875e9c2a0c90076567a2e83e4687`. Alle Welten sind synthetisch.

## E30-83 – Rückkehr nach mehr als einem Jahr

Die Grenze zählt **365 lokale Tage Abstand zwischen dem ersten und letzten Auswärtsfoto**. Bei einem belegten zusammenhängenden Aufenthalt bis einschließlich 365 Tagen Abstand bleibt der erste Einzug. Ab 366 Tagen Abstand ist die Rückkehr der Vorschlag. Die G4-Fixture-Namen zählen belegte Aufenthaltstage einschließlich beider Enden; ihre Zahl liegt deshalb um eins höher als der für die Grenze maßgebliche Abstand.

| Fall | Erster bis letzter Tag auswärts | Abstand | Rückkehr | Erwarteter Vorschlag |
|---|---|---:|---|---|
| G4 `temporary-364` | 01.06.2022 bis 30.05.2023 | 363 Tage | 31.05.2023 | **Januar 2022** |
| G4 `temporary-366` | 01.06.2022 bis 01.06.2023 | 365 Tage | 02.06.2023 | **Januar 2022** |
| Gegenfall `first-last-366` | 01.06.2022 bis 02.06.2023 | 366 Tage | 03.06.2023 | **Juni 2023**, Testtag 03.06. |
| G4 `move`, dauerhaft s-old → s-new | Wechsel am 01.06.2022 | — | — | **Juni 2022** am neuen Zuhause |

Januar 2022 ist der früheste bekannte Einzug in den G4-Welten. Ein noch früherer tatsächlicher Einzug ist nicht belegt. Die Rückkehrentscheidung aus der ersten Lieferung ist damit geklärt. Im dichten nativen Grenztest soll es beim 365-Tage-Fall eine Reise und beim 366-Tage-Fall keine Reise aus der Auswärtsphase geben, jeweils vor und nach „Stimmt“. Für die dünn gesampelten G4-Welten liegt keine globale native Reisezahl vor. [G4-Generator](https://github.com/fuxinger/Albumist-Research/blob/a98bb5e1de2a364a98dfe465d0d7a9fa2f56443a/kampagnen/referenz-v2/generator_g4_residence.py) · [Grenztest am App-Pin](https://github.com/fuxinger/albumist-ios/blob/254cc5c45803875e9c2a0c90076567a2e83e4687/Tests/AlbumistCoreTests/HomeStayStartTests.swift#L157) · [App-PR #171](https://github.com/fuxinger/albumist-ios/pull/171)

## E30-89 – Bei zweifelhafter Fotolage später vorschlagen

Z289 enthält von 2019 bis 2025 pro Jahr neun getrennte acht­tägige Aufenthalte am selben Urlaubsort. In jedem Jahr gibt es dort in mehr Kalendermonaten Fotos als am tatsächlichen Zuhause. Der letzte Urlaubstag des Testfalls ist **04.12.2025**. Das nächste beobachtete Heimfoto ist vom **27.12.2025**. Für diesen Zweifelsfall soll der Vorschlag **nach dem 04.12.2025** liegen und änderbar sein. Der 27.12. ist ein belegter Heimfototag, ein exakt auf diesen Tag festgelegter Vorschlag folgt aus E30-89 nicht. Die 28 H5-Sollwerte für Januar 2024 bleiben als eigene Kontrollgruppe erhalten. [Z289-Test am App-Pin](https://github.com/fuxinger/albumist-ios/blob/254cc5c45803875e9c2a0c90076567a2e83e4687/Tests/AlbumistCoreTests/HomeStayStartVisitsTests.swift#L137)

Beim nativen Gegencheck beide Mengendifferenzen ausweisen: Urlaubsmotive, die nur **vor** der Bestätigung einer Reise zugeordnet waren, und solche, die erst **nach** der Bestätigung hinzukommen. Der vorhandene Teilmengenvergleich `nachher ⊆ vorher` erfasst nur neu hinzugekommene Urlaubsfotos. Für getrennte, eindeutig belegte Urlaubsaufenthalte darf „Stimmt“ keine vorhandenen echten Urlaubsmitglieder entfernen. Der Vergleich braucht Foto-IDs, damit sich Verluste und Zugänge bei gleicher Zahl nicht verdecken.

## R9 – Bestätigtes Datum wirkt ab dem gewählten lokalen Tag

Synthetischer Stichtag **01.07.2024** am Ort s-new. Die Bestätigung gilt einschließlich dieses Tages. Das Foto am 30.06. dient nur als Rollenprobe: vor dem Stichtag ist s-new für dieses Foto noch kein Zuhause. Ein einzelnes Foto allein belegt keine Reise.

| Aufnahmeblock | Soll nach Bestätigung |
|---|---|
| 10.–13.06., zwölf Fotos eines belegten Urlaubs am späteren Zuhause | **Eine Reise**, alle zwölf IDs bleiben enthalten |
| 30.06., einzelnes Foto am späteren Zuhause | Außerhalb der bestätigten Heimrolle |
| 01.–04.07., zwölf gewöhnliche Heimfotos am selben Ort | **Keine Reise aus diesem Block**, einschließlich der Fotos vom 01.07. |
| Getrennte, vom Stichtag unabhängige Reise an einem dritten Ort | Unveränderte Mitgliedschaft |

Für den nativen Kerntest vorhandene frühere Wohnphasen separat behandeln. R9 macht einen früheren Aufenthalt am heutigen Zuhause für echte Reisen wieder auswertbar. Die Regel erklärt frühere Alltagsfotos an einem anderen Wohnort nicht pauschal zu Reisen. Die Mitgliedschaft nach Wiederanalyse und Neustart vergleichen. Die vier Früh-/Spät-Kontrastfälle der ersten Lieferung bleiben Datums-Sensitivitäten. Ihre globalen App-Reisezahlen bleiben ungemessen.

## Lokaler Beleg

- Gepinnter H5-Rechenzeuge erneut ausgeführt: **28/28** beobachtbare Januar-Sollwerte und **vier** Früh-/Spät-Kontraste, dazu **4/4** E30-72-Tests.
- [Neuer Python-Rechenzeuge](../kampagnen/referenz-v2/a154_home_since_witness.py) und [JSON](belege/chatgpt-20261217-A154-NACHTRAG.json): drei Rückkehrfälle mit 18 Datumsvergleichen über UTC und Europe/Berlin zu drei Uhrzeiten, Monatsbelege für Z289 und synthetische R9-Mitgliedschaften. Zweiter Lauf bytegleich. JSON-SHA-256 `083bf8f7ce364dcd7c0973ae724145bb13f52098f197275802301219cd2f994d`.
- Die Prüfungen belegen die Sollwerte und Zeitrechnung. Native Kerntests und Gegenprüfung liegen bei Claude.
