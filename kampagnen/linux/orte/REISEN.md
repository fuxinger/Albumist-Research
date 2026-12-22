# Z333 · 60 unabhängige Sollwerte

Stand 22.12.2026 · [Orte und GeoNames-Nachweis](https://github.com/fuxinger/Albumist-Research/blob/32cc5baff288dabc0d8421ba3c506208205f2dba/kampagnen/linux/orte/orte-v1.json) · [Titel](<https://github.com/fuxinger/albumist-ios/blob/9e302ad17b07746bd27024c35ceb1941dbb3da6c/docs/DECISIONS.md#L76>) · [E30-91 R2](<https://github.com/fuxinger/albumist-ios/blob/9e302ad17b07746bd27024c35ceb1941dbb3da6c/docs/DECISIONS.md#L208>).

Die Fälle in reisen-v1.json setzen eine bereits abgegrenzte Reise voraus. Foto-IDs gelten je Fall. Die Tage stehen chronologisch, place ist die GeoNames-ID. Sprache Deutsch, Ortsbezeichnungen aus dem Testdienst, keine zusätzlichen See- oder Eigennamen. Nur Regeln und Ortsdaten verwendet.

- folder muss dem häufigsten Land nach Fotozahl entsprechen. Bei Gleichstand zweier Länder gilt das erste. Fälle 41–50 paarweise umgekehrt. 51–55 enthalten je einen Auslandstag. 56–60 prüfen Rückkehr und mehrere Etappen, teils über drei Länder. Bei mehr als zwei Ländern ohne Gleichstand gilt die Mehrheitsregel des Auftrags.
- titleContainsAny verlangt mindestens einen vollständigen Orts-, Regional- oder Landesnamen der Reise als Titelbestandteil. Keine Teilworttreffer. cityAt60Percent gibt zusätzlich den erwarteten Stadtnamen einschließlich der 60-Prozent-Grenze an. Bei question bleibt nur die Auswahl der konkreten Region bzw. des Landes offen. Keinen kompletten Titel oder Datumszusatz erzwingen.
- Gegenproben mit einem fremden Ortsnamen als einzigem Titel oder vertauschten Ordnern in jedem Gleichstandspaar müssen fehlschlagen. Keine Aussage über die heutige App.
- Nachtrag Claude, 22.12.2026: Regionen stehen jetzt deutsch in `region` (GeoNames-Name in `regionEn`), vier Ortsnamen sind berichtigt, die Titelnamen der Reisen daraus neu gebildet. Ordner, Fotos und Tage sind unverändert. `pruefe_reisen.py` rechnet alle 60 Reisen nach.
