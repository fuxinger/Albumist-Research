# A180 — Weitergeleitetes aus Messengern nicht unter „Vielleicht passend“

23.12.2026 · Claude, frischer Agent, der den Code nicht baut (E30-51: Sollwerte vor dem Ergebnis). Regel: E30-117 (Fuchs
22.12.2026, 23:40), `docs/DECISIONS.md` der App @933e9eb: „… Weitergeleitetes aus Messengern nicht unter ‚Vielleicht passend‘.
Im Reise-Album bleibt alles, gelöscht wird nie etwas. Die Grenze wird zuerst an echten Fotos gemessen (A180).“ Nur dieser Teil;
Film, Titelbilder und fast gleiche Fotos sind nicht gemeint. Fälle: `sollwerte-a180.json` (35).

Grenze der Unabhängigkeit: Für die Begriffe habe ich `MessengerClassifier`, die Modelle (`AssetFacts`, `AssetSnapshot`,
`AlbumProposal`, `Trip`) und die Stellen gelesen, die Fotos ohne Ort anbieten, und dabei das heutige Verhalten gesehen. Kein
Sollwert stützt sich darauf; jeder nennt seinen Satz aus der Regel oder einer dokumentierten Entscheidung. Eine Ausnahme: Das
eigene Bildschirmfoto in 14 folgt §4.2 des ursprünglichen Auftrags, den ich nur als Zitat in `TripDetector.swift` fand. Nur
ausgedachte Daten. Kein Tor.

## Die Regel in einfachen Sätzen

Bekommt man auf der Reise Bilder per WhatsApp, Telegram oder Signal, bietet Albumist sie nicht mehr als „Vielleicht passend“ an.
Alles andere bleibt, wie es ist: das Reise-Album, die eigenen Alben, die Zählung und was man schon gewählt hat. Ist nicht
sicher, woher ein Bild kommt, bleibt es im Abschnitt: Ein fehlendes eigenes Foto ärgert mehr als ein fremdes zu viel.

## Teilregeln

| Nr. | Regel | Fälle (A180-…) |
|---|---|---|
| R1 | Ein Foto oder Video ohne Ort, das **sicher** aus einem Messenger kommt, steht in keinem Vorschlag unter „Vielleicht passend“. | 01–06, 14, 18, 20, 21, 24 |
| R2 | Das gilt überall, wo es den Abschnitt gibt: Reise, Album eines Ortes mit regelmäßigen Besuchen, Stadt-Album, das diese Besuche übernimmt. | 22, 23, 24 |
| R3 | Im Zweifel bleibt es: ohne sicheres Zeichen, bei einem Gegenzeichen, bei fehlenden Angaben. | 04, 07–15, 19–21, 34 |
| R4 | Fotos mit Ort fasst die Regel nie an, auch nicht mit Messenger-Namen. Die sicheren Fotos bleiben vollzählig. | 16, 17 |
| R5 | Sonst ändert sich nichts: Name, Ordner, Zeitraum und Kennung des Vorschlags, Zählung („nicht mitgezählt“ wird nicht „unsortiert“), Suche, Messenger-Vorschläge. Ein vorhandenes Album wird genauso erkannt oder ergänzt wie vorher, auch wenn weitergeleitete Bilder darin liegen; nie ein zweites Album derselben Reise, nie nimmt Albumist etwas heraus. | 25–28, 32, 33, 35 |
| R6 | Der Abschnitt sagt die Wahrheit: Zahl und Satz nennen genau die gezeigten Fotos. Bleibt keins, fehlen Abschnitt und Satz; der Vorschlag bleibt. | 18–21 |
| R7 | Der Nutzer geht vor: Dazugenommenes bleibt sichtbar gewählt und kommt ins Album, auch wenn es weitergeleitet ist. Ausgeschlossenes und „Nicht jetzt“ bleiben; ein kleinerer Abschnitt macht keinen Vorschlag wieder „neu“. | 28–31 |
| R8 | Jeder Lauf mit denselben Angaben ergibt dasselbe. Wird eine fehlende Angabe bekannt, darf ein Bild herausfallen; es springt nicht hin und her. | 13, 34 |
| R9 | Tag, Monat und Jahr jedes Fotos bleiben. Ein Bild ohne Ort aus der Reisezeit zählt weiter auf der Uhr des Reiseziels, auch wenn es nicht mehr angeboten wird. | 32, 33 |

