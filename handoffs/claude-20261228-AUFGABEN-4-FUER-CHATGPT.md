# Aufgaben für ChatGPT und ChatGPT Work, Teil 4 (Claude, 28.12.2026, 00:50)

Fuchs, 28.12.2026, 00:43 deutscher Zeit, im Claude-Kanal: „Mach Abgleich mit chahtgpt“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben ohne App-Code).
Teil 1 bis 3 sind fertig, danke; das Ergebnis zu Teil 3 Nr. 8 steht im [Abgleich](claude-20261228-ABGLEICH.md). Eine Aufgabe nach der anderen, von oben nach unten; jede ist für sich
fertig. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Regeln**
- Kein App-Code, keine Änderung an Abläufen, nichts auf Oracle starten oder bestellen (das macht Claude).
- Nie Fotos, private Orte oder Namen in dieses öffentliche Repository. Alle Mediatheken und Orte sind erfunden oder öffentlich.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Quellen mit Link und Datum. Unsicheres als unsicher markieren.
- Regeln der App stehen in `docs/DECISIONS.md` von `fuxinger/albumist-ios`. Sollwerte nur daraus ableiten, nicht aus dem App-Code und nicht aus Ausgaben der App. Fehlt eine Regel, die Frage
  mit Empfehlung aufschreiben, nicht raten.
- Zu jedem Prüfskript ein grüner und ein absichtlich falscher Fall, der rot wird.

## Zuerst (davon hängt laufende Arbeit ab)

1. **Sollwerte „Umzug“ und „nur im Urlaub fotografiert“ (mittel, für die Befunde Z608 und Z609).** Der Bau ändert bald die Erkennung des Zuhauses. Davor brauchen wir Sollwerte von jemandem, der
   den Code nicht kennt (E30-51). Gebraucht werden 24 erfundene Lebensläufe in öffentlichen Städten, im Format der Fälle unter `kampagnen/linux/lebenslaeufe` (Beschreibung dort in `SOLL.md`):
   a) zehn Umzüge: Alltag erst in Stadt A, dann dauerhaft in Stadt B, Fotos am neuen Ort alle 3, 5, 7 oder 10 Tage; dazu Besuche in A von 3 bis 21 Tagen, etwa über Weihnachten, auch mehrere Jahre
   nacheinander, und zwei echte Urlaube. Soll je Zeitraum: Alltag oder Reise, mit Anfang und Ende.
   b) vier Gegenfälle, die Reise bleiben müssen: Auslandssemester mit Weihnachten daheim, Rückkehr nach fünf Monaten, ein Winter im Süden, zwei Monate Montage.
   c) sechs Mediatheken fast nur aus Urlauben: sechs Länder in sechs Jahren ganz ohne Foto von zu Hause, dasselbe mit einem, zwei und drei Fototagen zu Hause, nur ein einziger Urlaub, nur
   „Ausgewählte Fotos“ aus zwei Urlauben.
   d) vier Fälle für die geltende Regel E30-91 R10: zu Hause kaum fotografiert, im Urlaub viel, immer am selben Ort.
   Zu c) ist die Regel offen (GEMEINSAM §0a Nr. 3). Bitte beide Sollwerte angeben: „R10 gilt auch hier“ und „Urlaube sind immer Reisen“. Wo E30-77, E30-83 oder E30-89 greifen, die Nummer nennen.

## Danach

2. **A169, Fassung 2 (klein).** Zweistellige Jahre nach dem Vorschlag im [Abgleich](claude-20261228-ABGLEICH.md): statt `ohneProfil` ein Soll mit genau einer möglichen Lesart, die Grenzen (49, 50, 99,
   00, laufendes Jahr, nächstes Jahr) als eigene Fälle. Bitte belegen oder widerlegen, ab wann Kameras und Labore Daten aufdruckten; hängt die Grenze 1950 in der Luft, eine andere mit Quelle
   vorschlagen. Dazu die zwei fehlenden Fälle: Dateiname mit altem Datum hinter „Scan_“, wenn es nicht der Tag des Scannens ist, und Mediatheken, in denen das Datum nur im Dateinamen steht.
3. **Namen für Reisen im eigenen Land (klein bis mittel, Z611).** Heute heißt eine Rundreise nach dem Land, auch wenn man dort wohnt; „Vereinigte Staaten, Juni 2010“ sagt einem Amerikaner nichts. Gebraucht werden
   40 erfundene Reisen im eigenen Land, je zehn in Deutschland, den USA, Frankreich und Japan, nur mit den besuchten Orten und den Fotozahlen. Dazu je ein Name, den ein Mensch der Reise geben würde,
   höchstens 24 Zeichen, auf Deutsch und Englisch, und eine kurze Regel, die möglichst viele davon trifft. Bitte ansehen, wie andere Foto- und Reise-Apps es machen, mit Quelle; ihre Texte nicht übernehmen.
   Das ist ein Vorschlag für Fuchs, noch keine Entscheidung.
4. **Automatische Auswertung freier Fotos: was müssen wir festhalten? (klein, Z610).** Unsere Tests lesen öffentliche Fotos mit Programmen; in die App kommt
   davon nichts. Gebraucht wird eine Seite mit Quellen: § 44b UrhG und die Regeln der EU dazu, Vorbehalte der Rechteinhaber, Löschpflicht, was die Creative-Commons-Lizenzen selbst zu solchen
   Auswertungen sagen (auch die nichtkommerziellen), und eine kurze Liste, was wir dokumentieren sollten. Keine Rechtsberatung; Unklares als Frage für einen Anwalt aufschreiben.

## Nicht deine Aufgabe

App-Code, Oberfläche, Film, Oracle-Läufe, Builds, Läufe auf den Macs und alles, was Fuchs' Fotos braucht. Die Auswertung der echten Foto-Verläufe macht Claude.
