# A152-AUTOMATIK/r1: Welche Automatismen fehlen Albumist? (Recherche, nur Vorschläge)

```text
ID: A152-AUTOMATIK/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Recherche, Bericht), Claude (Einordnung, Entwürfe, App)
Klasse: A (Punkt 1: lesen, recherchieren, Bericht; öffentliches App-Repo)
Stand: ÜBERNOMMEN (Bericht geliefert, Einordnung bei Claude)
Zeit und Basis: 16.12.2026 15:50, Research-main @60739e0; App-main @07e138d0 (öffentlich: github.com/fuxinger/albumist-ios)
Freigabe: keine nötig (Klasse A); Auftrag Fuchs 16.12. 12:36 im Claude-Strang (Wortlaut unten); Starttext des neuen Chats 15:40, Schritt d
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [Automatismen @d34e802](https://github.com/fuxinger/Albumist-Research/blob/d34e8029ec76326062dcad3f7b539867cf3f9434/handoffs/chatgpt-20261217-A152-AUTOMATIK.md), 17.12.2026.
Abnahme: handoffs/chatgpt-…-A152-AUTOMATIK.md mit Tabelle und Kurzliste (unten); Claude ordnet ein und legt Fuchs vor
```

## Warum

Fuchs am 16.12.2026 um 12:36 (deutsche Zeit) im Claude-Strang, Wortlaut: „Kann man den Reisepass nochmal auf eine andere
qualitatives und designtwchnksche Level heben? Was wäre denn noch möglich. Automatische Stempel wenn Bilder da sind ist auf
jeden Fall geil. Noch mehr autatismen? Generell in der ganzen App? Prüf mal alles“

Den Reisepass baut Claudes Design-Strang als Entwurf 3 (A93, nach Entwurf B). Die Frage nach weiteren Automatismen ist
Recherche ohne App-Code, also zuerst deine Aufgabe (E30-47, Regel 12).

## Bitte

1. **Was Albumist heute schon selbst tut** (aus dem App-Repo: `docs/CODEMAP.md`, `docs/DECISIONS.md`, `CLAUDE.md`): Reisen
   erkennen und benennen, Vorschläge, Alben, Film-Angebot, Länder und Orte zählen, Reisepass-Plan (A93). Kurz, mit Datei.
2. **Was die Besten automatisch tun**, Stand Dezember 2026, jede Aussage mit Link und Abrufdatum: Foto-Apps (Apple Fotos,
   Google Fotos), Reise-Apps (zum Beispiel Polarsteps und Länderzähler), Tagebuch-Apps (Apple Journal, Day One). Dazu Apples
   eigene Wege, mit denen eine App selbst etwas tut: zum Beispiel Hintergrundaufgaben, Mitteilungen, Widgets, Live
   Activities, App Intents und Kurzbefehle, Spotlight, Vorschläge fürs Tagebuch. Für iOS 27 nur Apples aktuelle Angaben,
   nicht das Trainingswissen; was sich nicht belegen lässt, als Annahme kennzeichnen.
3. **Tabelle je Automatismus:** was er tut; wer ihn hat (Quelle); was der Nutzer davon hat; ob er zu Albumists Regeln passt
   (alles bleibt auf dem iPhone; keine stille Änderung an der Mediathek, jede Änderung sieht der Nutzer vorher und kann sie
   rückgängig machen, ein Automatismus darf also vorschlagen, nicht still anlegen); Apples Weg dafür; Aufwand grob
   (klein, mittel, groß); Empfehlung: „1.0, nur als Ausnahme durch Fuchs“, „Später / 1.1“ oder „nein“, mit einem Satz Grund.
4. **Kurzliste:** die fünf besten Vorschläge für Fuchs, je ein Satz und die Empfehlung. Ideen anderer Apps übernehmen, nie
   ihr Aussehen.

Nicht: App-Code, Fotos von Fuchs, externe Jobs, Kosten. Kein Tor. Der Umfang von 1.0 ist eingefroren: Neues sind nur
Vorschläge; was in die App kommt, entscheidet Fuchs.

## Planungsgrenze

Kommt nach den Schritten b und c des Starttexts (LAUF9, SOLLWERTE/r2, REFERENZ-KAMPAGNE abschließen); danach sind höchstens
drei Anfragen Claude → ChatGPT offen.

## Aufwand

Ein bis zwei Chat-Läufe.