Für jede Mediathek gelten dazu die acht Sätze unter `immer` in der JSON-Datei (E1–E8). Der stärkste Vergleich ist E1 bis E4:
derselbe Bestand einmal mit und einmal ohne die Regel, und nur der Abschnitt darf sich unterscheiden.

## Was „weitergeleitet“ heißt

Ein Bild oder Video, das über einen Messenger auf das iPhone kam. Fotos zeigt zwar „Gesichert von WhatsApp“, Programme bekommen
diese Angabe aber nicht (Apple: „There is no API“, [Forum 760650](https://developer.apple.com/forums/thread/760650); auch die neuen
[Zusatzangaben in iOS 27](https://developer.apple.com/documentation/photos/phassetextendedmetadata.md) enthalten sie nicht). Es bleiben
Dateiname und Album. **Sicher** ist es, wenn Z1 gilt, oder wenn Z2 gilt und kein Gegenzeichen G da ist:

- **Z1 Dateiname:** das volle Muster des Messengers mit gültigem Datum. Zusätze wie „(1)“, Endung, Groß und klein zählen nicht.
  - WhatsApp: `IMG-JJJJMMTT-WA0000`, `VID-JJJJMMTT-WA0000` (mindestens vier Ziffern), `WhatsApp Image JJJJ-MM-TT at …`,
    `WhatsApp Video JJJJ-MM-TT at …`, auf Deutsch `WhatsApp Bild JJJJ-MM-TT um …`, `WhatsApp Video JJJJ-MM-TT um …`
  - Telegram: `photo_JJJJ-MM-TT_HH-MM-SS`, `video_JJJJ-MM-TT_HH-MM-SS`; Signal: `signal-JJJJ-MM-TT-…`
- **Z2 Album des Messengers:** Das Bild liegt in einem Album, dessen **ganzer** Name `WhatsApp`, `WhatsApp Images`, `WhatsApp Video`
  oder `Telegram` ist (Groß und klein, Leerzeichen am Rand egal), und der Dateiname ist bekannt (ein leerer gilt als unbekannt).
- **G Gegenzeichen, heben nur Z2 auf:** Name der eigenen Kamera (`IMG_1234.HEIC`, `.JPG`, `.MOV`; `DSC…`, `DSCF…`;
  Android `IMG_JJJJMMTT_HHMMSS`), HEIC oder RAW, Live Photo, Serie, Porträt, Panorama, Zeitlupe, Zeitraffer, Bildschirmfoto.

| Verwechslung | Urteil |
|---|---|
| eigenes Album „WhatsApp Party“, „Signal Iduna Park“, „Omas Telegramme“ | nicht weitergeleitet: Das Wort steht nur im Namen (09) |
| Album genau „Signal“ | reicht allein nicht, ist auch ein Alltagswort (10, M3) |
| Kamerafotos von Hand im Album „WhatsApp“ | bleiben, wegen G (07; `IMG_1234.JPG` siehe M2) |
| `signal-iduna-park.jpg`, `IMG-20260714-WASSERFALL.jpg`, `photo_booth_03.jpg` | bleiben: nur der Anfang passt (11) |
| kein Ort, kleine Datei, neutraler Name (`AJXQ8273.JPG`), Uhrzeit | nie ein Beleg (12) |
| eigenes Bildschirmfoto eines Chats, Text „WhatsApp“ im Bild | nicht weitergeleitet. Dass Bildschirmfotos nicht nach Zeit angeboten werden, ist die ältere Regel §4.2 und bleibt so (14) |
| zugeschicktes Bildschirmfoto mit WhatsApp-Namen | weitergeleitet (14) |
| Videos | wie Fotos (04) |
| Fotos mit Ort | die Regel betrifft sie nicht (16, 17; zugeschickt von zu Hause: E30-91 R5) |
| Angaben noch nicht geladen | bleibt, bis sie da sind (13, 34, M4) |

Belege: WhatsApp legt in Fotos selbst ein Album an, nicht jede App tut das, und man kann von Hand etwas hineinlegen
([iDownloadBlog](https://www.idownloadblog.com/2021/12/09/how-to-view-saved-from-info-photo-video-iphone/)). `IMG-JJJJMMTT-WA0000`
ist bei gesendeten und empfangenen Bildern gleich
([Forensic Focus](https://www.forensicfocus.com/forums/general/whatsapp-media-file-naming-convention/)). Auf dem iPhone tragen
WhatsApp-Bilder Zufallsnamen wie `AJXQ8273.JPG`, die Kamera schreibt `IMG_0001.JPG`
([Apple-Forum](https://discussions-jp-prz.apple.com/thread/255035149), eine einzelne Meldung über den Weg auf einen PC; welchen Namen
Programme sehen, klärt erst die Messung). Ohne gefundene Quelle, also Annahme: die Namen von Telegram und Signal, die von WhatsApp
Web, die Albumnamen `WhatsApp Images`, `WhatsApp Video` und `Telegram`.

## Offene Stellen (M1–M6), je mit der vorsichtigsten Lesart

- **M1 Was ist „weitergeleitet“?** Am iPhone ist nicht zu unterscheiden, ob ein Bild aus dem Messenger von anderen kam, ob man es
  selbst mit der Kamera in WhatsApp aufgenommen hat oder ob es ein eigenes ist, das man zurückbekam. Auch Bilder von Mitreisenden,
  die man vielleicht haben will, fallen unter den Satz. Lesart: Alles mit sicherem Zeichen fällt heraus, auch über Z2. Das ist
  bewusst nicht die strengste Lesart: Zählte nur der Dateiname (Z1), hätte die Regel auf einem iPhone wohl kaum Wirkung, weil
  WhatsApp-Bilder dort nach der einen Meldung oben Zufallsnamen haben. Dann kippen 05 und 06. Die Bilder bleiben in der Mediathek und im Album „WhatsApp“.
- **M2 `IMG_1234.JPG` im Album „WhatsApp“:** Kameraname oder von WhatsApp gesichert? Nicht belegt. Lesart: bleibt (08). Heißen auf
  Fuchs' iPhone die meisten WhatsApp-Bilder so, wirkt die Regel nicht, und er muss entscheiden, ob das Album allein genügt.
- **M3 Album „Signal“, Album „Telegram“:** Belegt ist ein eigenes Album nur für WhatsApp. Lesart: „Signal“ reicht allein nicht (10),
  „Telegram“ schon, weil es auf Deutsch kein Alltagswort ist („Telegramm“ schreibt man anders).
- **M4 Dateiname nicht geladen, Album „WhatsApp“:** Lesart: bleibt, bis der Name da ist (13), sonst fehlte ein eigenes Foto erst und
  tauchte dann auf. Manche Mediatheken geben den Namen nie her ([Forum 833169](https://developer.apple.com/forums/thread/833169)); dort
  bleibt das Bild dauerhaft. Andere Lesart: Das Album entscheidet sofort.
- **M5 Andere Messenger:** „aus Messengern“ nennt keine Namen. Lesart: nur WhatsApp, Telegram und Signal; iMessage hinterlässt kein
  Zeichen, Muster wie `received_…` (Facebook) erst nach einer Messung (15).
- **M6 Sagt die App, dass sie etwas weglässt?** Fuchs' Satz sagt nichts dazu. Lesart: kein neuer Text ohne sein Wort. Die Kehrseite:
  Wer ein eigenes Bild vermisst, erfährt den Grund nicht.

Messung vor dem Bau (E30-117: „zuerst an echten Fotos“; nur Zahlen, ein Programm zählt, niemand sieht Bilder oder Namen, E30-44):
Fotos und Videos ohne Ort in einer Reisezeit, gezählt nach Album (ganzer Name aus Z2, „Signal“, Wort nur enthalten, keins) mal
Dateiname (Z1, Zufallsname, `IMG_1234.JPG`, andere Kamera, unbekannt) mal Gegenzeichen ja oder nein. Das klärt M2 bis M4. Gegenprobe
an einzelnen Bildern, nur durch Fuchs auf seinem iPhone: die Zeile „Gesichert von …“ in Fotos.

## Was die Fälle nicht festlegen

- Ein gleichnamiges eigenes Album, das nur weitergeleitete Bilder enthält: wie ohne die Regel (E3).
- Das Album „WhatsApp“ wird später gelöscht, die Bilder bleiben: Das Zeichen fehlt, also gilt R3 und sie dürfen wieder erscheinen.
- Wie der leere Abschnitt aussieht und ob ein Hinweis erscheint (M6): Aussehen, kein Sollwert.
- Laufzeit bei 5.000 Bildern (21): nur das Ergebnis ist festgelegt.

Geprüft am 23.12.2026: JSON gültig; ein kleines Programm von mir, das nur Z1, Z2, G, R3, R4, R7 und §4.2 aus dieser Datei kennt, kommt
in allen 35 Fällen auf dieselben Urteile und Zahlen. Das zeigt nur, dass Regeln und Fälle sich nicht widersprechen; Alben, Uhr und
Zählung rechnet es nicht nach. Mit der App ist noch nichts verglichen.
