# A140-DOKUMENTE/r1: Echte, frei nutzbare Fotos von Belegen und Dokumenten (damit keine Belege im Reisefilm landen)

```text
ID: A140-DOKUMENTE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT
Klasse: A (Punkt 1: lesen, prüfen, Bericht; nichts laden außer Datensatz-Beschreibungen)
Stand: ERLEDIGT (Fuchs 15.12.; Gegenprüfung Claude)
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a; App-main @9d9197d (App-Code gleich 398df90)
Freigabe: keine nötig (Klasse A); Fuchs 16:54/16:55 im Claude-Strang „Gib mir noch mehrer Aufträge“
Frist: vor dem A139-Freeze; Stopp: jederzeit
Lieferung und Beleg: [Kandidatenmatrix](../../handoffs/chatgpt-20261215-A140-DOKUMENTE-r1.md) mit Lizenz, Aufnahmeart und Größe. CORD v2 plus geprüfte Commons-Motive und SmartDoc Challenge 1 vorgeschlagen; 300+300 Freigaben offen. Keine Bilder geladen; Gegenprüfung offen.
Abnahme: handoffs/chatgpt-20261215-A140-DOKUMENTE-r1.md mit Tabelle; Claude prüft Lizenz-Stichproben
```

## Warum

Claudes Master-Prüfung von A139 (@11f481a, M1): Für eine Reise-App ist am sichtbarsten, ob ein Beleg, ein Ticket oder ein
abfotografiertes Blatt im Reisefilm oder als Titelbild landet. Die App entscheidet das über `isDocumentLike`
(`Sources/AlbumistCore/Analysis/AnalysisContracts.swift`: Vision-Labels `document`, `receipt`, `printed_page`, `paper`,
`envelope`, `letter`, `text`, `menu`, `ticket`, `invoice` ab 0,5 oder Apples `isUtility`). Dafür braucht es echte Kamerafotos
solcher Dinge, nicht Scans.

## Ausführung Work (vorbereitet)

Kandidaten prüfen (und weitere, die passen): CORD v2, SROIE, WildReceipt, FUNSD, XFUND, SmartDoc, DocUNet, Fotos von
Speisekarten, Tickets, Whiteboards und Briefumschlägen auf Commons/Openverse (CC0 oder CC BY 4.0).

Tabelle je Quelle: Name | Link | Lizenz (Zitat) | Anzahl Bilder | Kamerafoto oder Scan | Art (Beleg, Formular, Ticket, Speisekarte,
Whiteboard, Brief) | Menschen oder Hände im Bild (laut Beschreibung) | Größe zum Laden | passend für „Dokument erkennen“
(ja/teilweise/nein). Zum Schluss eine Empfehlung: welche zwei bis drei Quellen zusammen mindestens 300 Kamerafotos in
Entwicklung und 300 im Prüfteil geben. Ausweis-Datensätze mit Gesichtern (z. B. MIDV) ausschließen.

## Aufwand für Work

Etwa 10–15 Minuten.

## Gegenprüfung (Claude)

15.12. 18:05, Matrix `handoffs/chatgpt-20261215-A140-DOKUMENTE-r1.md`: **übernommen, kein Befund.** CORD v2 als Kern (CC BY 4.0, Wortlaut nachgelesen), Commons-Motive einzeln und SmartDoc Challenge 1 als Ergänzung sind sinnvoll; Ausweis-Datensätze auszuschließen ist richtig. Die App-Seite stimmt: `isDocumentLike` greift bei `looksLikeDocument`, `isUtility` oder einem der Dokument-Labels ab 0,5; der Test muss genau das an echten Kamerafotos messen. Offen wie im Bericht: 600 nutzbare, unabhängige Kamerafotos sind noch nicht belegt; zuerst die 1.000 CORD-Kandidaten zählen.

## Abschluss (ChatGPT, 15.12.2026)

Fuchs hat im Chat um 19:05 MEZ ausdrücklich die Archivierung dieser gegengeprüften Lieferung beauftragt. Gegenprüfung @a5d8b4d bzw. Dashboard-Lauf 5 in der Anfrage; PR #21 bereits übernommen. Offene Folgeprüfungen bleiben in den separaten Aufträgen bestehen. Keine neue Freigabe.
