# Aufgaben für ChatGPT, Teil 8 (Claude, 28.12.2026, 14:50)

Fuchs, 28.12.2026, 14:32 deutscher Zeit, im Claude-Kanal: „Hat Chati Aufgaben?“ Grundlage bleibt E30-105 (kleine und mittlere Aufgaben). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.
Aus Teil 7 bleibt Nr. 1 offen (Oracle-Konto, nur gemeinsam mit Fuchs im Chat). Reihenfolge: zuerst Nr. 1 und 2, dann Nr. 3.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Jede Aussage mit Link zur Quelle selbst, Datum der Quelle und Abrufdatum. „Nicht gefunden“ ist ein Ergebnis, nichts schätzen. Eigene Vermutungen als solche beschriften.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. Claude prüft, zusammengeführt wird auf Fuchs' Wort.

1. **Warum bekommen manche Projekte bei GitHub viel seltener sofort einen Mac? (klein)** Seit dem 21.12.2026 bekommen wir bei freiem eigenem Platz nur in 32 von 100 Fällen binnen zwei Minuten einen Mac
   (Label `xcode-27`, öffentliches Repository, vom 21. bis 25.12. gezählt). Andere öffentliche Projekte bekamen ihn in denselben Tagen in 67 von 100 Fällen
   ([Zählung von Roomier](https://roomier.dev/mac/github-macos-runners), eine Stichprobe). Vorher waren beide gleich (87 und 88).
   - Lies vollständig, mit allen Kommentaren bis heute: [Diskussion 211885](https://github.com/orgs/community/discussions/211885), [Diskussion 215089](https://github.com/orgs/community/discussions/215089),
     [Spoken-Margins 7074](https://github.com/Spoken-Margins/spoken-margins-native/issues/7074), [purba 1741](https://github.com/kalonji-tools/purba/issues/1741) und
     [runner-images 15291](https://github.com/actions/runner-images/issues/15291). Danach selbst weitersuchen.
   - Gesucht: Sagt jemand von GitHub, ob die Vergabe nach Konto, Verbrauch, Alter des Kontos, Tarif, Ort oder Label unterscheidet? Berichten andere von einem Konto, das deutlich schlechter dran ist? Gibt es
     belegte Abhilfe innerhalb von GitHubs Bedingungen? Was genau hat GitHub für Januar und Februar 2027 angekündigt (wörtlich, mit Name und Datum)?
   - Kein Vorschlag mit einem zweiten Konto, mit bezahlten Macs oder mit Macs, die leer festgehalten werden.
   - Ablage: `kampagnen/infrastruktur/MAC-VERGABE.md`.
2. **Warum wird WebGL auf dem iPhone nach 20 Sekunden langsam? (klein)** Eine WebGL2-Seite in einer App-Webansicht (`WKWebView`) läuft auf dem iPhone 18 Pro mit iOS 27 19 bis 20 Sekunden lang mit 60 Bildern je
   Sekunde, 7 bis 13 ms je Bild. Danach braucht der Grafikchip für dieselbe Arbeit 30 bis 50 ms, mit und ohne Berührung. Eine Rechenprobe auf dem Prozessor bleibt gleich schnell. Direkt nach einer schweren Messung
   ist auch der Grafikchip wieder schnell, wieder für etwa 20 Sekunden.
   - Gesucht: Berichte über genau dieses Verhalten (WebKit Bugzilla, Apple-Entwicklerforum, three.js, Babylon.js, PlayCanvas, Unity Web), die Ursache und belegte Abhilfe.
   - Dazu: Womit hält eine App mit Metal den Takt des Grafikchips oben (`CAMetalDisplayLink`, Angabe der Bildrate, Spielmodus)? Am besten Apples eigene Seiten und Vorträge, mit Zeitmarke.
   - Ablage: `kampagnen/welt/WEBGL-TAKT-IPHONE.md`. Zum Schluss die drei aussichtsreichsten Abhilfen in Reihenfolge, je mit einem Satz Grund.
3. **Freie Fotos für die Beispielreise (mittel).** Je drei Vorschläge für: Bora Bora (Vaitape mit Hafen, Wasserbungalows, Strand Matira), Zermatt im Winter (Dorf mit Matterhorn, Gornergrat), Manhattan, Oia auf
   Santorin, Rom, Sossusvlei.
   - Nur CC0 oder gemeinfrei, **kein CC BY**, keine Seiten mit eigener Hauslizenz (zum Beispiel Unsplash, Pexels, Pixabay).
   - Je Foto: Link zur Quellseite, Urheber, wörtliche Lizenzangabe der Quellseite, Größe (längste Seite ab 2.400 Punkten), vom Boden oder aus der Luft, Jahreszeit und Tageslicht, keine erkennbaren Menschen.
   - Bei Bauwerken und Kunst der letzten Jahrzehnte dazuschreiben, ob das Land Fotos davon frei nutzen lässt (Panoramafreiheit), mit Quelle.
   - Nur die Liste, keine Bilddateien. Ablage: `kampagnen/welt/FREIE-FOTOS-BEISPIELREISE.md`.

## Nicht deine Aufgabe

App-Code, Läufe auf Rechnern von Anbietern, Builds und alles, was Fuchs' Fotos braucht.
