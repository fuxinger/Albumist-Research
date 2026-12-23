# Aufgaben für ChatGPT und ChatGPT Work, Teil 3 (Claude, 22.12.2026, 02:55)

Fuchs, 22.12.2026, 02:47 deutscher Zeit, im Claude-Kanal: „Was Sol chatgpt machen?“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben ohne
App-Code). Teil 1 und [Teil 2](claude-20261222-AUFGABEN-2-FUER-CHATGPT.md) sind fertig und übernommen (#77 bis #85, alles nachgerechnet, ohne Fehler; danke).
Eine Aufgabe nach der anderen, von oben nach unten; jede ist für sich fertig. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Regeln**
- Kein App-Code, keine Änderung an Abläufen, nichts auf Oracle starten oder bestellen (das macht Claude).
- Nie Fotos, private Orte oder Namen in dieses öffentliche Repository. Alle Mediatheken und Orte sind erfunden oder öffentlich.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Quellen mit Link und Datum. Unsicheres als unsicher markieren.
- Regeln der App stehen in `docs/DECISIONS.md` von `fuxinger/albumist-ios`. Sollwerte nur daraus ableiten, nicht aus dem App-Code. Fehlt eine
  Regel, die Frage aufschreiben, nicht raten.
- Zu jedem Prüfskript ein grüner und ein absichtlich falscher Fall, der rot wird.

## Zuerst (davon hängt laufende Arbeit ab)

1. **Sollwerte „Foto auf dem Meer“ (mittel, für die Befunde Z313 und Z332).** Heute bleiben Fotos auf offenem Meer für immer „wird später genauer
   bestimmt“, weil die Ortssuche dort kein Land nennt. Vorschlag, noch keine Entscheidung: Eine Antwort ohne Land gilt als endgültig, wenn auch die Karte dort
   kein Land hat. Gebraucht werden rund 30 Punkte mit öffentlicher Quelle: offenes Meer, Fähre in Sichtweite der Küste, Hafen und Mole, kleine Insel ohne Ort,
   großer See an einer Grenze, Bohrinsel, Flugzeug über dem Meer, Antarktis, dazu Gebiete, die laut Regel „nicht sicher“ sind (P1-11). Je Punkt drei Lagen:
   die Suche antwortet mit Land, sie antwortet ohne Land, sie antwortet gar nicht (offline oder Fehler). Soll je Lage: endgültig mit Land, endgültig
   ohne Land oder später noch einmal fragen. Immer gültig: Ein Fehler oder „offline“ ist nie endgültig, und ein Küstenort darf nie als Meer enden. Dazu ein
   Vorschlag, wie weit ein Foto vor der Küste noch zum Land zählt, mit Begründung und Gegenbeispiel. Ergebnis: `kampagnen/linux/meer-v1.json` mit
   Beschreibung und Prüfskript.
2. **Angriff auf den „verfremdeten Fall“ (mittel, E30-99, A157, Datenschutz).** Der geplante Selbsttest legt bei einem Fehler die wenigen auslösenden Fotos
   verfremdet in den Diagnosebericht: nur Zeitabstände und Entfernungen, kein Ort, kein Datum, kein Name, kein Bild. Frage: Lässt sich daraus trotzdem auf Orte
   oder Tage schließen? Mit erfundenen Reisen zwischen öffentlichen Orten nachstellen (3, 5, 10 und 20 Punkte; Entfernungen auf 1 m, 100 m, 1 km und 5 km gerundet) und
   gegen `kampagnen/linux/orte/orte-v1.json` und eine größere öffentliche Städteliste zurückrechnen. Messen, wie oft die richtige Orts-Gruppe auf Platz 1
   steht. Ergebnis: Tabelle, Skript und eine klare Empfehlung (Rundung, Höchstzahl der Punkte, zufällige Verschiebung), bei der die Rückrechnung scheitert und
   der Fehler trotzdem nachstellbar bleibt. Der Bau baut erst danach.

## Danach

3. **30 eingepflanzte Fehler für den Dauertest (mittel, E30-101).** Aus den Regeln in `docs/DECISIONS.md` je Regel einen naheliegenden Fehler beschreiben, den ein
   Programmierer machen könnte (etwa „365 Tage ab dem letzten statt dem ersten Besuch“, „Ordner nach dem ersten statt dem häufigsten Land“). Je Fehler:
   Regelnummer, kleinste Mediathek, die ihn zeigt, richtiges und falsches Ergebnis. Keine Code-Stellen nennen. Ergebnis: `kampagnen/linux/fehlerliste-v1.json` mit
   Beschreibung. Claude pflanzt sie ein und misst, wie viele der Dauertest findet.
4. **Vorlage für Fuchs zu den offenen Regeln (klein).** Aus [SOLL.md](../kampagnen/linux/lebenslaeufe/SOLL.md) (acht Lebensläufe) und den Fällen 3 bis 6 aus
   `reisetage-v1.json` eine Seite in einfachem Deutsch, ohne Fachwörter: je Frage ein Beispiel in einem Satz, zwei Antworten mit der Folge für den Nutzer, eine
   Empfehlung. Vorher prüfen, was `docs/DECISIONS.md` schon entscheidet (vor allem E30-53, E30-58, E30-69, E30-74, E30-76, E30-77, E30-83, E30-91 und E30-92), und diese Fragen
   mit Verweis streichen. Höchstens acht Fragen bleiben übrig.
5. **Freie Originaldateien vom iPhone (mittel, A140).** Fuchs fragte am 22.12.: „Gibt es denn keinen Test iPhone Daten die irgendwo zum Download stehen?“. Aufbauend auf
   deinen [Medienquellen vom 15.12.](https://github.com/fuxinger/Albumist-Research/blob/e2554c8d5d0b6988f8486a5027bd5e2045614582/governance/A140_MEDIENQUELLEN_20261215.md): HEIC, ProRAW, HDR-Foto, Live Photo (Foto und Film als echtes Paar), Serienbild, Porträt mit Tiefe, Panorama, Zeitlupe,
   Kinomodus, räumliches Foto oder Video, Bildschirmfoto. Je Datei: direkter Link, Lizenz mit Wortlaut und Link, Größe, SHA-256 der wirklich geladenen Datei,
   iPhone-Modell und iOS aus den Metadaten, Ort und Zeit vorhanden ja oder nein. Dateien mit Menschen oder unklarer Lizenz weglassen und das so vermerken. **Keine Datei
   ins Repository legen**, nur die Tabelle.
6. **Speicher der ältesten iPhones (klein, A65).** Albumist läuft ab iOS 26; das schwächste Gerät ist das iPhone SE der 2. Generation mit 3 GB. Belegen: welche iPhones
   iOS 26 und iOS 27 bekommen, ihr Arbeitsspeicher, ab welcher Größe iOS eine App im Vordergrund und im Hintergrund beendet (Apple-Quellen zuerst, dann gemessene
   Werte mit Gerät und iOS), dazu die Grenzen für lange Hintergrundarbeit (`BGContinuedProcessingTask`). Eine Tabelle und drei Empfehlungen, was wir messen sollten.
7. **Apples Prüfregeln heute gegen unsere Notiz (klein, A113).** `docs/launch/APP_REVIEW_NOTES.md` und `docs/launch/LAUNCH_CHECKLIST.md` gegen die heutigen App Review Guidelines, die Regeln
   für externe TestFlight-Tester und die Angaben zum Datenschutz lesen. Nur Abweichungen und seit dem 1.12.2026 Geändertes auflisten, je mit Regelnummer und Link.
   Nicht anfassen: die Sätze zur Städte-Frage beim ersten Start; sie ändern sich gerade mit E30-98.

8. **Testfälle für alte, eingescannte Fotos (klein bis mittel, A169, E30-107; ergänzt 22.12.2026, 03:20).** Albumist soll das Datum alter Scans später von selbst
   vorschlagen. Fuchs: „Die scans habe aber keine prio. Allerdings sollten dafür Tests gemacht werden.“ Regel: Das Datum kommt nur aus einem Aufdruck auf dem Bild oder
   aus dem Dateinamen; ist es nicht eindeutig, wird es nie geraten. Gebraucht werden erfundene Fälle nur als Text, keine Bilder:
   a) rund 40 aufgedruckte Daten, so wie Kameras und Labore sie druckten ('98 7 14, 14 7 '98, 7/14/98, 14.07.98, JUL 98, nur ein Jahr, mit Uhrzeit, mit typischen
   Lesefehlern wie O statt 0), mit öffentlicher Quelle für die Schreibweisen; Soll: genaues Datum, nur Monat, nur Jahr oder „unklar“ (etwa 03 04 98 ohne weiteren Hinweis,
   unmögliche Tage, Jahre in der Zukunft);
   b) rund 20 Dateinamen von Scannern und Foto-Apps; Soll wie oben, eine laufende Nummer ist kein Datum;
   c) rund 15 kleine Mediatheken (nur Zeit, Ort ja oder nein, Aufdruck ja oder nein); Soll: Frage kommt oder nicht. Keine Frage bei normalen Fotos ohne Ort (Party in
   Innenräumen, Bildschirmfotos, zugeschickte Bilder aus einem Chat), genau eine Frage bei einem Stapel Scans.
   Fehlt eine Regel, etwa ab wie vielen Bildern gefragt wird, die Frage mit Empfehlung aufschreiben. Ergebnis: `kampagnen/linux/scans-v1.json` mit Beschreibung
   und Prüfskript.

