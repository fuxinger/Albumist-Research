# A148-SOLLWERTE/r2: Funde der Fable-Runde in Sollwerte und Generator übernehmen

```text
ID: A148-SOLLWERTE/r2
Revision: r2; ersetzt: A148-SOLLWERTE/r1 (geliefert in Teil 1–4, vom Test-Strang abgenommen in PR #27, übernommen @c4dcaf7)
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: Claude (A148 gesamt, Swift-Seite beim Test-Strang), ChatGPT (Referenz, Sollwerte, Python-Werkzeuge, Generator A141)
Klasse: A (Sollwerte, Tests und Simulationen mit ausgedachten Daten in der eigenen Arbeitsumgebung, ohne externe Jobs)
Stand: ÜBERNOMMEN (R2/R8 geliefert, Gegenprüfung offen, 17.12.2026)
Zeit und Basis: 16.12.2026 05:40, Research-main @180ab32; App-main @b675737 (App-Code wie ad53a7e)
Freigabe: keine nötig (Klasse A; E30-63); Anlass Fuchs 16.12. 04:27 „Ja, Fable für A148“ (E30-68, Wortlaut in §1a)
Frist: keine; Teil 1 zuerst; Stopp: jederzeit
Lieferung und Beleg: [3258ccc](https://github.com/fuxinger/Albumist-Research/commit/3258cccacfd3f76e3dade930f87e04e4fa9efacd) · [PR-Prüfung](https://github.com/fuxinger/Albumist-Research/blob/5c49da456685cbc16f98577fa333112ba3d712ab/handoffs/chatgpt-20261217-A148-PR31-37-38.md)
Abnahme: Commit auf chatgpt/* mit Eigenschaften und Tests (grün und gezielt rot) und Generator-Plan; Claude prüft nur die neuen Teile (E30-66)
```

## Warum

Fable suchte am 16.12. von 04:32 bis 05:13 auf App `ad53a7e` fehlende Regeln der Zufallstests und Lücken des Generators
([Bericht](../../handoffs/claude-20261216-A148-FABLE-R1.md)): 11 Regeln, die aus Fuchs' Regeln oder reiner Stimmigkeit folgen
(S), 3 Schwächen bestehender Regeln (K), 10 Generator-Lücken (G) und 2 Fragen an Fuchs (beantwortet, Nachtrag). Die App verletzt zwei
Regeln: F1 bei namenlosen Orten (App-Befund Z251) und F2/F3 bei Seed 188395 (Z231). Der Test-Strang hat dazu die zehn
Mutanten aus @7172af2 gemessen: M04 ist am heutigen Pin ungültig (die 28-Tage-Spanne steckt noch in der App, R1); von den
9 gültigen fangen die schnellen Tests 7, die Zufallstests allein keinen; M01 (Reise schon ab 4 GPS-Aufnahmen) und M05
(Reisedatum einen Tag zu lang) überleben. Die Swift-Seite baut der Test-Strang.

## Bitte

1. **Eigenschaften in der Python-Referenz**, je mit Test grün und gezielt rot (aus Fuchs' Regeln abgeleitet, nie aus der App):
   - R-M4b (Bericht F2): alle Fotos um 1 bis 23 Stunden verschoben ergibt dieselben Reise-Mitglieder; erlaubt ist nur ein
     Wechsel zwischen kurz und lang bei gleichen Fotos. Mindestens +1, +2 und +11 Stunden.
   - R-M6 (F3): Das Zuhause stimmt: kein Foto einer geplanten Reise gilt als zu Hause, kein Alltagsfoto steckt in einem
     Reise- oder Ortsalbum.
   - R-M7 (F4 a, b und c): genau statt 80 %, wo die Wahrheit eindeutig ist; eine geplante Reise liegt in höchstens einem
     Vorschlag; F4 b („genau eine geplante Reise je Vorschlag“) mit Fuchs' Antwort, siehe Nachtrag.
   - R-M8 (F13): Welt gespiegelt (Äquator, Nullmeridian) oder gedreht (170° und 95°), eine geplante Reise entfernt, an
     fotofreien Tagen ein Foto von zu Hause dazu, jedes Foto doppelt: jeweils dieselben übrigen Reisen.
2. **Generator** (A141 r4 oder eigene Datei): die Lücken G1 bis G10 aus dem Bericht, zuerst G10 (Zuhause nur in
   Abschnitten fotografiert, Urlaubsort mit mehr Fototagen als das Zuhause: dort lagen Z218, Z223, Z228; dazu die Nacht der
   Zeitumstellung), G4 (Mediatheken über mehrere Jahre), G1 (Orte ohne Namen, je Ziel ein eigener ausgedachter Name, derselbe
   namenlose Ort dreimal im Jahr), G2 (zwischen zwei Orten mindestens die Reisezeit der App, `TripDetector.minimumTravelTime`,
   plus Luft; auch in der Prüfung des Generators) und G5 (Antworten des Nutzers). Je Lücke: was die Wahrheit dazu sagt und
   welche Eigenschaft sie scharf macht.
3. **Mutantenplan nachziehen:** M04 am heutigen Pin als ungültig führen (bis R1 in der App ist); für M01 und M05 die
   Eigenschaft oder den Sollwert nennen, der sie fangen soll.

Nicht: App-Code, Fotos von Fuchs, externe Jobs, Kosten. Kein Tor: Funde werden Befunde mit Test.

## Nachtrag 16.12. 05:45: Fuchs' Antworten (E30-69)

Fuchs beantwortete beide Fragen am 16.12. um 05:35 wie empfohlen (§1a, E30-69). Das ändert nur die Erwartung, nicht den
Umfang:

- Frage 1 (zu F1 und G1): Drei kurze Besuche im Jahr an einem Ort ohne Namen auf der Offline-Karte bleiben einzelne
  Reisen wie ein einzelner Besuch; kein Ortsalbum ohne Namen, kein Foto der Besuche ohne Vorschlag. Die App verletzt das
  heute (Z251, der Bau korrigiert). Für G1 also: Sollwert drei Reisen, alle Fotos in Vorschlägen.
- Frage 2 (zu F4 b): Zwei weit entfernte Ziele bleiben eine Reise, solange höchstens drei Tage ohne Foto dazwischen
  liegen und kein mögliches Heimfoto dazwischen liegt. Für R-M7: Jeder Reise-Vorschlag hält Fotos aus genau einer
  geplanten Reise, außer es liegt kein mögliches Heimfoto dazwischen; dann ist eine Reise mit beiden Zielen richtig.

## Aufwand

Zwei bis drei Chat-Läufe; Teil 1 zuerst. Planungsgrenze: r2 ersetzt r1, die Zahl offener Anfragen Claude → ChatGPT bleibt gleich.
