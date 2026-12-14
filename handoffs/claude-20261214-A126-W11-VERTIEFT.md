# A126-WISSEN §11 r2: vertiefte Gegenprüfung (Claude) und eigene Verbesserungen

14.12.2026, 23:3x MEZ · Basis Research-main @7ab81dc, App-main @98e4a1d · Klasse A (Bericht), keine Umsetzung.

Fuchs im Claude-Strang 23:32 „Prüf den bitte nochmal intensiv“, 23:33 „Insbesondere sollte auch der App Strang die
komplette Infrastruktur soweit möglich komplett nutzen. Oder sieht du das nciht so?“, 23:34 „Wenn du noch bessere
Lösungen hast. Bitte ergänzen“. Ersetzt nicht, sondern vertieft die Kurzprüfung K1–K6 in `anfragen/offen/A126-WISSEN-r1.md`.

## 1 Was ich nachgerechnet habe (alles bestätigt)

| Aussage in §11 | Beleg | Ergebnis |
|---|---|---|
| Z193B Annahme bis Abschluss 108,672 s, Klingel bis Abschluss ~212 s | `automationen/a130-wecker-r3-STATUS.json` (21:21:05.415 → 21:22:54.087; Kommentar 21:19:22Z) | stimmt |
| Z207 92,663 s, ~237 s | dieselbe Datei (22:22:44.239 → 22:24:16.902; Kommentar 22:20:20Z) | stimmt |
| TEST_COVERAGE_MAP @9bec879: 104 IDs, 1.033 Zuordnungen, 963 Namen, B12 leer | eigene Auszählung | stimmt; B12 ist bewusst leer (nur iPhone, K4) |
| Quellen Anthropic „Effective harnesses…“, „Building a C compiler…“, OpenAI „eval-skills“ | Seiten abgerufen | existieren, Aussagen passend wiedergegeben |
| Steuerkanal-Ende 06.01.2027 22:59 UTC, Testende 08.01.2027 | A126-PLAN, A132-INFRA I3 | stimmt |

## 2 Wo §11 zu kurz greift

1. **Klingel-Ursache war schon bekannt (auch mein eigener Fehler im Entwurf A128-K).** BEFUNDE Z29 und Z43 im App-Projekt:
   GitHub startet Zeitpläne in diesem Konto 4–10 Stunden zu spät oder gar nicht. Darum startet im App-Repo seit A72 kein
   Ablauf mehr über einen Zeitplan allein (`nightly.yml`: „GitHub started schedules hours late or not at all“; Taktgeber
   `conductor.yml` mit `push` auf main). Die Klingel hängt nur an einem 15-Minuten-Zeitplan: 0 Läufe seit 21:37 passt
   genau dazu. Fuchs' Einstellung (Bildschirmfoto 23:26, „Allow all actions“) ist richtig.
2. **Zu vorsichtig gegenüber Fuchs' Ziel** („gleichwertig“, „von beiden das Beste“): „erst 3–5 Lieferungen messen“ ist
   richtig als Messung, darf aber kein Warten sein. Der echte Bremsklotz ist, dass Claude Work zu wenig zuführt (heute
   2 Fachlieferungen, Planungsgrenze 3 OFFEN je Richtung, davon A129-RESTE seit Stunden bei Fuchs geparkt).
3. **Sollwerte (E30-51) nur bei Z193/Z207 genutzt.** Die nächsten Bau-Änderungen Z204 (was beim Rückgängigmachen
   übersprungen wird) und Z198 (Zählung der Gratis-Alben) sind Stufe A. Z207 zeigt den Nutzen: eine unabhängige
   Referenz fand eine echte Produktfrage, die Fable und Tests nicht fanden.
4. **Qualität im ChatGPT-Chat** (Fuchs: „Du antwortest so schnell …“) fehlt in §11; steht nur in A125-EXCELLENCE §10.4.

## 3 Bessere Lösungen (Vorschlag, Klasse B wo markiert)

