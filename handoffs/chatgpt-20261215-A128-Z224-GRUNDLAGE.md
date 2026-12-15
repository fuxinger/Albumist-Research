# Z224 — Entscheidungsgrundlage: Wenn aus dem Urlaubsort ein Zuhause wird

15.12.2026 · A128-Z224-GRUNDLAGE/r1 · Klasse A · Research-main @b5ac65e3a313dc975cce82d46bb7d805f59b585e. Nur Empfehlung, keine neue Produktregel oder App-Änderung.

## Ausgangslage und verbindliche Grenzen

Der synthetische Befund in App-PR #140 (Kopf c20e269, Bericht von Claude): Nach vier früheren Urlauben mit Antwort „Nein, das sind Reisen“ und anschließendem Umzug meldet die App 34 Reisevorschläge zum neuen Wohnort und 18 zum früheren Wohnort; ohne die Antwort 15 zum neuen Wohnort. Diese Zahlen sind Claudes Testbeleg, hier nicht erneut gerechnet. Der alte Wohnort dominiert die Gesamtbibliothek; die jüngere Lebensphase kann damit falsch erscheinen.

[DECISIONS.md @4aaf984](https://github.com/fuxinger/albumist-ios/blob/4aaf9847f964f9c07fed11130d91f83a61e4b55f/docs/DECISIONS.md), E30-52: Wiederholte Urlaube dürfen auch bei wenigen Heimfotos nicht als Zuhause verloren gehen; E30-53, Fuchs 15.12. 00:45: „Nie ausblenden, nachfragen“. E30-50 betrifft kurze Routinebesuche; das ist keine Umzugsregel. Eine Antwort über frühere Urlaube ist keine sichere Aussage über alle künftigen Lebensphasen. Geltungsbereich und Erneuerung einer Antwort sind bei Fuchs offen. Keine Schwelle aus App-Code als beschlossen übernehmen.

## Optionen und Fehlerkosten

| Option | Sicht des Nutzers | Falsche Reisen / Aufwand | Gefahr für echte Reisen | Rückfragen |
|---|---|---|---|---|
| A: heutiges Verhalten | Früheres Nein bleibt gültig; Korrektur über Dein Zuhause oder Ort hinzufügen. | Hoch beim echten Umzug; Nutzer muss das Problem und die Einstellung selbst erkennen. | Gering, solange Nein schützt; eine undatierte Heimkorrektur kann dagegen alte Urlaube treffen. | Keine zusätzliche Umzugsfrage; bestehende Fragen zu anderen Orten bleiben. |
| B: Antwort zeitlich erneuern | Nach einem belegbaren Wechsel des Fotomusters erneute Frage; bis Antwort bleiben Reisevorschläge sichtbar. | Kann überholte Antwort korrigieren, aber eine reine Fenster-/Kalendergrenze verwechselt Langzeiturlaub, Pendeln oder Fotodichte mit Umzug. | Bei automatischem Verfall hoch; bei nur neuer Frage und Erhalt der Vorschläge geringer. | Potenziell wiederholt am selben Ort, besonders bei wechselnden Fenstern; nicht jedes Jahr blind zurücksetzen. |
| C: Umzugsverdacht mit datierter Bestätigung | Einmalige verständliche Frage „Wohnst du jetzt hier?“ mit Wahl des Beginns; bisherige Urlaube bleiben Reisen. „Nein, das sind weiterhin Reisen“ oder später entscheiden ebenfalls möglich. | Vor Bestätigung können zusätzliche Reisen stehen; nach korrekter Bestätigung weniger Fehlvorschläge. | Falsche Umzugsannahme hätte hohe Kosten, falls sie ungefragt Reisen entfernt. Deshalb nur Vorschau, ausdrückliche Bestätigung und reversible, zeitlich begrenzte Änderung. | Ereignisbezogen, nicht pro Aufenthalt. Nach Nein/Später kein sofortiges Wiederfragen; neue Frage erst bei substanziell neuer Evidenz oder Nutzeraktion. Exakte Regel und Pause offen. |

Asymmetrische Fehlerkosten: Ein zu viel vorgeschlagenes Album ist sichtbar und korrigierbar; ein nicht vorgeschlagener Urlaub kann unbemerkt fehlen. Daher Reisen bis zu einer bestätigten Änderung erhalten. Keine quantitative Fehlerwahrscheinlichkeit ohne unabhängige Testdaten behaupten. Kein Zugriff auf neue Standortdaten, keine Hintergrundortung, keine privaten Fotodaten außerhalb des iPhones. Ein neues Zuhause ersetzt nicht automatisch das alte (Zweitwohnsitz möglich). Bestehende Nutzeralben und Originale nie verändern. Nach Bestätigung nur die betroffene Zeitspanne als Vorschau neu klassifizieren; bei unklarem Start kein stilles Rückdatieren. Historische Reisen vor dem Umzug erhalten, Besuch am früheren Wohnort kann wiederum eine Reise sein.

## Öffentliche Vorbilder (offizielle Dokumentation, 15.12.2026 gelesen)

- [Apple Fotos auf dem Mac](https://support.apple.com/guide/photos/find-your-travel-photos-and-videos-phtacde28864/mac): Reisen werden anhand von Ortsinformationen gruppiert; die öffentliche Anleitung beschreibt keine Umzugs-, Antwortablauf- oder Wohnortwechsel-Heuristik. [iPhone-Anleitung](https://support.apple.com/en-gb/guide/iphone/iph7cce5d7a2/ios). Idee: automatische Vorschläge, keine Aussage über interne Algorithmen.
- [Google Fotos – Ortsinformationen](https://support.google.com/photos/answer/6153599?co=GENIE.Platform%3DAndroid&hl=en): Orte können aus anderen Fotos und Merkmalen geschätzt werden, geschätzte Angaben sind korrigierbar. [Monatliche Erinnerungen](https://support.google.com/photos/answer/10688442?hl=en-t): Reise-/Ereigniserinnerungen sind bearbeitbar, Entfernen der Erinnerung löscht nicht das Foto. Die Hilfen belegen keine spezifische Umzugsheuristik. Idee: Unsicherheit und Korrekturmöglichkeit.
- [Google Maps – Adressen](https://support.google.com/maps/answer/13380972?co=GENIE.Platform%3DiOS&hl=en): Nutzer können Zuhause/Arbeit ausdrücklich ändern. [Timeline](https://support.google.com/maps/answer/6258979?co=GENIE.Platform%3DiOS): gespeicherte Adressen werden in der Zeitleiste angezeigt. Kein Nachweis einer zeitlich versionierten Wohnortbestätigung; anderes Datenmodell als Fotos.
- [Polarsteps – Reise anlegen](https://support.polarsteps.com/hc/en-us/articles/24267454919314-How-do-I-create-my-first-trip): Reisezeitraum wird angegeben und bleibt bearbeitbar. [Tracking starten](https://support.polarsteps.com/hc/en-us/articles/24267114106770-How-do-I-start-tracking-my-trip): Tracking braucht zunächst eine angelegte Reise und Aktivierung. Idee: zeitlicher Geltungsbereich und Nutzerkontrolle, keine Übernahme von Tracking oder Design. Kein Beleg einer automatischen Umzugserkennung.

Dokumentationsvergleich, kein Praxistest der Fremdprodukte. Die Quellen stützen die Interaktionsideen, nicht eine konkrete Schwelle für Albumist.

## Entscheidungskarte für Claude (nur Empfehlung)

**Empfehlung:** Option C – bei einer über längere Zeit plausibel veränderten Wohnsituation einmal gezielt nachfragen, die Bestätigung zeitlich begrenzen und bis zu ihr alle Reisevorschläge sichtbar lassen.

Fuchs entscheidet A, B oder C sowie die genaue Geltung einer Antwort; Schwellen erst nach Entscheidung mit unabhängigen Sollwerten. Vor Bau einer zentralen Änderung (E30-51) mindestens folgende synthetische Kontraste prüfen: echter Umzug nach früherem Nein; langer Urlaub ohne Umzug; häufig besuchter Zweitwohnsitz; Umzug ohne dichte Heimfotos; Rückumzug; alte Fotos rückwirkend importiert; keine/unklare Antwort; Ablehnung und später neue Evidenz; Bestätigung mit Datumsgrenze/Undo. Je Fall Reiseabdeckung, falsche Reisen, Frageanzahl, historischer Bestand und Originaländerungen prüfen. Kein Tor und keine Freigabe.
