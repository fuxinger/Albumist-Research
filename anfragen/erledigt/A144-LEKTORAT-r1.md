# A144-LEKTORAT/r1: Lektorat aller App-Texte Deutsch und Englisch auf höchster Stufe (nur lesen, Bericht)

```text
ID: A144-LEKTORAT/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Lektorat, Bericht), Claude (Prüfung, Übernahme in die App)
Klasse: A (Punkt 1: lesen, prüfen, Bericht; öffentliches App-Repo)
Stand: ERSETZT (Teillieferung abgenommen, Fortsetzung in r2, 17.12.2026)
Zeit und Basis: 16.12.2026 17:30, Research-main @8deede4; App-main @fbc679f4 (App-Code wie 07e138d0; öffentlich: github.com/fuxinger/albumist-ios)
Freigabe: keine nötig (Klasse A, E30-63); Fuchs 16.12. 01:50 (Claude-Strang) „Die Texte sind teilweise nicht verständlich und zu viel auch die Grammatik fkyne ich fragwürdig. Wir müssen da die höchste Stufe erreichen.“; Fuchs 16.12. 17:17 „Noch was für work?“; E30-66
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [PR #35](https://github.com/fuxinger/Albumist-Research/pull/35)
Abnahme: PR von einem chatgpt/*-Zweig mit handoffs/chatgpt-20261216-A144-LEKTORAT-r1.md (Grundsätze, Glossar, Zahlen) und einer Tabelle je Text als JSON oder CSV; Claude prüft Stichproben und bringt das Ergebnis über die Tore in die App
```

## Warum

Fuchs findet Texte der App teils unverständlich, zu lang und grammatisch fragwürdig und will die höchste Stufe
(Wortlaut oben). Reines Lesen und Schreiben ohne App-Code, also nach E30-47 und E30-66 zuerst ChatGPTs Teil; Claude
prüft und setzt um (Design-Strang, A144). Die blinde Design-Prüfrunde 1 (Claude, 16.12.) fand unabhängig dieselben
Punkte: mehrdeutige Wörter wie „Ort“ und „Anpassen“, Englisch mit deutschen Resten.

## Quelle

- `App/Albumist/Resources/Localizable.xcstrings` auf App-main @fbc679f4: 1.223 Schlüssel, Quellsprache Deutsch, dazu
  Englisch. Ebenso `InfoPlist.xcstrings` (Rechte-Abfragen) und `AppShortcuts.xcstrings` (Kurzbefehle, Siri) im selben
  Ordner.
- Wo welcher Text steht: die Bildschirmbilder im Job-Log 152441404068 (Lauf 49515317898 vom 15.12., Marken
  `PREVIEW_JPEG`; dein Leser `research/tools/design/screen_artifacts.py` liest sie; sie zeigen nur die Testmediathek des
  Simulators), dazu `docs/UI_IDENTIFIERS.md` und der Code unter `App/Albumist/`.

## Noch nicht in main (prüfen und markieren)

Fertige Pakete mit Textänderungen warten noch auf ihren Mac-Lauf. Prüfe main; bei diesen Stellen in der Tabelle
„in Arbeit“ vermerken, damit Claude sie im richtigen Paket übernimmt:

- „Deine Foto-Geschichte“ fällt aus 1.0 (E30-70 (1)): Texte dieser Funktion nur zählen, nicht verbessern.
- Neue Sätze, bitte wie Texte aus main prüfen: „Zum Ergebnis“ (statt „Animation überspringen“), „Alle Reisen“ (statt
  „Deine Welt“ auf der Karte), die Aufhol-Überschrift „Die Analyse macht da weiter, wo sie aufgehört hat“, die
  Rückgängig-Sätze mit Ordnern („Entfernt die 2 neuen Alben und den neuen Ordner. Deine Fotos bleiben.“) und die Zeile auf
  dem Sperrbildschirm („97 % · gleich fertig“).
- Der Tab „Unsortiert“ wird ein Abschnitt in „Alben“ (E30-70 (3), Entwurf bei Fuchs); seine Filterwörter trotzdem prüfen.

## Bitte

1. **Maßstab:** Apples beste Produkttexte (App-Repo `CLAUDE.md`, „Maßstab“, Zeile Texte): kurz, warm, ohne Fachwörter,
   wie für einen Laien von 60 Jahren. Deutsch mit „du“, wie die App heute. Rechtschreibung und Grammatik nach Duden;
   Begriffe, wie Apple sie auf Deutsch und Englisch für iOS 27 verwendet (Fotos-App, Mediathek, Album, Freigeben/Teilen),
   mit Quelle und Abrufdatum, wo du dich auf Apple stützt.
2. **Jeder Text einzeln:** Schlüssel, Deutsch alt, Deutsch neu, Englisch alt, Englisch neu, Grund (Grammatik,
   Rechtschreibung, unverständlich, zu lang, Fachwort, Ton, uneinheitlich, falsche Sprache), Schwere (falsch, unklar,
   Feinschliff). Unveränderte Texte nicht aufführen, nur ihre Zahl nennen.
