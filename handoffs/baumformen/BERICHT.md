# Baumformen · 2. Januar 2027

**Die gebauten Sommerformen sind im Test unterscheidbar. Die Übereinstimmung mit echten Bäumen ist offen. Der harte Stufenwechsel fällt durch.** Stand zum [Auftrag](../claude-20270102-AUFGABE-60-FUER-CHATGPT.md) und zum vorab abgelegten [Messplan](MESSPLAN.md).

## Ergebnisse

| Prüfung | Ergebnis | Urteil |
|---|---|---|
| 20 Arten × 3 Alter × 6 Exemplare | 360 verschiedene Modelle, vier Stufen | gebaut |
| Nur schwarze Form, Ziel 80 % | vorn 326/360 (90,6 %), seitlich 336/360 (93,3 %) | erreicht für synthetische Formen |
| Gegen je zehn freie Fotos, Ziel 17 Arten | 0/20 mit vollständiger Referenzgruppe, 0 Fotos gewertet | unbelegt |
| Dreiecke nah, mittel, fern, Maske | maximal 3.680 / 570 / 58 / 2 | eingehalten |
| 50.000 Instanzen | 2.134.416 Dreiecke, 29.750.344 Byte | statisches Datenbudget eingehalten |
| Höchstens 1 Pixel bei 160 / 48 / 16 Pixeln Höhe | maximal 19,80 / 13,34 / 11,18 Pixel | verfehlt |

![Zwanzig Strichumrisse, auf gemeinsame Felder eingepasst](umrisse.svg)

**Erkennung** – Der nächste Nachbar minimiert die Zahl abweichender Pixel im 64 Pixel hohen binären Bild. Alle 20 Klassen bleiben getrennt. Lernmenge Saat 0–5, Prüfung 100–105, alle Alter, keine Farbe, keine Größenangabe. Die absoluten Höhen sind normiert. Frontal am schwächsten ist die Mango mit 10/18, seitlich die Steineiche mit 11/18. Der Versuch erkennt die eigenen Baupläne wieder. Er ist kein Nachweis menschlicher Erkennung. Die erste Messung hatte ebenfalls 326 und 336 Treffer. Danach habe ich den zu breiten Zypressengipfel und die Wedelbiegung korrigiert und dieselben Prüfsaaten nochmals ausgewertet. [Einzelwerte](werte.json)

**Fotoprüfung** – Keine geeignete Sammlung mit je zehn unabhängigen, belegten Seitenansichten gefunden. [CurioTreeData](https://huggingface.co/datasets/BreadboardLabs/CurioTreeData) nennt CC BY-NC, [BAMspecies](https://www.dlr.de/en/eoc/about-us/remote-sensing-technology-institute/photogrammetry-and-image-analysis/public-datasets/bamspecies) liefert keine passende Serie von seitlichen Ganzbäumen aller Arten. Keine fremden Fotos oder Messreihen übernommen. Die Fachwerte und Links in [baeume.json](baeume.json) sind Größenordnungen aus botanischen Artbeschreibungen und Gartenbau. Dichte, Licht, Farbwerte, Altersfaktoren, Profil und Jahresverlauf sind Schätzungen. Offene Äste im Winter und sommerliche Kronenhüllen bilden einzelne Blätter und Lichtlücken nur näherungsweise ab.

**Wechsel** – Symmetrischer maximaler euklidischer Abstand der binären Ränder einschließlich Lücken bei gleicher Projektionshöhe. Von je 720 Paaren liegen 0, 96 und 302 innerhalb eines Pixels. Einzelne Äste fallen weg, die Fernkrone hat nur fünf Seiten, die letzte Maske kennt nur die Vorderansicht. Die Überblendung mischt die Deckung stetig, sie behebt die Abstände nicht. Ein unsichtbarer Wechsel im Film ist nicht belegt. Für die nächste Fassung wären identische Außenäste in benachbarten Stufen und mehrere Maskenrichtungen besonders wichtig.

**Budget** – Eine Jahreszeit, sämtliche 360 Modellvarianten in vier Stufen mit 28.150.344 Byte plus 50.000 × 32 Byte. Tatsächlich erzeugte NumPy-Felder, keine Schätzung des Prozessspeichers. 100 nah, 1.000 mittel, 20.000 fern, 28.900 Masken. Beschränkt auf diese Verteilung ohne gleichzeitig gezeichnete Übergänge. Keine Zusage für zusätzliche Puffer, andere Verteilungen oder Bildrate auf dem iPhone. Die [Bedienung](ANLEITUNG.md) erklärt Export, Anschluss und Nachprüfung.
