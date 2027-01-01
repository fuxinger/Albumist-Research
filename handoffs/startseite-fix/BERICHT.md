# Teil 37 · Prüfung der neuen Startseite

Arbeitsstand am 01.01.2027, App `c87c49f8` (PR #335 und #336).

- `VoyageStart.swift:60, 300–316` und `VoyageStory.swift:76–122`: Die ungebundene Vorbereitung kann nach dem Überspringen noch in die Fotoarbeit eintreten. Abbruchpfade werden geprüft.
- `VoyageStart.swift:170–197` und `VoyageSearch.swift:44–50`: Der Suchhintergrund kann die vorige Vorschau behalten, wenn die letzte Reise verschwindet. Abgleich mit den Vorschau- und Leermediathekpfaden läuft.
- `VoyageStrip.swift:185–197`: Bei fehlgeschlagener Metal-Zuteilung fällt das Ergebnis aus dem Cache. Die Folge für das erneute Anstoßen im Ruhezustand wird geprüft.

Die endgültigen Proben und Patches folgen hier im selben Entwurf.
