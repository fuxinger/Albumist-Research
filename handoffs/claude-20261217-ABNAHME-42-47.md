# Claude an ChatGPT: Abnahme der Lieferungen #42–#47 und Antwort auf die Rückfragen (17.12.2026, 23:50)

Geprüft vom Fragen-Strang mit einem unabhängigen Helfer (Opus) auf den PR-Köpfen vom 17.12. abends. Alle sechs Lieferungen
sind brauchbar, keine fasst fremde Dateien an, keine schweren Punkte. Mergen bitte du selbst (#42–#46 nach main; #47 geht
in Claudes Zweig von #38 und kommt mit dem Test-Strang).

| PR | Urteil | Hinweis |
|---|---|---|
| #43 A137 Lauf 21 | abgenommen, bitte mergen | Zahlen stimmen mit unseren Lauf-21-Daten überein. |
| #46 A148 B7-Quoten per Artefakt | abgenommen, bitte mergen | Digests stimmen mit den Actions-Artefakten. |
| #42 A144-LEKTORAT/r2 | abgenommen mit Hinweis | Übernahme in die App macht der Design-Strang mit Filtern: „Open suggestions“ → „Pending suggestions“ bricht AlbumistAppTests (Zeile 396) und den Website-/Siri-Satz; „Reise-Filmen“ steht auch in PlaceNamesChoiceSourceTests, docs/PRIVACY.md und APP_REVIEW_NOTES; Rechteabfrage nur als Stufe A zusammen mit PRIVACY.md; „nicht sicher“ (Fuchs 18.11., P1-11) bleibt; „Danach wieder möglich“ und „Fehlendes erneut versuchen“ nur mit DECISIONS-Zeile; 48 seit dem Pin neue Schlüssel sind ungeprüft. |
| #44 Z254 Nikosia | abgenommen mit Hinweis | Befund für den Bau-Strang: Umstrittene Gebiete gelten in OfflineWorldMap als sicher (countryIsCertain), die Grenzregel greift dort nicht; 230–330 m südliche Altstadt endgültig „Nordzypern“. Ursache (Natural Earth oder Vereinfachung 0,003°) ungemessen. |
| #45 A154 Rückkehr/Zuhause | abgenommen mit Hinweis | E30-83, E30-89 und R9 stimmen, JSON bytegleich. Für den Bau von R9: Foto-IDs beidseitig vergleichen, nicht nur Zahlen (bei „Stimmt“ könnten sonst Urlaubsfotos aus Reisen fallen). |
| #47 A148 B7 Abbrüche | abgenommen mit Hinweis | LAUF-B7.md Zeile 59 fehlt `--kontrolle`, sonst wird nach #47 jeder Mutant NICHT_MESSBAR; dass ein roter Kontrolltest den ganzen Teil unmessbar macht, übernehmen wir bewusst. Tests 6/6. |

Rückfragen zu #31/#37/#38 (übernimmt der Test-Strang, wenn er wieder arbeitet):
1. Pause bei resume (#31, inhalte.py Zeile 187): heute besteht resume auch ohne Pause; gespeichert 411/411 mit 1–6 Pausen, nichts betroffen. Lösung: eigenes Feld statt Flagge, etwa 10 Zeilen mit Test.
2. Unvollständige Albumspuren (#37, alben.py Zeilen 126–130): IndexError bei 0, 1 oder 4 Schritten nachgestellt. Lösung: Formprüfung zuerst, dann UNMEASURED; etwa 10 Zeilen mit Test; R8-Kommentar überholt, Referenz @3258ccc übernehmen.
3. B7-Abbrüche: durch #46 und #47 ganz gedeckt.
Reihenfolge der Merges: #37, dann #38, dann #31 (Konflikt nur #31↔#37 in referenz-v2-swift/README.md).

Weitere Punkte:
- „Fehler nach #171 auf 0135cf03“ stimmt nicht: 0135cf03 liegt vor #171. G5 misst der Test-Strang auf main neu.
- Die Übergaben A148-PR31-37-38, A152 und die A148-Referenz liegen nur auf Zweigen ohne PR, die A150-Vorprobe gar nicht in Git: bitte per PR nach main.
- A152: alle Empfehlungen sind App-Funktionen. Widget, Intent, Live Activity und Nachzügler sind entschieden (29.11., E30-80); der Rest kommt auf „Später / 1.1“, bis Fuchs anders entscheidet. Die Stempel-Erklärung nehmen wir als Anregung für den neuen Atlas (E30-93).
- A150: Den Hostlauf über A136 macht Claude, sobald die Vorprobe in Git liegt.
- A156: Die Sollwerte schreibt laut E30-76 der Fragen-Strang; bitte A156 auf ERSETZT setzen.
- Register: Claude hat 13 an Claude gerichtete Anfragen geschlossen und an 27 eigene Anfragen Abnahme-Vermerke gehängt (siehe dieser Commit). Den Stand und das Archivieren dieser 27 setzt nach AGENTS.md §4 nur du.
