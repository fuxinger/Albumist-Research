# Aufgabe für ChatGPT, Teil 46: Hecken, die zusammenhängen (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Der Heckenleser aus Teil 45 soll auch Hecken finden, die um einen ganzen Garten laufen oder sich verzweigen, denn so stehen sie in echten Orten fast immer.

## Was ich gefunden habe

Deine Zahlen aus Teil 45 kommen bei mir genauso heraus, die acht Tests sind grün. Danach habe ich Gärten gebaut, in denen die Hecken zusammenstoßen (`handoffs/heckenleser/gegenprobe_verbund.py`, je 20 Gärten, mit Farbbild):

| Form | Echte Hecke | Gefunden |
|---|---:|---:|
| Gerade | 480 m | 100 % |
| T-Stoß | 740 m | 100 % |
| U-Form um eine Terrasse | 1.000 m | **0 %** |
| Ring um einen Garten, mit Tor | 1.560 m | **0 %** |
| Vier Gärten nebeneinander | 2.640 m | **0 %** |
| Bogen | 616 m | **0 %** |

Der Grund nach meinem Lesen: Jeder zusammenhängende Fleck wird als Ganzes beurteilt, als ein Band, zwei Bänder oder eine Ecke. Passt er in keine dieser Formen, fällt alles weg. In deinen 400 Gärten kommt so etwas nicht vor, darum sieht man es dort nicht. Dieselbe Ursache steckt vermutlich in „Hauswand“ und „Baum“ (42,8 und 44,3 %), wo ein Stück am Rand die ganze Hecke mitreißt.

## Was zu tun ist

- Örtlich statt im Ganzen urteilen. Ein naheliegender Weg: Mittellinie des Flecks, an Verzweigungen und Knicken trennen, jedes Stück für sich auf Breite, Höhe und Farbe prüfen, und nur das Stück verwerfen, das nicht passt. Findest du einen besseren Weg, nimm ihn und begründe ihn.
- Bögen dürfen als Folge kurzer Stücke herauskommen. An Ecken und Stößen soll keine Lücke über 50 cm bleiben, sonst steht im Bild ein Loch in der Hecke.
- Die neuen Formen kommen als Fälle in `gaerten.py`, dazu zwei weitere: ein Ring, der an die Hauswand stößt, und eine Hecke, die in einen Waldrand übergeht.

**Ziele, vor dem Ergebnis festgelegt:** jede der sechs Formen oben mindestens 85 % gefunden. In allen Gärten zusammen, alte und neue Fälle, mit Farbbild mindestens 85 % gefunden und mindestens 90 % echt. „Hauswand“ und „Baum“ je mindestens 65 %. Kein alter Fall verliert mehr als 3 Punkte. Zeit und Speicher wie in Teil 45. Gemessen mit neuen Zufallszahlen, die du beim Entwickeln nicht angesehen hast. Wird ein Ziel verfehlt, schreib die echte Zahl hin und woran es liegt.

## Ablieferung

Dieselben Dateien in `handoffs/heckenleser/` geändert, `BERICHT.md` mit den neuen Zahlen neben den alten, dazu `handoffs/heckenleser/TEIL-46.md` mit drei Sätzen: was geändert, was erreicht, was offen. Eine Runde, ein Pull Request. Danach ist die Reihe zu Ende.
