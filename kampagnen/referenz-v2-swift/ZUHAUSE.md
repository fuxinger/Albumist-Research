# A148 Teil 13: G5 „Umzug, bestätigt“ durch die echte App

Stand 17.12.2026, Test-Strang (Claude). Nur ausgedachte Daten.

ChatGPTs Welt `test_generator_g5_move.py` (@b61339ea, Wohnort-Geschichte aus `generator_g4_residence.py`): Zuhause in
s-old bis 31.05.2022, ab 01.06.2022 in s-new (rund 780 km weiter); Zuhause-Fotos an den Rändern und an jedem 28. Tag um
18:00; ein Urlaub von vier Tagen in s-new im März 2022 (12 Fotos) und ein Besuch von vier Tagen in s-old im Oktober 2022
(12 Fotos). ChatGPTs Sollwert: Die App schlägt nach der ersten Analyse s-new seit Juni 2022 vor; nach der Antwort
„s-new, seit 1. Juni 2022“ gibt es genau zwei Reisen (März und Oktober), Zuhause sind genau die Wohnort-Fotos, und das gilt
nach einer neuen Analyse und nach einem Neustart der App genauso.

## Ablauf

`zuhause.py` baut die Welt mit ChatGPTs gepinntem Code, schreibt sie ohne Wahrheit als `a148-home-manifest/1` und lässt
`HomeWorldExportTests/exportHomeWorlds` (App-Repo) die Schritte ausführen, wie die App sie geht:

| Schritt | App |
|---|---|
| offer | erste Analyse; die Frage „Dein Zuhause?“ mit dem gefundenen Ort (benannt aus den Fotos, `DerivedLibrary.namedHome`) und dem Monat aus `HomeCandidates.stayStart` |
| confirm | Antwort wie unter „Ändern“ (`AppModel.chooseHome`): der Ort der Mediathek mit diesem Namen, seit dem Tag; dann `setHomeChange`, neue Vorschläge und die Analyse danach |
| settled | was die App hält: Reisen (Fotos je Reise), Fotos zu Hause, alle Fotos, „gilt ab“ und Modus |
| reanalyze / restart | neue Analyse; Neustart = neue Pipeline auf demselben Speicher |

ChatGPTs `compare` urteilt (PASS, FINDING, UNMEASURED); `zuhause.py` nennt dazu, welcher Teil abweicht.

```sh
python3 -I kampagnen/referenz-v2-swift/zuhause.py --app <App-Checkout> --chatgpt <referenz-v2 @b61339ea> \
  --referenz <referenz-v1 @8c688aa0> --out <neuer Ordner>
python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_zuhause.py'   # 7 Tests, ohne Swift
```

## Ergebnis: FINDING (zwei Befunde, eine Regelfrage)

- Vorschlag „Seit wann“: März 2022 (der Urlaub) statt Juni 2022.
- Nach der Antwort, nach neuer Analyse und nach Neustart gleich: eine Reise (Oktober) statt zwei; die 12 Urlaubsfotos vom
  März zählen als Zuhause. „Gilt ab“ stimmt (s-new, Juni 2022), Modus „bestätigt“.

Probe mit derselben Welt und dichteren Zuhause-Fotos (an den Urlaubstagen keine, wie ChatGPTs Welt es verlangt; Skript
auf dem Projektlaufwerk `sortly-review/a148-test/probe-g5-dichte/`):

| Zuhause-Foto alle N Tage | Vorschlag | März-Urlaub (ohne Antwort und danach) |
|---|---|---|
| 28, 14 | März 2022 | 12 von 12 Zuhause |
| 7, 4, 3 | Juni 2022 | 12 von 12 Zuhause |
| 2 | Juni 2022 | 9 Zuhause, 3 weder Zuhause noch Reise |
| 1 | Juni 2022 | eine Reise mit allen 12, wie ChatGPT erwartet |

Ursachen (aus dem Code, Zahlen nachgerechnet):

1. Der Urlaub zählt schon ohne Antwort als Zuhause. Die Erkennung des gewohnten Orts (`HabitualArea`) nimmt ±120 Tage;
   ein Ort ist dort Zuhause, wenn er mindestens ein Viertel der Fototage hat. Das Fenster um den März reicht bis in den
   Juli und zählt die Tage nach dem Umzug am neuen Ort mit; das ist gewollt („beide Zuhause in den Monaten eines Umzugs“),
   trifft aber auch einen Urlaub dort. Zuhause-Foto alle 3 Tage: 17 von 68 Tagen in s-new = 25 %; täglich: 42 von 189 =
   22 %. Bei täglichen Fotos und einer längeren Mediathek trifft es einen Urlaub bis etwa 64 Tage vor dem Umzug.
2. Die Antwort „seit Juni 2022“ ändert daran nichts: Vor diesem Tag entscheidet die Erkennung.
3. Vorschlag März: `stayStart` sucht rückwärts eine Strecke von 28 Fototagen mit mehr als der Hälfte anderswo. In
   ChatGPTs Welt gibt es nur 11 Tage anderswo, also keine Strecke, und die Regel fällt auf den ersten Tag am Ort zurück.

Einordnung: Bau-Strang Z292 (1 und 2, wartet auf Fuchs' Antwort auf die Regelfrage R9: Ist ein Urlaub in der Stadt, in
die man Monate später zieht, eine Reise?) und Z293 (3; App-PR #171 ersetzt die Regel, der Bau misst mit dieser Welt nach).
Die Welt läuft weiter mit, bis beides entschieden ist.

## Dateien

- `zuhause.py`, `test_zuhause.py` (7 Tests: Schritte, Manifest ohne Wahrheit, PASS wie verlangt, Vorschlag anders,
  Urlaub als Zuhause wie am 17.12. beobachtet, „gilt ab“ anders, ohne Beobachtung, Fehler oder falsch gebunden).
- `laeufe/2026-12-17-zuhause/`: Bericht, Logs und Beobachtung des Laufs (Eingaben baut `zuhause.py` jederzeit neu).
- App: `Tests/AlbumistEngineTests/HomeWorldExportTests.swift` mit zwei Prüfungen, die in jedem Testlauf laufen
  (`+Check`: Umzug mit täglichen Fotos wird vollständig erfasst; ein Ort, den die Mediathek nicht hat, wird abgelehnt).