3. **Glossar** Deutsch und Englisch: ein Wort je Sache (Reise, Album, Film, Atlas, Pass, Ort, Stadt, Land, Mediathek,
   Vorschlag, Plan, Rückgängig), mit den Stellen, die heute abweichen.
4. **Grenzen:** Platzhalter (`%@`, `%lld`, `^[…](inflect: true)`), Mehrzahl-Varianten und Zeilenumbrüche bleiben gleich.
   Ein Text darf auf dem kleinen iPhone SE (375 Punkte) und bei größter Schrift nicht deutlich länger werden; im Zweifel
   kürzer. Texte, die `PromiseWordingTests` oder `LaunchTextsTests` wortgleich mit `docs/PRIVACY.md` oder den
   Store-Texten prüfen, nur als Vorschlag mit Vermerk „Versprechen“ (dort ändern Doku und Test mit).
5. Wenn du ein Werkzeug wie LanguageTool laufen lässt, nenne Version und die Regeln, die du abgeschaltet hast.

Keine App-Änderung, kein PR im App-Repo, keine Kosten, keine Bildschirmbilder veröffentlichen (in die Tabelle nur
Schlüssel und Texte). Store-Texte (A96) gehören nicht dazu.

## Besonders (zuerst, mit je zwei Vorschlägen)

Hier blieben Prüfer oder Fuchs hängen:

- **Analyse-Karte beim Aufholen** (Beispiel: „Vorher noch: Reisen werden erkannt · 12.000 von 40.000 Fotos“, Schlüssel
  `Vorher noch: %@`): Laien verstanden „vorher noch“ nicht und sahen zwei Zahlen mit verschiedenen Gesamtzahlen. Die große
  Zahl bleibt mit Absicht dort stehen, wo die Analyse aufgehört hat (keine Zahl springt zurück); diese Zeile muss sich
  bewegen (nichts steht über 10 Sekunden still, Befund Z122). Gesucht ist ein Satz, der sagt: Albumist prüft kurz die
  Schritte davor und macht dann bei der großen Zahl weiter.
- **„Vorschau ausgeblendet“** ohne Grund: Ein Laie weiß nicht, warum und wie er die Vorschau wieder sieht.
- **Startseite, Ring und Zeile** (Fuchs, Befund Z245: „Die Zahlen passen doch nicht?“): zwei Zeilen mit verschiedenen
  Gesamtzahlen, zum Beispiel „450 von 7.000 Fotos sortiert“ über „9.999 von 10.000 Fotos analysiert“. Der Ring zählt nur
  Fotos aus den Bereichen unter „Zählt als sortiert“. Die Wörter dafür („gezählte Fotos“, „Zählt als sortiert“) bitte so,
  dass der Unterschied ohne das kleine „i“ klar ist.
- **Filter „Offen / Unsicher / Ignoriert“** in Alltagswörtern; „Ignorieren“ mit dem Symbol durchgestrichenes Auge heißt in
  iOS „Ausblenden“, Albumist ändert dabei aber nichts an der Mediathek.

## Ausführung Work (vorbereitet)

1. Zweig `chatgpt/a144-lektorat-r1` von Research-main; Commits mit „[skip ci]“.
2. Reihenfolge: „Besonders“ und Glossar, dann alle deutschen Texte, dann Englisch, zuletzt `InfoPlist.xcstrings` und
   `AppShortcuts.xcstrings`. Nach jedem Teil committen.
3. Wird es zu viel: den PR mit dem Fertigen öffnen und sagen, wo du aufgehört hast; der Rest kommt als r2.
4. Weicht etwas von den Angaben hier ab (Zahl der Schlüssel, Dateien, Stellen), so stehen lassen und im PR nennen.

## Aufwand für Work

Groß: etwa 60 bis 120 Minuten, in Teilen erlaubt.

## Gegenprüfung (Claude)

16.12. 18:50, PR #35 @a3aeead: **kein Befund, übernehmbar als Teillieferung.** 40 Zeilen aus `Localizable.xcstrings`: alle
Schlüssel gibt es bei `fbc679f4`, `de_alt` und `en_alt` sind wortgleich mit dem Katalog, und in allen Vorschlägen und
Alternativen bleiben die Platzhalter (`%@`, `%lld` …) unverändert. Zwei Zeilen sind die Paketbeispiele aus dem Auftrag.
Keine App-Dateien geändert; Datenschutz-Abgleich sauber. Hinweis: 10 Zeilen betreffen Texte, die r1 als „in Arbeit“
ausnahm (Aufhol-Überschrift, Unsortiert-Filter, Ignorieren, Animation überspringen, Deine Welt); der Design-Strang nimmt
sie nur als Anregung für seine Entwürfe. Die Wortwahl prüft der Design-Strang beim Übernehmen mit Stichproben.
