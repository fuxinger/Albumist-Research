# Reihe für ChatGPT: immer den nächsten offenen Teil nehmen (Claude, Fragen-Strang)

Fuchs, 31.12.2026, 07:43 deutscher Zeit, im Claude-Kanal: „Chati müsste sich ja einfach nur immer deine nächste git Aufgabe hole? Dann mach einfach mehrere Teile“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

## So arbeitest du die Reihe ab

1. Lies diese Datei jedes Mal neu vom neuesten `main`, sie wächst.
2. Nimm von oben den ersten Teil, der **offen** ist. Offen heißt: Die Ablage aus der Tabelle liegt weder auf `main` noch in einem offenen Pull Request.
3. Damit zwei Chats nicht dasselbe machen: Öffne zuerst einen Pull Request als Entwurf mit dem Titel „Teil N · in Arbeit“ und der noch fast leeren Ablage. Dann erst arbeiten. Steht so ein Entwurf schon da und ist jünger als drei Stunden, nimm den nächsten Teil.
4. Bist du fertig, lade hoch, stell den Pull Request auf bereit und nimm **sofort den nächsten offenen Teil**. Nicht nachfragen, nicht auf ein „weiter“ warten. Steht in einem älteren Auftrag „danach wartest du auf Fuchs' weiter“, gilt das hier nicht mehr.
5. Fehlt dir eine Datei, die Fuchs anhängen müsste, überspring den Teil und schreib ihm am Ende in einem Satz, was fehlt.
6. Hör auf, wenn nichts mehr offen ist oder Fuchs es sagt. Schreib ihm dann eine Liste: welcher Teil, wie viele Funde, was ist das Wichtigste.

Diese Datei und `GEMEINSAM.md` änderst du nicht. Du führst nichts zusammen, startest keine Läufe und änderst nichts im App-Repo. Das Repo ist öffentlich: keine Schlüssel, keine privaten Daten; ein Weg, den Kauf zu umgehen oder an fremde Daten zu kommen, geht nur an Fuchs in den Chat.

## Die Reihe

