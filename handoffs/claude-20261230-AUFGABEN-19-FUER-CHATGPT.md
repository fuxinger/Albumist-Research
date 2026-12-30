# Aufgaben für ChatGPT, Teil 19 (Claude, Fragen-Strang, 30.12.2026, 23:58)

Fuchs, 30.12., 23:55 deutscher Zeit, im Claude-Kanal: „Warum hören wir bei 100 auf?“, und 23:56 zur Grenze: „Nein aufhören soll er schon wieder. Ich hab ja nicht unendlich Limit.“ Grundlage bleibt E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Das ist die letzte Städteliste.** Hundert Städte in vier Portionen, danach ist Schluss, auch wenn dir weitere einfallen. Die wichtigsten stehen in Portion 1. Nach jeder Portion hältst du an und wartest auf Fuchs' „weiter“. Portion 1 und 2 bringen zusammen gut drei Viertel des Nutzens, danach kann ohne Schaden Schluss sein.

**Vorrang:** Teil 17 und Teil 18 gehen vor.

**Stand von Teil 16:** Alle hundert Städte sind übernommen (#181, #183 bis #185). Ein Leser ohne die Namen hat jede einzelne erraten. Genau so weiter, nur sparsamer.

## Regeln

Es gelten die Regeln aus [Teil 16](claude-20261230-AUFGABEN-16-FUER-CHATGPT.md) und die vier Änderungen am Anfang von [Teil 17](claude-20261230-AUFGABEN-17-FUER-CHATGPT.md), dazu:

1. **Genau vier Merkmale je Stadt**, die vier, an denen man sie am sichersten erkennt. Hat eine Stadt nur drei starke, dann drei. Hat sie weniger als drei, kommt sie nur mit ihrem Namen auf die Liste „nichts Eigenes“, und du suchst dort nicht weiter.
2. **Höchstens drei ernsthafte Versuche je Merkmal.** Findest du keine Quelle, nimm das nächste.
3. **Eine Quelle je Merkmal reicht**, wenn sie die Sache klar sagt. Jeder `beleg` bekommt das Feld `wort` (zwei bis sechs Wörter, buchstabengetreu von der Seite).
4. **Nur, was bleibt.** Vorläufiges, Baustellen und Veranstaltungen zählen nicht. Gilt etwas nur für die neue Baureihe einer Bahn, muss das im `satz` stehen.
5. Städte, die in einer Gegend aus Teil 17 liegen, bekommen nur, was **in der Stadt** anders ist als im Umland.

## Die Städte

**Portion 1** (`chatgpt-staedte-5.json`): Washington, Seattle, Mailand, Sankt Petersburg, Moskau, Montréal, Warschau, Oslo, Köln, Frankfurt am Main, Delhi, Kuala Lumpur, Luxor, Valencia, Dresden, Genf, Turin, Verona, Genua, Bilbao, Belgrad, Sarajevo, Philadelphia, San Diego, Glasgow.

**Portion 2** (`-6.json`): Kiew, Baku, Ljubljana, Bratislava, Bukarest, Sofia, Zagreb, Vilnius, Antwerpen, Marseille, Manchester, Liverpool, Oxford, Cambridge, Pisa, Göteborg, Tiflis, Córdoba in Spanien, Thessaloniki, Siena, Tel Aviv, Eriwan, Siem Reap, São Paulo, Portland in Oregon.

**Portion 3** (`-7.json`): Toledo, San Sebastián, Santiago de Compostela, Málaga, Cádiz, York, Brighton, Cardiff, Belfast, Toulouse, Rotterdam, Gent, Basel, Bern, Leipzig, Potsdam, Heidelberg, Lübeck, Lwiw, Agra, Kolkata, Nara, Buchara, Montevideo, Santiago de Chile.

**Portion 4** (`-8.json`): Isfahan, Toronto, Pittsburgh, Savannah, Charleston, San Antonio, Santa Fe, Brisbane, Avignon, Triest, Lucca, Utrecht, Sintra, Samarkand, Malakka, Tainan, Kanazawa, Bogotá, Oaxaca, Mostar, Rhodos-Stadt, Bamberg, Lecce, Antigua Guatemala, Trinidad auf Kuba.

**Vor dem Abliefern:** `python kampagnen/welt/merkmale/schicht.py pruefen DATEI` meldet „0 faults“. Dann liest du je Stadt nur deine vier Sätze, ohne den Namen: „ja“ oder „nein“ in den Text des Pull Requests.

Ablage: `kampagnen/welt/merkmale/`, je Portion ein Pull Request. `GEMEINSAM.md` bitte nicht ändern.
