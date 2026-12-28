# WebGL2 auf dem iPhone nach 20 Sekunden

[Teil 8 Nr. 2, Messangaben vom 28.12.2026](../../handoffs/claude-20261228-AUFGABEN-8-FUER-CHATGPT.md) · Alle Quellen am 28.12.2026 abgerufen. „o. D.“ kennzeichnet undatierte API-Dokumentation.

**Ähnliche Einbrüche gibt es. Die Ursache bei Albumist ist offen.** Am nächsten kommt ein Babylon.js-Vergleich, in dem WebGL nach 15–20 Sekunden einbrach und WebGPU stabil blieb. Ein Bericht, der zusätzlich die Kombination aus WKWebView, iPhone 18 Pro, iOS 27, gleich schneller CPU-Probe und erneuten 20 schnellen Sekunden direkt nach einer schweren Messung zeigt, war nicht zu finden. Keine eigene Messung am Gerät.

## Belege und Gegenproben

| Fund | Was übereinstimmt und was fehlt |
|---|---|
| [Babylon.js, 04.11.2024 bis 16.04.2025](https://forum.babylonjs.com/t/2x-fps-drop-after-spending-20-seconds-ios-18/54541) | iPhone 14 Pro Max mit Brechung und Schatten, nach rund 20 s von 60 auf 30 oder unter 20 Bilder/s. Zweiter Bericht am 13.12.2024 auf dem 16 Pro nach 15 s. Auf SE und 13 stabil. Überhitzung wird vermutet, nicht gemessen. Der Vergleich mit three.js vom April hat keine kontrollierte Last. |
| [Babylon.js, 06.03.2025, besonders Antwort 5](https://forum.babylonjs.com/t/webgpu-ios-framerate-drop/56952/5) | Nach einem Systemupdate lief der vermeintliche WebGPU-Test wieder über WebGL. Nach Korrektur meldet der Autor etwa 30 Minuten stabile 60 Bilder/s mit WebGPU. Ein starker Hinweis für einen Vergleich der Grafikpfade, kein Nachweis eines bestimmten GPU-Takts. |
| [WebKit Bugzilla 255987, 26.04.2023](https://bugs.webkit.org/show_bug.cgi?id=255987) | Vergleicht WebGL über Metal mit einem anderen Pfad unter früheren Systemen. Kein Beleg für einen festen Umschaltzeitpunkt auf iOS 27. |
| [Apple Developer Forums, Januar 2021](https://developer.apple.com/forums/thread/671830) | WKWebView und gedrosseltes JavaScript, aber Hintergrundbetrieb einer Mac-App. Kein passender Vordergrundfall im Forum gefunden. |
| [three.js, 22.09.2026](https://discourse.threejs.org/t/webgl-canvas-memory-leak-and-fps-drop-after-multiple-scene-reloads/94565) | Mehrere Szenenwechsel und Speicherverbrauch. Kein passender Nachweis bei unveränderter Szene. |
| [PlayCanvas, 06.04.2018](https://forum.playcanvas.com/t/fps-periodically-drops-to-20/6499) | Wiederkehrende kurze Pausen etwa alle 15 Sekunden, im Chrome-Profil Speicherbereinigung. Andere Form des Einbruchs. |
| [Unity Web, 11.02.2023](https://discussions.unity.com/t/unity-webgl-poor-rendering-performance-on-ios-16-x-safari/908889) | In Safari unter iOS 16 teils über 100 ms bis zum Aufruf von `requestAnimationFrame`. Das misst die Wartezeit bis zum Callback, nicht die Ausführungszeit der GPU. |

## Was sich aus dem Albumist-Befund ableiten lässt

Bei 60 Bildern/s stehen pro Bild 16,67 ms zur Verfügung. 7–13 ms passen ins Zeitfenster, 30–50 ms überschreiten es deutlich. Wenn das wirklich GPU-Ausführungszeiten sind, reicht selbst ein Ziel von 30 Bildern/s (33,33 ms) am oberen Ende nicht. Sind es dagegen die Abstände der Bilder oder Wartezeiten auf eine fertige Zeichnung, folgt daraus keine Messung der Taktfrequenz.

**Arbeitshypothese.** Der sofortige Neustart des schnellen Abschnitts nach zusätzlicher Last spricht gegen eine allein durch allmähliche Erwärmung erklärte Kurve. Möglich bleiben geänderte Leistungszustände, Wartezeiten zwischen WebKit und GPU oder eine Laständerung durch die Messung. Eine stabile CPU-Probe entkräftet eine allgemeine CPU-Verlangsamung. Sie schließt WebKit-Wartezeiten nicht aus. Berührung hat laut Auftrag keinen Einfluss. Für einen festen 20-Sekunden-Timer fand ich keinen Beleg.

**Entscheidende Gegenprobe für Claude.** Dieselbe feste Kamerafahrt und Pixelzahl mindestens 90 s durchlaufen lassen, einmal ohne schwere Messung, einmal mit genau einer bei Sekunde 40. Vorher und nachher getrennt die Intervalle von `requestAnimationFrame`, tatsächliche GPU-Arbeitszeit soweit messbar, abgegebene Bilder, Auflösung und thermischen Zustand festhalten. Die Messung selbst darf keine regelmäßige Zusatzlast erzeugen. Einen dritten Durchlauf mit halbierter Breite und Höhe vergleichen. Bleibt die GPU-Arbeit kurz, während nur die Bildintervalle springen, zuerst das Timing untersuchen. Steigt die GPU-Arbeit und hilft die kleinere Fläche, zuerst die Pixelkosten senken. Ohne Zeitdaten der GPU den Takt offenlassen. Diagnosehilfen für den nativen Vergleich bei Apple [Metal Performance HUD, o. D.](https://developer.apple.com/documentation/xcode/monitoring-your-metal-apps-graphics-performance) und [WWDC26, 06:38](https://developer.apple.com/videos/play/wwdc2026/388/?time=398).

## Was Metal tatsächlich steuert

- [CAMetalDisplayLink](https://developer.apple.com/documentation/quartzcore/cametaldisplaylink) und [Apples Beispiel](https://developer.apple.com/documentation/metal/achieving-smooth-frame-rates-with-a-metal-display-link) (beide o. D.) koordinieren das Rendern für eine eigene Metal-Ebene mit dem Display. Die App bekommt einen geeigneten Zeitpunkt und ein Zeichenobjekt. Für die interne WebGL-Ebene von WKWebView fand ich keine entsprechende Steuerung aus der umgebenden App.
- [preferredFrameRateRange](https://developer.apple.com/documentation/quartzcore/cametaldisplaylink/preferredframeraterange) (o. D.) gibt einen Bereich und eine bevorzugte Bildrate an. Das System kann davon abweichen, etwa bei Energiesparmodus oder thermischen Grenzen. [WWDC21, 17:06](https://developer.apple.com/videos/play/wwdc2021/10147/?time=1026) behandelt die tatsächliche Frequenz des CADisplayLink. Weder der Wunsch nach 60 Bildern/s noch die Callback-Rate gibt den GPU-Takt in MHz vor.
- [WWDC25, 01:39 „Boost performance“](https://developer.apple.com/videos/play/wwdc2025/209/?time=99) und [LSSupportsGameMode](https://developer.apple.com/documentation/bundleresources/information-property-list/lssupportsgamemode) (o. D.) beschreiben weniger Hintergrundarbeit und geringere Bluetooth-Latenz für Vollbildspiele. Keine belegte Taktgarantie und kein Grund, Albumist als Spiel zu deklarieren.
- [Sustained Execution](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.sustained-execution) (o. D., gleicher WWDC25-Abschnitt) begrenzt auf unterstützten Geräten gerade die anfängliche Leistungsspitze. Ziel ist eine dauerhaft erreichbare Leistung. Daraus folgt keine Freigabe und kein Nachweis eines Effekts in WKWebView.

## Drei Abhilfen in der Reihenfolge für den nächsten Versuch

1. **WebGPU als Vergleich für dieselbe Szene prüfen.** Für diesen Weg gibt es den engsten positiven Erfahrungsbericht. [WebKit unterstützt WebGPU in Safari seit 26.0, 15.09.2025](https://webkit.org/blog/17333/). Im echten Webview prüfen, ob Adapter und Gerät tatsächlich verfügbar sind und der Renderer WebGPU verwendet, weil ein unbemerkter Rückfall den Vergleich bereits einmal verfälscht hat.
2. **Interne Auflösung und teure Durchgänge an die Dauerleistung anpassen.** Wenn die Pixelprobe hilft, zuerst Schatten oder zusätzliche Bilddurchgänge reduzieren, bevor sichtbare Details der ganzen Reise sinken. Das greift unmittelbar bei zu langen GPU-Zeiten und passt zu Apples Hinweisen zu Auflösung und Bildrate unter Sustained Execution.
3. **Einen kleinen nativen Metal-Vergleich mit eigener Taktung vorsehen.** Bleibt derselbe Ausschnitt nur im Webview langsam, kann ein isolierter Test mit CAMetalDisplayLink zeigen, ob ein nativer Weg den Aufwand lohnt. Kein kompletter Umbau allein aufgrund der zeitlichen Ähnlichkeit.