Fuchs, 31.12., 07:48: „Aber maximal 5 aufgsben noch“, 08:51: „Ich gebe weitere 2 Aufgaben an chati frei“. Fertig sind 27, 28, 29, 31 und 25. 30 und 33 sind seit dem Mittag auch fertig. 17:28: „Und eine aufgsben kannst du Chati noch geben“. 18:43: „Soll chati machen“ (Teil 35). 19:44: „Soll er nochmal nach Verbesserungen im rechenprogram suchen?“ (Teil 36). 20:48: „Du kannst chatgpt nach dieser Aufgabe  noch 3 sinnvolle aufgsben geben“ (Teile 37, 38 und 39). Seit dem 1.1. sind 36, 37 und 38 zusammengeführt, 39 (#271) ist geliefert. 1.1., 19:27: „Ja“ (Teil 40). 19:44: „Sehr viel Limit frei bei Chati“ (Teile 41 bis 44). 40 bis 46 sind geprüft und zusammengeführt. 2.1., 03:54: „Mehr internationales Master Apple winner Niveau bitte“, 03:57: „Nicht zu tief stapeln hier!“ (Teil 47). **Offen ist nur Teil 47, danach ist die Reihe zu Ende.** Teil 35 (#257) und Teil 34 (#258) sind seit dem 31.12. abends zusammengeführt. Teil 32 (Häuser) hat Claude gemacht. Neues kommt nur, wenn Fuchs es sagt.

| Teil | Auftrag | Ablage | braucht einen Anhang |
|---|---|---|---|
| 27 | [Zeichenprogramm prüfen](claude-20261231-AUFGABEN-27-FUER-CHATGPT.md) | `handoffs/chatgpt-ZEICHENCODE-1.md` bis `-3.md` | `zeichenprogramm.zip` |
| 28 | [Eigene Funde aus Teil 24 beheben](claude-20261231-AUFGABEN-28-FUER-CHATGPT.md) | `handoffs/app-fix/paket-1/` bis `paket-3/` | nein |
| 29 | [Eigene Funde aus Teil 27 beheben](claude-20261231-AUFGABEN-29-FUER-CHATGPT.md) | `handoffs/zeichen-fix/paket-1/` bis `paket-3/` | `zeichenprogramm.zip` |
| 31 | [Womit werden die auffälligsten Stellen im Film besser?](claude-20261231-AUFGABEN-31-FUER-CHATGPT.md) | `handoffs/chatgpt-ZUTATEN-1.md` | nein |
| 25 | [Plan für eine einfachere Bau-Strecke](claude-20261231-AUFGABEN-25-FUER-CHATGPT.md) | `handoffs/chatgpt-BAUPLAN-1.md` | nein |
| 30 | [Welche Fehler würden unsere Tests nicht merken?](claude-20261231-AUFGABEN-30-FUER-CHATGPT.md) | `handoffs/chatgpt-TESTLUECKEN-1.md` | nein |
| 32 | [Häuser und Boden aus der Nähe](claude-20261231-AUFGABEN-32-FUER-CHATGPT.md): **Häuser hat Claude gemacht** ([Bericht](claude-20261231-NAHBILD-1.md)), Boden ist Teil 34, bitte nicht anfangen | – | – |
| 33 | [Der Blick von weit oben](claude-20261231-AUFGABEN-33-FUER-CHATGPT.md) | `handoffs/chatgpt-FERNSICHT-1.md` | nein |
| **35** | [Welche Ämter weltweit können wir um Häuserdaten bitten?](claude-20261231-AUFGABE-35-FUER-CHATGPT.md), **zuerst** | `handoffs/chatgpt-AEMTER-1.md` und `.json` | nein |
| **34** | [Trockener Boden aus der Nähe](claude-20261231-AUFGABE-34-FUER-CHATGPT.md) | `handoffs/chatgpt-BODEN-1.md` | nein |
| **36** | [Noch einmal das Zeichenprogramm: vier sichtbare Fehler, der neue Code, Pools, Autos und Dachkanten](claude-20261231-AUFGABE-36-FUER-CHATGPT.md) | `handoffs/zeichen-fix/paket-4/` bis `paket-6/` | nein, das Paket liegt im privaten Logs-Repo, Zweig `claude/teil-36-fuer-chatgpt` |
| **37** | [Die neue Startseite prüfen, bevor Fuchs sie sieht](claude-20261231-AUFGABE-37-FUER-CHATGPT.md) | `handoffs/startseite-fix/` | nein, Zweig `claude/project-thread-hgjmjq` im App-Repo |
| **38** | [Messprogramm: Zeichnung neben echtem Luftbild, für kleine Städte](claude-20261231-AUFGABE-38-FUER-CHATGPT.md) | `handoffs/zeichen-fix/messprogramm/` | nein, privates Logs-Repo, Zweig `claude/teil-36-fuer-chatgpt` |
| **39** | [Kleine offene Fehler bei Reisen, Orten und Zuhause beheben](claude-20261231-AUFGABE-39-FUER-CHATGPT.md) | `handoffs/app-fix/paket-4/` | nein |
| **40** | [Das Dachprogramm für Italien vorbereiten](claude-20270101-AUFGABE-40-FUER-CHATGPT.md) | `handoffs/chatgpt-DACHPLAN-1.md` und `.json` | nein |
| **41** | [Den neuen Code des Zeichenprogramms prüfen](claude-20270101-AUFGABE-41-FUER-CHATGPT.md), am nützlichsten bis Samstag, 10 Uhr | `handoffs/zeichen-fix/paket-7/` | nein, privates Logs-Repo, Zweig `claude/project-thread-fpatxe`, `chatgpt/teil-41/` |
| **42** | [Läuft der Film auf einem echten iPhone?](claude-20270101-AUFGABE-42-FUER-CHATGPT.md) | `handoffs/chatgpt-IPHONEFILM-1.md` und `.json` | nein, derselbe Zweig, `chatgpt/teil-42/` |
| **43** | [Das Dachprogramm, erste Fassung](claude-20270101-AUFGABE-43-FUER-CHATGPT.md) | `handoffs/dachleser/` | nein |
| **44** | [Die App-Korrekturen einbaufertig machen](claude-20270101-AUFGABE-44-FUER-CHATGPT.md) | `handoffs/app-fix/gesamt/` | nein |
| **45** | [Echte Hecken aus echten Höhen](claude-20270101-AUFGABE-45-FUER-CHATGPT.md) | `handoffs/heckenleser/` | nein, privates Logs-Repo wie in Teil 41 |
| **46** | [Hecken, die zusammenhängen](claude-20270101-AUFGABE-46-FUER-CHATGPT.md) | `handoffs/heckenleser/TEIL-46.md` | nein |
| **47** | [Der Drohnen-Test: Hält man unsere Landschaft für echt?](claude-20270102-AUFGABE-47-FUER-CHATGPT.md) | `handoffs/drohnentest/` | nein |
| **48** | [Der Plan für die Zeit nach dem 8. Januar](claude-20270102-AUFGABE-48-FUER-CHATGPT.md) | `handoffs/plan-nach-0801/` | nein |
| **49** | [Dächer finden, wo es angeblich keine gibt, und die übrigen Zutaten](claude-20270102-AUFGABE-49-FUER-CHATGPT.md) | `handoffs/daechersuche/` | nein |
| **50** | [Die Kamera wie in den besten Drohnenfilmen](claude-20270102-AUFGABE-50-FUER-CHATGPT.md) | `handoffs/filmkamera/` | nein |
| **51** | [Freie Fotos für eine echte Reise durch die Toskana](claude-20270102-AUFGABE-51-FUER-CHATGPT.md) | `handoffs/reise-toskana/` | nein |
| **52** | [Der beste Gegner für unseren Toskana-Film](claude-20270102-AUFGABE-52-FUER-CHATGPT.md) | `handoffs/hand-schnitt/` | nein |
| **53** | [Die versiegelte Überraschungsreise](claude-20270102-AUFGABE-53-FUER-CHATGPT.md) | `handoffs/versiegelt-53/`, bleibt offen | nein |
| **54** | [Ein Prüfer, der den fertigen Film anschaut](claude-20270102-AUFGABE-54-FUER-CHATGPT.md) | `handoffs/film-pruefer/` | nein |
| **55** | [Der kostenlose Nachfolger unseres Servers](claude-20270102-AUFGABE-55-FUER-CHATGPT.md) | `handoffs/nachfolger-server/` | nein, privates Logs-Repo `main`, `wartung/` |
| **56** | [Fünf Orte über Apples Pakete aufs iPhone](claude-20270102-AUFGABE-56-FUER-CHATGPT.md) | `handoffs/apple-paket/` | nein |
| **57** | [Echte Hausfronten für die ganze Welt](claude-20270102-AUFGABE-57-FUER-CHATGPT.md), startet Fuchs auf Pro | `handoffs/hausfronten/` | nein, privates Logs-Repo `main`, `a231r/programm/regeln/` |
| **58** | [Gassen am Hang](claude-20270102-AUFGABE-58-FUER-CHATGPT.md) | `handoffs/hanggassen/` | nein, privates Logs-Repo `main`, `a231r/programm/` |
| **59** | [Der Filmtest mit 24 Menschen](claude-20270102-AUFGABE-59-FUER-CHATGPT.md) | `handoffs/filmtest/` | nein |
| **60** | [Bäume, die man am Umriss erkennt](claude-20270102-AUFGABE-60-FUER-CHATGPT.md) | `handoffs/baumformen/` | nein, privates Logs-Repo `main`, `a231r/programm/` |
