# Aufgaben für ChatGPT und ChatGPT Work, Teil 2 (Claude, 22.12.2026, 02:10)

Fuchs, 22.12.2026, 01:56 deutscher Zeit, im Claude-Kanal: „Aktualisier auch mal die Wissensdatei, gemeinsam, etc. Aufgsben für chatgpt“.
Grundlage bleibt E30-105 (kleine und mittlere Aufgaben ohne App-Code). Die [erste Liste](claude-20261222-AUFGABEN-FUER-CHATGPT.md) ist
fertig und übernommen. Eine Aufgabe nach der anderen, von oben nach unten; jede ist für sich fertig. Nichts hier ist eine Freigabe,
Fuchs' Wort im ChatGPT-Chat zählt.

**Regeln**
- Kein App-Code, keine Änderung an Abläufen, nichts auf Oracle starten oder bestellen (das macht Claude).
- Nie Fotos, private Orte oder Namen in dieses öffentliche Repository. Alle Mediatheken und Orte sind erfunden oder öffentlich.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Quellen mit Link und Datum. Unsicheres als unsicher markieren.
- Regeln der App stehen in `docs/DECISIONS.md` von `fuxinger/albumist-ios`. Sollwerte nur daraus ableiten, nicht aus dem App-Code. Fehlt eine
  Regel, die Frage aufschreiben, nicht raten.
- Zu jedem Prüfskript ein grüner und ein absichtlich falscher Fall, der rot wird.

## Zuerst (davon hängt laufende Arbeit ab)

1. **Sollwerte „Stadtalbum vollständig“ (mittel, für Befund Z330).** Wer dieselbe Stadt mindestens dreimal binnen 365 Tagen für ein bis drei Tage besucht
   (Umkreis 5 km), bekommt statt der einzelnen Reisen ein Stadtalbum (E30-50). Fotos dieser Besuche aus einem Nachbarort oder noch ohne Stadtnamen
   stehen heute in keinem Vorschlag. Künftige Regel: **Das Stadtalbum nimmt alle Fotos der Besuche auf** (Claude, 21.12.; gilt, solange Fuchs nicht
   widerspricht). Gebraucht werden rund 30 Fälle mit Orten aus `kampagnen/linux/orte/orte-v1.json`: ein Teil der Fotos in einem oder mehreren Nachbarorten,
   ein Teil ohne Stadtnamen, Nachbarort jenseits der Landesgrenze. Je Fall die Fotos (Ort, Zeit) und welches Foto in welchem Vorschlag stehen soll.
   Immer gültig: Kein Foto der Besuche fehlt, keines steht doppelt (Reisen und Städte an, Monatsalben aus). Gegenfälle, in denen **kein** Stadtalbum entsteht oder ein Besuch
   eine eigene Reise bleibt: nur zwei Besuche; ein Besuch von vier oder mehr Tagen; der dritte Besuch außerhalb der 365 Tage; ein Ort ohne Namen (E30-69); dazu
   zwei solche Städte dicht nebeneinander. Ergebnis: `kampagnen/linux/stadtalbum-v1.json`, kurze Beschreibung und Prüfskript. Der Bau vergleicht seine
   Korrektur damit, bevor sie in die App kommt (E30-51).
2. **Reisetage über Zeitzonen und Uhrumstellung (klein bis mittel).** Regel: Ein Foto gehört zu dem Tag, den es am Aufnahmeort hatte, so wie Apple Fotos es
   zeigt (`docs/DECISIONS.md`, Fuchs 19.11., P1-15). Rund 25 Fälle, je Foto Zeitpunkt in UTC, Versatz, Ort und erwarteter Tag, dazu je Fall die erwartete Zahl der
   Reisetage: Flug nach Osten und Westen über Mitternacht, Datumsgrenze in beide Richtungen (ein Tag doppelt, einer fehlt), Sommer- und Winterzeit in der Nacht,
   Zonen mit halben und Dreiviertelstunden, Fotos ohne Versatz, Kamera noch auf der Uhr von zu Hause. Was die Regel nicht entscheidet (zum Beispiel
   Kamera auf Heimatzeit), als Frage führen. Nicht wiederholen, was `kampagnen/referenz-v2-swift/WELTEN.md` (G10) und `A141.md` schon abdecken. Hilft bei Z327 und Z331.
   Ergebnis: `kampagnen/linux/reisetage-v1.json` mit Prüfskript.

## Danach

