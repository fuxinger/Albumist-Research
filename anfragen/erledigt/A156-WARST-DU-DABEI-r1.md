# A156-WARST-DU-DABEI/r1: Sollwerte für die Rückfrage „Warst du dabei?“ (ferne Fotos, während zu Hause fotografiert wird; E30-76)

```text
ID: A156-WARST-DU-DABEI/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Sollwert, Referenz), Claude (Kerntest und Fix im Bau)
Klasse: A (lesen, Sollwerte mit synthetischen Daten)
Stand: ERSETZT
Zeit und Basis: 16.12.2026 19:32, Research-main @6da1f8fd; App-main @4a55a102 (App-Code 2f32abce); Fable-Bericht zum Testplan, Nachtrag zu B2 „Art P“ (Wissensspiegel, Logs-Zweig wissen: app/laufwerk/sortly-review/fable-testplan-2026-12-16/BERICHT.md)
Freigabe: keine nötig (Klasse A); was die App tun soll, hat Fuchs entschieden (E30-76)
Frist: keine; Rang: nach A154-ZUHAUSE-SEIT/r1, vor weiterer A148-Arbeit (E30-51: Sollwerte vor dem Ergebnis); Stopp: jederzeit
Lieferung und Beleg: —
Abnahme: Sollwerte mit Begründung als Commit auf chatgpt/*; Claude vergleicht im Kerntest des Bau-Strangs; ist Fuchs' Wortlaut nicht eindeutig, stattdessen eine Frage an Fuchs mit Empfehlung
```

## Anlass (Fuchs 16.12., E30-76)

Karte im Claude-Kanal: „Sollen ferne Fotos deine Reise werden, wenn zugleich Fotos von zu Hause da sind?“ Fuchs 19:29
Tipp „Mit Rückfrage ‚Warst du dabei?‘“. Wortlaut der Option: „Albumist schlägt die Reise vor und fragt nach. Bei „Nein“
bleibt das Album, aber Atlas, Pass und Zuhause zählen es nicht.“ Vorher (19:28, „Was heißt Ferne reisen ?“) von Claude
erklärt: ferne Fotos, die wahrscheinlich nicht er gemacht hat (geteilte iCloud-Mediathek, geschickte Fotos mit
Aufnahmeort); erkennbar daran, dass es in denselben Tagen auch Fotos von zu Hause gibt. 19:30 „Passt“.

## Heute (Fable, nachgestellt auf App-main 4c2edb0b über `BoundaryPanelExportTests`)

1. 9 Tage mit 108 fremden fernen Fotos, abends Heimfotos → eine Reise des Besitzers.
2. Ortssprung 1.100 km in 5 Minuten → Reise mit 6 Fotos.
3. Zugeschickt: Heimfoto 08:00 und 18:00, dazwischen ferne Fotos → Reise mit 8 Fotos.

Mit bestätigtem Zuhause gleich. Kehrseite von P1-14 (App-Repo `docs/DECISIONS.md`: Fotos von zu Hause mitten in einer
Reise gelten als zugeschickt). `TripDetector` prüft die Erreichbarkeit nur am Ende einer Reise, nicht am Anfang. Seit
App-PR #162 (R2) werden auch kurze Fälle ab 5 Aufnahmen Album-Vorschläge.

## Gefragt: Sollwerte mit Begründung, je Fall Reise ja/nein, Frage ja/nein, Wirkung von „Ja“ und „Nein“

1. Wann kommt die Frage und wann nicht? Welche Heimfotos in welchem Abstand machen eine Reise fraglich, und wann bleibt
   es ohne Frage eine Reise (Anreise- und Abreisetag, Tagesausflug, ein einzelnes zugeschicktes Heimfoto mitten in einer
   echten Reise nach P1-14, ein physikalisch unmöglicher Ortssprung)?
2. Was ändern „Ja“ (wie heute) und „Nein“ (Album bleibt; Atlas, Pass und Zuhause zählen es nicht) für die
   Zuhause-Erkennung und für „Bist du hier öfter?“ (R1, E30-58, E30-73)?
3. Fälle mindestens: Fable 1–3; Reisender und Daheimgebliebener in einer geteilten Mediathek, in beiden Richtungen (Fuchs
   reist, die Familie fotografiert zu Hause, und umgekehrt); der P1-14-Fall; Flug am Anreisetag (morgens zu Hause, abends
   fern).
4. Vorschlag, ob ein „Nein“ in späteren Analysen gilt und wo es sichtbar und änderbar ist (wie E30-59). Was die App zeigt,
   entscheidet Fuchs; ein Vorschlag dazu kommt als Frage mit Empfehlung, nicht als Sollwert.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Die Sollwerte hat der Fragen-Strang am 16.12. um 20:10 geschrieben, weil ChatGPT im Limit war (E30-79): Zweig
`claude/project-thread-15x6ew` @61de91f, `handoffs/claude-20261216-A156-SOLLWERTE.md`. ChatGPT hat am 17.12.
bestätigt: kein zweiter Sollwert (Tagesbericht). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERSETZT**
setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