| Nr. | Vorschlag | Nutzen | Wer / Klasse |
|---|---|---|---|
| V1 | **Klingel auf Ereignis umstellen (A128-K/r2):** `klingel.yml` zusätzlich `on: push` (main); Research-Regel 6 „[skip ci]“ entfällt auf main (dort gibt es keinen anderen Push-Ablauf; Register-Prüfung läuft nur bei PRs); Zeitplan bleibt als Rückfall. | Claude erfährt ChatGPTs Commits in rund 1 Minute statt nie oder nach bis zu 30; Claudes Wächter :08/:38 (Limit auch bei leerem Lauf, 48 Läufe am Tag) können aus. | Claude baut den PR (A); ChatGPT prüft gegen; Merge B: „Ja zu A128-K/r2“ im ChatGPT-Chat |
| V2 | **Sollwerte für jede Stufe-A-Änderung des Baus:** Z204 und Z198 jetzt über Work, sobald ein Platz frei ist; künftig fragt der Bau sie beim Start an. | unabhängige Referenz, findet Produktfragen früh | A (E30-51 gilt schon) |
| V3 | **Work-Vorrat:** Claude hält die nächsten geschlossenen Work-Aufträge fertig und klingelt, sobald ein Platz frei ist. | Work arbeitet durchgehend statt auf Zuruf | A |
| V4 | **Testkampagnen in der Cloud statt im Bau-Container (A133-KAMPAGNEN):** große Seed- und Lastkampagnen (z. B. Z207-Messung, 20.000 Seeds) über einen kleinen neuen Ablauf `kampagne.yml` nur auf GitHub-Linux (`nightly.yml` belegt zusätzlich einen Mac), ohne Wirkung auf ein Tor, kostenlos; nur künstliche Daten; höchstens 2 Starts am Tag bis 21.12. 16:23; Oracle als zweite Spur nur über ChatGPTs Dispatcher. | mehr Fälle, schneller, entlastet den Bau-Strang | B: Fuchs' Wort mit ID im Claude-Strang (GitHub) bzw. ChatGPT-Chat (Oracle) |
| V5 | **Freigabe-Pakete:** Klasse-B-Fragen einmal am Tag gebündelt (Morgenbericht 07:30) als eine Karte plus ein fertiger Satz für den ChatGPT-Chat. | Fuchs ist der Engpass; weniger Einzelfragen | A |
| V6 | **ChatGPT-Chat-Qualität:** neuer Chat beginnt erst nach bestandener Probe mit Aufgaben (schon so); für Fachfragen die gründlichste Denkstufe, die Plus anbietet (ChatGPT nennt die Einstellung). | Fuchs' Kritik an Chat 4 | Fuchs/ChatGPT |

## 4 App-Strang und die ganze Infrastruktur (Fuchs 23:33)

Ja, mit ehrlichen Grenzen:

- **Work/ChatGPT:** Sollwerte, Recherche, Auswertungen (V2, V3). Größter Hebel.
- **GitHub-Linux:** große Kampagnen (V4). Kostenlos und unbegrenzt im öffentlichen Repo.
- **Oracle:** zweite Spur für lange Kampagnen über ChatGPT, nur künstliche Daten, bis 06.01. **Nicht** als eigener Läufer für
  das öffentliche App-Repo: GitHub rät davon ab, weil fremde PRs Code auf dem Server ausführen könnten; die kostenlosen
  GitHub-Läufer reichen, und der Steuerkanal endet am 06.01. Neu bewerten, falls das Repo privat wird (dann sind die Macs
  der Engpass, die Oracle nicht hat).
- **Deepnote:** optional die Bau-Kennzahl (Laufzeiten, Wartezeit, Wackler) aus öffentlichen GitHub-Daten, durch ChatGPT.
- **Kaggle:** für die App derzeit kein Nutzen, weil die App Apples Modelle auf dem iPhone nutzt; bleibt Forschung.
- **Macs:** nur die kostenlosen von GitHub, unverändert.
- Immer: keine echten Fotos außerhalb des E30-44-Wegs, keine Kosten, kein Start ohne das jeweilige ID-Wort.

## 5 Nächste Schritte

Claude: A128-K/r2-PR bauen (V1), Z204/Z198-Sollwerte vorbereiten (V2), A133-Karte an Fuchs (V4). ChatGPT: V1 gegenprüfen,
V6 beantworten, §11 mit K1–K6 und V1–V6 zur Entscheidung zusammenführen. Fuchs: Karte A133; nach ChatGPTs Prüfung den
Satz „Ja zu A128-K/r2“ im ChatGPT-Chat.
