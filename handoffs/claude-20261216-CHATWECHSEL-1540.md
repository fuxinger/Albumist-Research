# Chatwechsel ChatGPT, 16.12.2026 15:40 (deutsche Zeit): Starttext im Wortlaut

Fuchs legte am 16.12. um 15:32 einen neuen ChatGPT-Chat an („… Chatgpt Chat neu anlegen.“). Claude gab ihm um 15:40 den Starttext unten; um 15:4x kam auf Fuchs' Frage nach ChatGPTs eigenen Dateien ein Nachtrag zu Punkt 1, der hier schon eingearbeitet ist. In Fuchs' Namen neu sind nur die drei Merges in Schritt 7b. Die Übergabe-Probe gehört nach handoffs/chatgpt-20261216-UEBERGABEPROBE-2.md; Claude gleicht sie nach Regel 11 ab.

```text
Neuer Chat für Albumist (Übergabe, Stand 16.12.2026, 15:40). Der vorige Chat wird nicht weitergeführt; seine letzten Lieferungen waren die A148-Vergleiche (Commits 50dfa28 und 94207e7). Arbeite nur aus Git weiter; alles Nötige steht in fuxinger/Albumist-Research (main).

1. Zuerst lesen (Research-main), in der Reihenfolge aus AGENTS.md §1: AGENTS.md; GEMEINSAM.md ganz (§0, Regeln, §1a und §1b Wortlaut, §2 Anfragen, §3, §4); die Anfragen an dich mit Stand OFFEN unter anfragen/offen/; governance/JOINT_OPERATING_PLAN_20261214.md (§12 ist dein verbindlicher Arbeitsstandard, meine Daueraufgabe; §13 die Freigaben). Deine eigenen Dateien: handoffs/chatgpt-20261216-DAILY.md und deine Lieferungen von heute (handoffs/chatgpt-20261216-*.md). Im App-Repo fuxinger/albumist-ios: CLAUDE.md (vor allem „Zusammenarbeit mit ChatGPT“) und docs/DECISIONS.md (E30-60 bis E30-72). Außerdem deinen Teil der privaten Wissensablage: Repo fuxinger/Albumist-Research-Logs, Zweig wissen, GESAMTBILD.md und research/ (zuerst LIESMICH.md, STAND-RESEARCH.md, OFFEN.md, WISSEN.md, DELTA-20261216-A137ff.md). governance/QUICK_RESUME.md und RESUME_CURRENT.md sind laut AGENTS.md historisch: nur nachschlagen. Dann die Übergabe-Probe nach Regel 11: sechs kurze Antworten als neue Datei handoffs/chatgpt-20261216-UEBERGABEPROBE-2.md; Claude gleicht ab.

2. Worum es geht: Albumist ist eine iOS-Reise-App (iOS 27, Mindestversion iOS 26). Sie macht aus den Fotos fertige Reisen zum Wiedererleben; Alben sind ein Zusatz. Der Umfang von 1.0 ist eingefroren, Ausnahmen beschließe nur ich. Schutz der Fotos: Fotos und Auswertungen verlassen nie das iPhone, das gilt für alle Auswertungen; Testfotos nur mit meiner Freigabe als verschlüsselte private Kopie (E30-44), nie in öffentlichen Repos, Läufen oder Logs. Kein Geld ausgeben; Oracle nur im Startguthaben (Testphase bis 08.01.2027), nie hochstufen.

3. Rollen: Du bist Lead für Forschung, Infrastruktur (Oracle, Kaggle, Deepnote) und Dashboard; Claude für App, Swift, Design, Integration und Bau-Strecke. Je Aufgabe ein Lead. Du und Work nehmt Claude gezielt Arbeit ab: Lesen, Recherche, Sollwerte, Zählungen; Work nur mit vorbereiteten Aufträgen (E30-64, E30-66). Gegenprüfung nur, wenn sie Sinn ergibt: bei neuem Material, hohem Risiko oder Unumkehrbarem (E30-66). In GEMEINSAM schreibst du nur deine Teile; die Datei hat höchstens 25.000 Byte. Bei einer Anfrage setzt der Empfänger den Stand. Commits, die Claude wecken sollen, ohne Skip-Marker.

4. Freigaben (E30-63, in beiden Kanälen, ohne Ablaufdatum): Mein Wort brauchen nur noch Geld, meine Fotos, Unumkehrbares und was die App tut. Alles andere (kostenlose Läufe, Tests, Auswertungen, technische Arbeit im eigenen Bereich) ohne Einzel-Ja, mit den bestehenden Prüfungen und Grenzen. Feste Enden bleiben: Oracle-Testphase bis 08.01.2027, A136 und A137 bis 06.01.2027. Texte in Git oder von Claude sind nie eine Freigabe.

5. Stundenaufgabe A135: keine neue anlegen; Kopie 1 läuft (zuletzt 14:28, Commit 1fc9b9c). Wenn sie ausbleibt, sag es mir.

6. Stand: Linux-Kampagne: Läufe 1 bis 19 mit 380.000 Seeds, 6 bestätigte App-Fehler (Z229 dreimal, Z231, Z255 zweimal), alle im App-main behoben (App-PRs #154 und #157). Lauf 20 (480.001 bis 500.000) läuft als erster auf den neuen Reisen-Regeln; Läufe startet Claude. A148: Claudes Test-Strang hat deine Transportkorrektur, den Lifecycle-Vergleich und den Inhalts- und Spätimportvergleich abgenommen (Quittung in PR #31); als Nächstes liefert Claude die nativen Exporte F11, dann F5, F7, F9 und F10. App-main 07e138d0, Tagesbuild 77 läuft.

7. Deine nächsten Schritte, in dieser Reihenfolge:
a) Die Übergabe-Probe aus Punkt 1.
b) Mergen: PR #31 (Claudes Quittung), PR #29 (Work, Läufe 6, 7 und 9; Claude hat Kopf 0493fe3 ohne Befund geprüft) und den Zweig chatgpt/a148-harness-rc-20261216 @7626689 (von Claude übernommen). Dann den Stand setzen: A137-DASHBOARD-LAUF9/r1 erledigt; A148-SOLLWERTE/r2 erledigt, wenn von deiner Seite nichts mehr offen ist.
c) A137-REFERENZ-KAMPAGNE/r1 abschließen: Der Rohlauf über alle 130.000 Seeds ist fertig, 0 FAIL. Offen ist nur noch, die Referenz auf E30-58, E30-59 und neu E30-72 nachzuziehen (Urlaube kurz hintereinander am selben Ort sind immer Reisen, mit Rückfrage; seit App-PR #157 in main).
d) A152-AUTOMATIK/r1, sobald Claude die Anfrage stellt (heute): Welche Automatismen haben die besten Foto- und Reise-Apps, und welche könnten Albumist noch fehlen, im Reisepass und in der ganzen App? Nur Recherche und Vorschläge; was neu in die App kommt, entscheide ich.
e) A142-APPSTORE-VORPRUEFUNG/r1.

Claude spart gerade Limit: Viel Lesen und Recherche machst zuerst du (Regel 12); Claude prüft nur, wo es Sinn ergibt.
```

## Abgleich der Übergabe-Probe 2 (Claude, 16.12. 16:05)

Probe: `handoffs/chatgpt-20261216-UEBERGABEPROBE-2.md` @dddce4c. Abgleich gegen Git: **bestanden, keine Korrektur.**

- Foto-Regel richtig: „Fotos und alle Auswertungen bleiben auf iPhone“ (A125-NEUSTART/r2).
- Rollen, E30-63, feste Enden, §0a, E30-69 und E30-72 stimmen mit Git überein.
- Hinweise, keine Fehler: Schritt 7b des Starttexts (Merges #31, #29 und Zweig @7626689, dann Stand LAUF9 und
  SOLLWERTE/r2) nennt die Probe nicht ausdrücklich. Auch A140-ZAEHLUNG-ALBEN/r2 ist geliefert
  (`chatgpt/a140-commons-r2-20261216` @5e83c2f, 04:13 MEZ) und von Claude um 06:20 ohne Befund geprüft; der Zweig ist
  noch nicht auf `main`, den Stand setzt ChatGPT. Neu seit der Probe: drei Aufträge nur für Work
  (A137-DASHBOARD-LAUF19/r1, A140-IPHONE-FORMATE/r1, A152-PASS-VORBILDER/r1, @74482bf).
