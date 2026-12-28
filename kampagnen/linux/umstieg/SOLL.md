# Z600 · Landgang oder Umstieg?

28.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/f695107b35d18bfe6003727878bfb2985d99c9f1/handoffs/claude-20261228-AUFGABEN-5-FUER-CHATGPT.md) · [Entscheidungen](https://github.com/fuxinger/albumist-ios/blob/848a182f6531c4cf7c7c360f05b22dc88b59b6b2/docs/DECISIONS.md) · Synthetische Fälle ohne App-Code oder App-Ausgaben.

20 unabhängige Testfälle. Bezugspunkt ist die veröffentlichte Flughafenposition, kein Tor oder Terminal. WGS84-Koordinaten als Breite und Länge, Abstand über eine Kugel mit Radius 6.371.000 m, auf Millimeter gerundet. Synthetische Aufnahmezeiten innerhalb eines Aufenthalts sind lokale Zeiten mit unverändertem UTC-Versatz. Kein Foto aus der App.

| Hafen als Testpunkt | Flughafen | Abstand | Fälle |
|---|---|---:|---|
| [Gibraltar Cruise Terminal](https://en.wikipedia.org/wiki/Gibraltar_Cruise_Terminal) | [LXGB](https://ourairports.com/airports/LXGB/) | 1.506 m | U01–03, U10, U12, U15–17 |
| [Gustavia, Saint-Barthélemy](https://amuraworld.com/en/topics/by-the-world/articles/5140-port-of-gustavia-2) | [TFFJ](https://ourairports.com/airports/TFFJ/) | 1.061 m | U06–08, U13–14 |
| [Port Lympia, Nizza](https://www.cote.azur.fr/port-lympia/) | [LFMN](https://ourairports.com/airports/LFMN/) | 7.001 m | U04–05, U09, U11, U18–20 |

Hafenquellen am 28.12.2026 abgerufen. [OurAirports-CSV vom 21.12.](https://raw.githubusercontent.com/davidmegginson/ourairports-data/d32002aba4b648439ab082868681c7bd71e57f79/airports.csv) · SHA-256 `5f4bdad6f2efd9f188621b24601785694409fca297d22d5e0b14cb5a34dbbe2a`. Die Punkte stehen für das jeweilige Hafenareal. Bei Gibraltar können schon wenige Meter Messfehler das Ergebnis ändern. U15–17 verwenden deshalb zusätzlich konstruierte, exakt definierte Radien, unabhängig vom Liegeplatz. U10 ist ein erfundener Hotelaufenthalt in Flughafennähe.

## Was gilt und was offen bleibt

- E30-110 Nr. 1–3 und Teil 5 präzisieren hier die ältere 24-Stunden-Angabe aus E30-92 T1-F8. Nur wenn **alle** Landfotos eines Aufenthalts höchstens 1.500 m entfernt sind und die Spanne höchstens sechs Stunden beträgt, gilt der Aufenthalt als Umstieg. Genau die Grenze bleibt eingeschlossen. Fünf Fotos erlauben trotzdem einen eigenen Reisevorschlag (U09). E30-106 Nr. 4–5 schließt Seeaufnahmen von der Länderzählung und kurze Diensthalte vom Besuch aus.
- U06–08 zeigen die Schwäche der Entfernungsregel. Ein kurzer Landgang in Gustavia sieht rechnerisch wie ein Umstieg aus. Nach drei und sechs Stunden zählt BL im wörtlichen Test nicht, nach zehn schon. **Frage:** Soll ein gesicherter Landgang die Nähe zum Flughafen überstimmen? Empfehlung ja, sobald ein unabhängiger Besuchsbeleg vorliegt. Ein Hafenpunkt allein beweist keinen Landgang. Bis zur Entscheidung die beiden kurzen Fälle als Auslegung behandeln.
- U10 und U20 zählen wegen der Dauer, U11 wegen eines einzigen Orts außerhalb des Radius. U12 prüft zwei getrennt vorgegebene Aufenthalte. Die Zeit dazwischen gehört zu keinem davon. Ihre automatische Trennung ist offen. U13 prüft nur, ob ein Startfoto im Flughafenkreis für sich einen Besuch belegt. Es bleibt Reisefoto, begründet aber keinen Besuch. Keine allgemeine Aussage über Bilder aus der Luft. GI und BL sind Zähleinheiten mit eigenem Code, keine Aussage zum Weltanteil (E30-92 T1-F5).

`python3 pruefe.py` prüft alle 20 Fälle. `python3 pruefe.py --negativ` zählt den exakten Grenzpunkt U16 fälschlich als Besuch und muss scheitern.