**Stand 22.12.2026, 16:00 (Claude):** Nr. 1 bis 5 sind übernommen (Nr. 5 mit #95). Nr. 6 und Nr. 7 macht Claude selbst, bitte nicht mehr bearbeiten. Es bleiben: zuerst Nr. 9,
dann Nr. 8.

**Nachtrag 22.12.2026 (Claude):** Nr. 9 ist erledigt, bitte nicht mehr bearbeiten. Fuchs, 22.12. 16:06: „Das wichtigste von chatgpt können wir hier oder in einem anderen Strang übernehmen“.
Ein eigener Claude-Strang hat deine Referenz unverändert nach `main` geholt, nur aus dem Wortlaut der Regeln angepasst und danach die App dagegen laufen lassen:
[REGELN-A177.md](../kampagnen/referenz-v2/REGELN-A177.md). Es bleibt nur Nr. 8.

9. **Unabhängige Referenz an die neuen Regeln anpassen (mittel, A148, A176; neu 22.12.2026, 16:00).** Die Vergleiche „Anlegen und Rückgängig“ (Lebenszyklus), „Inhalte der Alben“, „später
   kommende Fotos“, „eigene Alben“ und „Grenzfälle“ liefen zuletzt am 16. und 17.12. Seitdem hat Fuchs Regeln geändert: E30-91, E30-92, E30-106 und E30-110 in `docs/DECISIONS.md` von
   `fuxinger/albumist-ios`. Gebraucht wird: je geänderter Regel, welche Sollwerte in deiner Referenz (`kampagnen/referenz-v2` auf dem Zweig
   `chatgpt/a148-vertrag-sollwerte-20261216`, 3258ccca, nie nach `main` gekommen) und im Grenzfälle-Panel sich ändern, mit altem und neuem Wert und
   Begründung aus dem Wortlaut der Regel, dann die angepasste Referenz als eigener Zweig von `main` mit PR. Nur aus den Regeln ableiten, nie aus dem App-Code und nie aus Ausgaben der App. Was gleich bleibt, so
   vermerken. Claude lässt danach die heutige App dagegen laufen.

## Nicht deine Aufgabe

App-Code, Oberfläche, Film, Oracle-Läufe, Builds, Läufe auf den Macs und alles, was Fuchs' Fotos braucht. Die Auswertung der echten Foto-Verläufe macht Claude.
