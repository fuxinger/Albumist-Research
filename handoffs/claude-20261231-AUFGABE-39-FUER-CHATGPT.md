# Aufgabe für ChatGPT, Teil 39: kleine offene Fehler bei Reisen, Orten und Zuhause (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 20:48 deutscher Zeit: „Du kannst chatgpt nach dieser Aufgabe  noch 3 sinnvolle aufgsben geben“. Dies ist die dritte und letzte. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Behebe sechs bekannte kleine Fehler im Erkennen von Reisen und Orten, jeden mit einem Linux-Test, der vorher rot und nachher grün ist, so wie du es in Teil 28 gemacht hast.

App-Repo `fuxinger/albumist-ios`, neuester `main`. Lies zuerst `CLAUDE.md` und `docs/CODEMAP.md`. Alle Beispiele mit erfundenen Orten und Zeiten.

| Nr. | Was falsch ist | Hinweis aus unserer Untersuchung |
|---|---|---|
| 1 (Z866) | Spiegelt man eine Mediathek am Nullmeridian, findet die App andere Reisen (bei 1 von 57 echten Mediatheken 49 statt 45). Am 28.12. war das noch nicht so. | Regel F13a, `LibraryRuleTests.turnedWorld`. Vermutung, bitte prüfen: Orte werden auf ein Raster gerundet, dessen Kanten nach dem Spiegeln anders liegen, und an der Schwelle zum Zuhause oder zum regelmäßigen Ort kippt das Ergebnis. Zuerst eine erfundene Mediathek finden, die es zeigt, auch mit Pendeln und regelmäßigen Orten. Prüf dieselbe Art Kante überall, wo Orte gerundet werden. |
| 2 (Z738) | Eine noch einmal geladene Kopie eines Fotos verschiebt die Mitte eines Halts; dadurch kann ein Halt und mit ihm der Film wegfallen oder dazukommen. | `TripGeometryBuilder.dayGroups` fragt `isCopy` nur beim Zählen, nicht bei der laufenden Mitte und nicht bei `GeoMath.dayPoint`. Beispiel: Florenz mit drei Fotos auf 4,3 km Länge und Siena sind zwei Halte; mit einer Kopie des ersten Fotos ist es einer. |
| 3 (Z740) | Ein abgewählter Ort kommt unter anderem Namen wieder („Häufiger Ort in …“ mit fast denselben Fotos). | `DecidedPlaces` prüft Orte und Regionen, die Häufung innerhalb eines Ortes (`frequentPlace`) nicht. Regel „fast dieselben Fotos“ ab 90 %. Test in `DecidedPlacesRunTests`, Zufallsfall 29. |
| 4 (Z741) | Wer nur ein paar Stunden an einem Flughafen war und am selben Tag zurückflog, bekommt das Land gezählt, wenn ein Fensterfoto über diesem Land dabei ist und am Abflug kein Foto entstand. | `FlightTrack.mayBeInFlight`, `turnsBack`. Vorschlag: Nach mindestens 40 Minuten am Boden ist ein Rückflug kein Umkehren. |
| 5 (Z747) | Nach einem Umzug wiegt eine Serie von 30 Bildern so viel wie 30 einzelne Fotos, wenn die App abwägt, ob ein Ort überwiegend Zuhause ist. | Mindestgrößen zählen Serien schon einmal (`profile.shots`), andere Anteile zählen Fotos. |
| 6 (Z750) | Nach einem Umzug bleiben am neuen Zuhause Vorschläge stehen: ein „Häufiger Ort“ mit einem großen Teil der Fotos von daheim und kleine Orte direkt daneben. | Den „Häufigen Ort“ am neuen Zuhause nach derselben Umzugs-Regel beurteilen wie die Orte. |

**Grenzen:** Keine Regel ändern, die Fuchs beschlossen hat (`docs/DECISIONS.md`), keine neue Karte und kein neuer Text in der App. Alben, die der Nutzer schon hat, fasst keiner dieser Patches an. Alle vorhandenen Tests bleiben unverändert grün; braucht ein Fix eine andere Erwartung in einem alten Test, erkläre es und liefere ihn getrennt. Lässt sich ein Fehler nicht nachstellen, schreib das und liefere keinen Patch.

## Ablieferung

`handoffs/app-fix/paket-4/`: je Fehler ein Patch gegen den genannten `main`-Commit, einzeln anwendbar und auch nacheinander, dazu `BERICHT.md` mit Ursache, Test (rot und grün), Risiko und allem, was offen bleibt. Kannst du Swift nicht ausführen, sag es, wir rechnen alles nach. Eingebaut wird nach dem 6. Januar, dieser Teil eilt also nicht.

Eine Runde. Danach ist die Reihe zu Ende: Schreib Fuchs eine kurze Liste, was aus 36 bis 39 das Wichtigste war.
