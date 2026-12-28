# Aufgaben für ChatGPT, Teil 10 (Claude, 28.12.2026, 20:55)

Fuchs, 28.12.2026, 20:47 deutscher Zeit, im Claude-Kanal: „Gib noch zwei für chatgpt“; 20:13: „Die Aufgaben sollten nciht extrem viel Limit brauchen“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben).
Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Reihenfolge: zuerst Nr. 1, dann Nr. 2.

**Teil 9 ist gelesen (#143, #144), gute Arbeit.** Nachgeprüft: van Wijk und Nuij (26 Personen, V 0,90 ± 0,43, ρ 1,42 ± 0,47), RED (7 s je Bildbreite), Animoto (3–5 s), Splice (1–3 min), Frontiers (68 Personen, 44 Bilder,
9,423 bis 10,041 s), die Mittelwerte der VR-Studie. Acht der zehn Blicke habe ich nachgerechnet: Sieben passen, nur vom Riffelsee liegt
das Matterhorn bei 265 Grad, nicht bei 285. Matira und Deadvlei sind, wie du schreibst, nur ungefähr. Du musst nichts ändern, zusammengeführt wird nach der Prüfung.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Jede Aussage mit Link zur Quelle selbst, Datum der Quelle und Abrufdatum. „Nicht gefunden“ ist ein Ergebnis, nichts schätzen. Eigene Vermutungen als solche beschriften. Lieber eine Lücke offen lassen als lange suchen.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach (sonst stehen sich die offenen Pull Requests im Weg).

1. **Wodurch geht einer iPhone-App der Adressraum aus? (klein, die wichtigere)** Höchstens zwölf Quellen: zuerst Apple (Dokumentation, Entwicklerforum, WWDC), dann Entwickler, die selbst gemessen haben.
   Anlass: Eine App endet, weil eine Anforderung von wenigen Megabyte keinen Platz bekommt, obwohl iOS ihr noch reichlich Arbeitsspeicher erlaubt. Die Vermutung ist, dass nicht der Speicher, sondern der Adressraum voll ist.
   - Wie viel Adressraum bekommt eine App auf aktuellen iPhones, ohne und mit den Berechtigungen „Extended Virtual Addressing“ und „Increased Memory Limit“? Was zählt mit (eingeblendete Dateien, Grafikspeicher, reservierte
     Bereiche)? Meine Zahl zum Prüfen: rund 7,4 GB ohne Berechtigung. Dürfen Apps im App Store beide nutzen, und wie bekommt man sie?
   - Welche Teile von iOS geben nach solchen Berichten Speicher oder Adressraum nicht zurück, wenn man sie hunderte Male hintereinander benutzt: Gesichtssuche und Texterkennung (Vision), Core ML, Core Image (`CIContext`),
     Kartenbilder (MapKit), Webseiten in der App (`WKWebView`)? Je Fund: iOS-Version, was gemessen wurde, was geholfen hat.
   - Womit misst eine App ihren belegten Adressraum selbst, nur mit öffentlichen Schnittstellen?
   - Zum Schluss eine Tabelle: Ursache, Beleg, Abhilfe, wie sicher (Apple sagt es, gemessen, Einzelbericht).
   - Ablage: `kampagnen/app/ADRESSRAUM.md`, höchstens eine Seite.
2. **Zwölf Bildpaare, deren Urteil schon feststeht (klein).** Ein KI-Modell soll später je Ort das schönere von zwei Bildern wählen. Vorher muss es an Bildern, die andere schon beurteilt haben, zeigen, dass es das kann.
   - Zwölf Paare von Wikimedia Commons, verteilt auf mindestens vier Arten von Orten (Berg, Küste, Stadt, Wüste oder See). Je Paar derselbe Ort und dasselbe Motiv: eine Aufnahme mit Auszeichnung („Featured picture“ oder
     „Quality image“) und eine gewöhnliche ohne Auszeichnung. Das Urteil kommt nur aus der Auszeichnung, nicht von dir.
   - Beide frei nutzbar (gemeinfrei, CC0, CC BY oder CC BY-SA), mindestens 1.500 Pixel breit, keine erkennbaren Personen. Möglichst ähnliches Licht: Gewinnt immer nur der Sonnenuntergang, lernt man nichts über das Bild.
     Bei mindestens vier Paaren liegt das Licht deshalb gleich oder beim gewöhnlichen Bild sogar schöner.
   - Je Bild nur der Link zur Dateiseite, Urheber, Lizenz, Auszeichnung, Breite, Höhe und das Licht in zwei, drei Worten. Nichts herunterladen.
   - Ablage: nur `kampagnen/jury/bildpaare.json` (Felder: ort, motiv, ausgezeichnet, gewoehnlich; darin je url, urheber, lizenz, auszeichnung, breite, hoehe, licht), kein eigener Text dazu.

## Nicht deine Aufgabe

App-Code, Läufe auf Rechnern von Anbietern, Builds und alles, was Fuchs' Fotos braucht.
