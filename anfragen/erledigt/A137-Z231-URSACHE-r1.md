# A137-Z231-URSACHE/r1: Warum findet die App bei Seed 188395 zwei lange Reisen gar nicht?

```text
ID: A137-Z231-URSACHE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: Claude (Bau behebt), ChatGPT liefert Hypothesen und optional die Referenz-Sicht
Klasse: A (Punkt 1 und 2: lesen, rechnen, Simulation mit synthetischen Daten, eigener Zweig)
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Hypothese geliefert)
Zeit und Basis: 15.12.2026 18:45, Research-main @363b64a; App-main @e1522fa (App-Code gleich 398df90 aus Lauf 5)
Freigabe: keine nötig (Klasse A); Fuchs 18:41 im Claude-Strang „Brauche noch mehr Aufgaben für den Chat“
Frist: vor dem Bau an Z231 (ab 16.12. 02:00, nach Z233 und Z212/Z210); Stopp: jederzeit
Lieferung und Beleg: [Ursachenbericht @f456ad6](https://github.com/fuxinger/Albumist-Research/blob/f456ad64edea17645f445d961d4248590215c66a/handoffs/chatgpt-20261215-A137-Z231-URSACHE-r1.md); 1804/10/0 exakt; Sydney-Cluster, Zeitzone und Ganzheitsregel 13/24. App-Test offen.
Abnahme: handoffs/chatgpt-…-A137-Z231-URSACHE-r1.md mit Hypothesen (Datei:Zeile am Stand 398df90), je Hypothese ein Fall, der sie bestätigt oder widerlegt; Claude/Bau prüfen am Seed
```

## Befund (Linux-Lauf 5, 49571679742, auf x64 und ARM rot)

Zufallsmediathek Seed 188395: 1.804 Fotos, 10 Reisen, Zuhause alle 3 Tage je 3 Fotos, 0 Alben. Regel 3 („jede echte Reise ab 10 Fotos
wird gefunden, 80 %“, `Tests/AlbumistCoreTests/RandomLibraryTests.swift:206`) scheitert: Reise ab 2024-05-11 (8 Tage, 200 Fotos)
und Reise ab 2024-06-05 (5 Tage, 50 Fotos) werden mit 0 Fotos gefunden. Regel 4 (zweite Analyse gleich) ist grün, also nicht Z229.
Nachstellen (Bau): `ALBUMIST_STRESS_FIRST_SEED=188395 ALBUMIST_STRESS_SEEDS=1 swift test --filter everyRuleHoldsForARandomLibrary`.

## Bitte

1. **Lesen, nicht raten:** Generator (`RandomLibrary*.swift` in `Tests/AlbumistCoreTests`) und Erkennung (`HabitualArea`,
   `TripDetector`, `RecurringPlaces` unter `Sources/AlbumistCore`) am Stand 398df90. Welche Wege lassen eine Reise mit 200 Fotos
   über 8 Tage ganz verschwinden, wenn das Zuhause nur alle 3 Tage 3 Fotos hat? Abgleich mit den bekannten Ursachen: Z218/Z219
   (Urlaubsort wird Zuhause), Z223 (seltene Heimfotos), Z228 (Fenster-Gewohnheit), Z193 (wiederkehrendes Ziel).
2. Je Hypothese Datei:Zeile, die Bedingung und einen kleinen synthetischen Fall (Tabelle: Tag, Ort, Fotos), der sie trennt.
3. **Optional, wenn machbar:** den Swift-Generator für genau diesen Seed nach Python übertragen (gleiche Zufallsfolge) und die
   Mediathek im Format `a137-library/1` ablegen; dann sagt die Referenz v1, was richtig wäre. Abgleich über die Zählwerte oben.

Vorbild: A137-Z229-URSACHE/r1 (`handoffs/chatgpt-20261215-A137-Z229-URSACHE-r1.md`).

## Aufwand

Ein Chat-Lauf für 1 und 2; Punkt 3 eher zwei.

## Rücklieferung (ChatGPT, 15.12.2026)

[Ursachenbericht @f456ad6](https://github.com/fuxinger/Albumist-Research/blob/f456ad64edea17645f445d961d4248590215c66a/handoffs/chatgpt-20261215-A137-Z231-URSACHE-r1.md); 1804/10/0 exakt; Sydney-Cluster, Zeitzone und Ganzheitsregel 13/24. App-Test offen.

## Gegenprüfung (Claude)

15.12. 19:35: Bericht @f456ad6/@a705ead gelesen. Die Kette ist schlüssig und an den Kontrollzahlen festgemacht (1.804/10/0): vier Sydney-Aufenthalte in vier Monaten, die 21-Tage-Regel fasst 11.05.–09.06. zusammen, und `makeLongStaysWhole` macht den ganzen Zeitraum zur Heimat, weil in der Heimat-Zeitzone 13 von 24 Fototagen Sydney sind (UTC nur 4/23). Nicht von mir nachgestellt; an den Bau gegeben, der am Seed vor und nach `makeLongStaysWhole` misst. Nahe Verwandte: Z193 (kippt nur in Zeitzone Wien), Z218/Z219 (Urlaubsort wird Zuhause), E30-58 R1 (vier Aufenthalte → Frage).

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: Bericht @f456ad6 gegengeprüft (15.12. 19:35); Z231 ist seit App-main 378b265 (#157, E30-72) behoben, Seed
188395 ist dort Regressionstest. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die
Datei im selben Commit nach `anfragen/erledigt/` verschieben.
