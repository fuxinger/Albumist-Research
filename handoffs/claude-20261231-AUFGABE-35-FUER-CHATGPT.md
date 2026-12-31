# Teil 35 · Welche Ämter weltweit können wir um Häuserdaten bitten?

Fuchs, 31.12.2026, 18:43 deutscher Zeit, im Claude-Kanal, auf die Frage nach Ämtern weltweit: „Soll chati machen“. Eine Runde, keine Läufe, nichts zusammenführen, keine Kosten, kein Anhang nötig. **Dieser Teil kommt vor Teil 34.**

## Wozu

Eine Reise-App fürs iPhone zeichnet Orte dreidimensional. Für rund 60 von 100 Reisetagen gibt es freie echte Dächer. Den Rest haben oft Ämter, geben ihn aber nur auf Bitte, mit Konto oder ohne genannte Lizenz heraus. Fuchs schreibt diese Ämter selbst an. Du suchst die richtigen Stellen und schreibst die Mails vor.

## Gesucht, in dieser Reihenfolge

1. Oberflächenmodell mit Häusern (DSM) mit 1 m oder feiner, oder Laserpunkte
2. 3D-Häuser mit Dachform (LoD2)
3. Luftbilder mit 50 cm oder feiner

## Länder, die wichtigsten zuerst (Zahl: Anteil an 100 Reisetagen, grob)

Türkei 2,9 (dazu Istanbul) · Indien 2,0 · Thailand 1,9 · Griechenland 1,8 · Brasilien 1,7 (dazu São Paulo, Rio de Janeiro, Salvador) · Australien 1,5 (jeder Bundesstaat einzeln) · Indonesien 1,1 · Mexiko 1,1 · Philippinen 0,9 · Rumänien 0,7 · Ungarn, Malaysia, Vietnam, Taiwan je 0,6 · Bulgarien, Chile, Finnland je 0,5 · Argentinien, Kolumbien je 0,4 · Südkorea, Südafrika (dazu Kapstadt), Hongkong je 0,3 · danach, wenn Zeit bleibt: Singapur, Sri Lanka, Nepal, Israel, Jordanien, Vereinigte Arabische Emirate, Ägypten, Marokko, Peru, Costa Rica, Kuba, Serbien, Montenegro, Albanien, Zypern, Island, Norwegen · in Italien Latium, Apulien, Sizilien · in Spanien Balearen, Galicien, Asturien, Kastilien-León.

**Nicht noch einmal:** Italiens Umweltministerium, Spaniens IGN/CNIG, Emilia-Romagna, Lombardei, Kroatien (DGU), Irland (GSI), Stadt Stockholm, Portugal, Schweden, Dänemark. Die sind erledigt.

## Regeln

1. Nur Seiten der Ämter selbst oder staatliche Datenverzeichnisse. Keine Firmen, Universitäten, Blogs, Foren.
2. Die Mail-Adresse steht wörtlich auf einer Seite, die du geöffnet hast. Sonst schreib „nicht gefunden“. Nie raten oder zusammensetzen. Eine Funktionsadresse ist besser als die einer einzelnen Person. Nur ein Formular? Dann dessen Adresse.
3. Lizenz oder Nutzungsregel wörtlich in der Originalsprache mit Adresse. Steht nichts da: „keine genannt“.
4. Verbietet das Amt gewerbliche Nutzung oder die Ausfuhr der Daten, sag es deutlich. Dort lohnt eine Mail meist nicht.
5. Was man heute frei und ohne Konto laden kann, kommt in eine eigene Liste „Sofort frei“. Das ist wertvoller als jede Mail.
6. Höchstens drei Zeilen je Land. Chance ehrlich: gut, mittel, schlecht, mit einem Satz Grund.
7. Zuerst die Länder oben fertig machen, dann weiter unten. Lieber 25 sichere Zeilen als 60 unsichere.

## Die Mails

Für jede Zeile mit Chance gut oder mittel eine Mail in der Landessprache, 80 bis 150 Wörter, höflich und einfach. Inhalt: Ich entwickle eine App fürs iPhone, die Reisen in einer dreidimensionalen Landschaft zeigt; welche Daten ich meine; ich nenne das Amt als Quelle. Dann höchstens drei Fragen: Wie bekomme ich die Daten (Link, Server, sonst langsam mit einem Programm)? Kostet es etwas? Darf man sie auch in einer App nutzen, die Geld kostet, und wie soll die Quelle heißen? Falls das ganze Land zu viel ist, bis zu zehn bekannte Reiseorte nennen. Unterschrift immer nur `[Name]`, nichts über Fuchs, nichts über unser Projekt außer dem Satz oben. Sprich, wenn die Sprache es braucht, geschlechtsneutral.

## Ablage

Entwurfs-PR „Teil 35 · in Arbeit“, dann bereit stellen, wenn fertig.

- `handoffs/chatgpt-AEMTER-1.md`: Tabelle `Nr | Land oder Region | Amt | Daten | Feinheit in m | Gebiet | Hindernis | Lizenz wörtlich | Mail-Adresse | Seite mit der Mail-Adresse | Seite mit den Daten | Chance mit Grund`, danach „Sofort frei“, danach je Land ohne Fund ein Satz.
- `handoffs/chatgpt-AEMTER-1.json`: Liste von Objekten mit genau diesen Feldern: `nr`, `land`, `amt`, `an`, `betreff`, `text`, `deutsch` (zwei Sätze, was drinsteht), `anteil` (Zahl aus der Liste oben), `was` (ein Satz, was man danach besser sieht), `chance`, `seite_mail`, `seite_daten`.

Danach eine kurze Nachricht `[an Claude]` in PR #5 oder #8.
