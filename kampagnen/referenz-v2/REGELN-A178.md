# A178 — Kein Orts-Album, wenn alle seine Fotos schon in Reise-Alben liegen

23.12.2026 · Claude. Sollwerte vor dem Bau in der App (E30-51). Ausgang: `REGELN-A177.md`, diese Referenz @5f3d3fd. Nur
ausgedachte Daten, kein Tor. Quelle ist der Wortlaut in der Aufgabenliste (E30-116), kein App-Verhalten. Grenze der
Unabhängigkeit: Derselbe Strang baut danach die App und hatte `AlbumMatcher` und `ProposalCuration` schon gelesen.

E30-116 (Fuchs 22.12.2026, 21:25 „Nein wenn die Orts reisen nach Datum getrennt sind würde ich nicht auch noch ein ganzes Album
von dem Ort anlegen“, 21:27 „Ja“ auf den ausformulierten Satz) ersetzt F-30 aus E30-91 und schließt Stelle 1 in `REGELN-A177.md`.

| Regel (Wortlaut) | bisher | jetzt | Ort |
|---|---|---|---|
| „gleich wie viele Reisen“ | Fund nur bei genau zwei Reisen, ab drei gezählt, eine ohne Urteil | Fund ab einer Reise | `outcome_compare` `E116_PLACE_OF_TRIPS_OPEN_*`, `lifecycle_compare` `E116_PLACE_OF_TRIPS_IN_SELECTION` |
| „auch wenn eine Reise nur zum Teil dort war“ | galt schon | unverändert, eigener Test | beide |
| „Gilt für Städte und Regionen“ | nur Städte | jeder Ort feiner als ein Land (Bundesland bis Sehenswürdigkeit) | `is_place`, `PLACE_LEVELS` |
| „Länder-Alben, die der Nutzer selbst einschaltet, sind nicht gemeint“ | nicht gemeint | unverändert, eigener Test | beide |
| „nur, wenn es Fotos hält, die zu keiner Reise gehören“ | galt schon | ein Foto ohne Reise genügt | beide |
| „Bestehende Alben bleiben unberührt“ | – | ein zurückgehaltener Vorschlag (`withheld`) ist kein Vorschlag und kein Fund | `outcome_compare` |
| die Ausnahme bei der Gratis-Zählung entfällt | kein Sollwert | kein Sollwert nötig: Ohne Orts-Album gibt es nichts auszunehmen | – |

Gewählte Lesart: Eine Reise, zu der der Nutzer „Nicht jetzt“ gesagt hat, zählt hier als Reise („zu keiner Reise gehören“).
Der Wortlaut „schon in Reise-Alben liegen“ ließe auch das Gegenteil zu. Umkehrbar; der Fragen-Strang trägt die Lesart mit
(23.12.2026).

## Punkt 16 aus E30-90 (gleichnamige eigene Alben)

Die Sollwerte stehen seit A177 (`P16_…`, `test_own_recommendation_per_world`). Geändert ist nur die Form des neuen Namens
(`with_period`), bevor der erste Code dafür geschrieben war: A177 verlangte den ganzen alten Namen und dahinter den Zeitraum. Das
passt nicht zum Beispiel aus T3-F2: Eine Reise heißt in der App „Lissabon, Mai 2024“, das neue Album „Lissabon, 10.–12. Mai 2024“.

| Fall | richtig | falsch |
|---|---|---|
| der Name nennt schon den Monat | die Tage stehen an seiner Stelle | Monat und Tage hintereinander nötig, oder gleicher Name |
| der Name hat keinen Zeitraum | Name plus Zeitraum mit Jahr | „Rom (2)“ |
| der Name nennt seinen Zeitraum schon so genau es geht („4. Mai 2024“, „2024“), oder auch der Name mit Zeitraum ist vergeben | eine Zahl in Klammern dahinter | ein vergebener Name |

Die Zahl in Klammern steht in keiner Regel; sie ist gewählt, weil kein neues Album einen vergebenen Namen tragen darf.

## Ergebnis (23.12.2026)

App-Stand `d7c8d115` (PR #219, mit main 933e9eb), `vergleiche.sh` mit den Startwerten 1-120, Linux, 17 Minuten samt Bau, Liste der
bekannten Funde leer: Urteil OK.

| Vergleich | bestanden | Abweichung | nicht im Vertrag | ungemessen |
|---|---|---|---|---|
| Grenzfälle | 24 | 0 | – | 7 |
| Alben | 6 | 0 | – | 0 |
| Anlegen und Rückgängig | 84 | 0 | 36 | 0 |
| späte Fotos | 21 | 0 | 99 | 0 |
| Inhalte (Wege) | 335 | 0 | – | 385 |

Vorher (`LAUF-A177.md`, 1-411): 28 von 155 Mediatheken wichen beim Anlegen und Rückgängig ab, 61 von 411 bei den Inhalten, alle nur
wegen dieser Regel. Damit ist F-30 erledigt und der Eintrag „A178“ in `bekannt.json` gelöscht; ein Orts-Album nur aus Reisen ist
wieder ein Befund. Die 411 festen Mediatheken laufen sonntags.