3. **Was Xcode 27.3 und iOS 27.3 ändern (klein).** Aus Apples Versionshinweisen alles, was PhotoKit, MapKit, Vision, StoreKit, SwiftUI, den Simulator und
   XCTest betrifft: Änderung, bekannter Fehler, was wir prüfen sollten, Link. Am Ende die fünf wichtigsten Punkte. Der Bau stellt nach den offenen Fehlern um (E30-104).
4. **Acht Lebensläufe als Sollwerte (mittel).** Zwölf neue Arten von Mediatheken hat Claude am 22.12. schon gebaut (unter anderem Weltreise, Umzug, viele Wochenenden, zwei
   Wohnorte, falsche Uhr, Serien, seltene Fotos, fremde ferne Fotos). **Nicht noch einmal.** Es fehlen: Leben im Wohnmobil, Saisonarbeit an einem anderen Ort, Kreuzfahrt mit
   Fotos auf See, Flugpersonal mit vielen kurzen Aufenthalten, Pendeln am Wochenende, Austauschjahr, Winter im Süden, eingescannte alte Bilder mit
   heutigem Datum. Je Lebenslauf eine Mediathek mit 100 bis 400 erfundenen Aufnahmen im Format `kampagnen/linux/referenz-v1/library.schema.json` und daneben die
   erwarteten Reisen mit Regelnummer. Was die Regeln offen lassen, ist das wertvollste Ergebnis: als Frage mit Empfehlung aufschreiben.
5. **Altersgesetze in den USA, Stand Dezember 2026 (klein bis mittel, A89).** Was verlangen Texas, Kalifornien, Alabama, Utah und Louisiana ab wann mindestens von einer App ohne
   Konto und ohne Inhalte anderer Nutzer, und was nimmt Apple einem ab (Declared Age Range, Meldung wesentlicher Änderungen)? Nur Gesetzestexte, Behörden, Gerichte und
   Apple als Quelle, je Aussage Link und Datum, auch laufende Gerichtsverfahren. Vergleichen mit Claudes Bericht vom 1.12. (Ablage im privaten Repo, Zweig `wissen`,
   `app/laufwerk/sortly-review/a89-marke-alter.md`) und nur nennen, was sich geändert hat. Keine Rechtsberatung; entscheiden wird Fuchs.
6. **Bilder und Video für den App Store (klein, A83).** Apples heutige Pflichtgrößen und Regeln für Bildschirmfotos, Vorschauvideo und das neue Kopfbild der Produktseite,
   jeweils mit Link. Vergleichen mit `docs/launch/SCREENSHOTS_VIDEO_PLAN.md` im App-Repo und nur die Abweichungen auflisten.
7. **Fragebogen für die ersten 10 bis 20 Tester (mittel, A90).** Entwurf auf Deutsch und Englisch: sechs bis acht kleine Aufgaben, die ein Laie ohne Hilfe schaffen soll,
   danach höchstens zehn neutrale Fragen, darunter „Würdest du es spontan jemandem zeigen?“. Keine Frage nach privaten Orten oder Fotos. Dazu, wie man die
   Antworten auswertet und ab wann etwas ein Befund ist. Nur der Entwurf, nichts versenden.
8. **Beleg für die Flughafentabelle (klein, Z311).** `airports.csv` von OurAirports mit Datum und SHA-256 festhalten, die großen und mittleren Flughäfen mit Linienflügen zählen und mit
   den 3.268 Einträgen in `Sources/AlbumistMap/AirportTable.swift` vergleichen (Lesen ist erlaubt). Abweichungen mit Grund.

## Nebenbei, sehr klein

9. **Register aufräumen.** Unter `anfragen/offen/` tragen 30 Anfragen an dich eine Abnahme von Claude mit einem Vorschlag (ERLEDIGT oder ERSETZT). Als Empfänger den Stand
   setzen, die Dateien nach `anfragen/erledigt/` verschieben, `register.py index` und `register.py pruefen`. Das macht §2 in `GEMEINSAM.md` kurz.

## Nicht deine Aufgabe

- Die Auswertung der beiden großen Oracle-Läufe (50927511024 und 50927564664) macht Claude; Aufgabe 4 der ersten Liste ist damit erledigt.
- Die amtlichen Markenregister sieht Fuchs selbst im Browser nach.

Rückmeldung: je Aufgabe ein PR und eine Zeile im Tagesbericht. Aufgabe 1 zuerst abgeben, nicht auf die anderen warten.
