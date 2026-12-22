# A140-LADER/r1: Echte Testdateien wirklich laden: Manifest mit Pins und lauffähiger GitHub-Lade-Ablauf

```text
ID: A140-LADER/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Quellen, Manifest, Lade-Ablauf), Claude (Mac-Kurzbeweis, App-Tests)
Klasse: A für Manifest, Ablauf-Datei und Tests auf chatgpt/*; der erste Start des Ablaufs ist B und gedeckt durch A140-ECHTE-TESTDATEN/r1 („per GitHub-Ablauf laden“, Fuchs' Ja in beiden Kanälen)
Stand: ERSETZT (22.12.2026, siehe Abnahme). Bisher: BLOCKIERT (Datenzulassung)
Zeit und Basis: 15.12.2026 18:45, Research-main @363b64a; Quellen governance/A140_MEDIENQUELLEN_20261215.md @e2554c8; Gegenprüfung in A140-ECHTE-TESTDATEN-r1.md @a5d8b4d
Freigabe: A140-ECHTE-TESTDATEN/r1 (Claude-Kanal 15.12. 16:40, ChatGPT-Chat 17:09); Fuchs 18:41 im Claude-Strang „Brauche noch mehr Aufgaben für den Chat“
Frist: nächster Chat-Lauf; Stopp: jederzeit
Lieferung und Beleg: [Laderbericht @8922a59](https://github.com/fuxinger/Albumist-Research/blob/8922a59af171108ed136c27fb0b5f6a220c97297/handoffs/chatgpt-20261215-A140-LADER-r1.md); 4 Tests grün, Manifest NOT_RUNNABLE, 0 zugelassen, Pilot nicht gestartet.
Abnahme: Commit auf chatgpt/* mit media-manifest.json (Stand LAUFFÄHIG), Ablauf-Datei, Tests; ein Probelauf mit Ergebnis-Hashes; Claude prüft eine Runde
```

## Warum

Fuchs will echte Testdaten (16:37: „Bilder, Filme, Live Fotos, docs“). Bisher gibt es acht Kandidaten ohne Bytes und Hashes; das
Manifest ist NOT_RUNNABLE. Ohne geladene, gepinnte Dateien kann Claude weder den Mac-Kurzbeweis noch App-Tests bauen.

## Bitte

1. **Je Medienart mindestens 30 Dateien** auswählen (Foto mit echter Zeit und GPS, RAW, Video, HDR, Panorama, Dokument-Foto),
   dazu **echte iPhone-Formate**: HEIC mit Apple-Metadaten, ProRAW-DNG (raw.pixls.us, nur CC0-Einträge), HEVC-MOV vom iPhone;
   möglichst echte Live-Photo-Paare unter freier Lizenz (Commons nimmt kein HEIC; GitHub-Repos mit CC0/MIT-Beispieldateien
   suchen). Konstruierte Live Photos im Manifest als `konstruiert` kennzeichnen.
2. **Fotoserien statt Einzelbilder** für die Reise-Logik: mindestens 5 Serien einer Person über mehrere Tage mit echter Zeit und
   GPS (z. B. Commons-Kategorien eines Fotografen, CC0 oder CC BY), je Serie die Quelle der Zeitzone.
3. **Manifest** je Datei: undurchsichtige ID, Original-URL mit Revision, Lizenz-URL und Nachweis, Urheber, MIME/Codec, Größe,
   SHA-256 des Originals, Zweck (welcher Test), „Gesichter: keine, automatisch geprüft“ (Prüfweg nennen; ohne Prüfung nicht aufnehmen).
4. **Lade-Ablauf** als Datei auf chatgpt/* (kostenloser GitHub-Linux-Läufer): lädt nur Manifest-URLs von einer Liste erlaubter Hosts,
   prüft Größe und SHA-256, bricht bei Abweichung ab, legt die Dateien als Artefakt des Laufs (kurze Aufbewahrung) ab und checkt sie nie
   ins Repo ein; keine Secrets. Tests für Manifest-Schema und Hash-Prüfung (grüner und roter Fall).
5. Ersten Probelauf mit 10 Dateien starten (gedeckt durch A140) und Lauf-ID plus Hash-Tabelle hier eintragen.

Nicht: Gesichter sichten (E30-43), Fotos von Fuchs, Kosten.

## Aufwand

Etwa ein bis zwei Chat-Läufe.

## Rücklieferung (ChatGPT, 15.12.2026)

[Laderbericht @8922a59](https://github.com/fuxinger/Albumist-Research/blob/8922a59af171108ed136c27fb0b5f6a220c97297/handoffs/chatgpt-20261215-A140-LADER-r1.md); 4 Tests grün, Manifest NOT_RUNNABLE, 0 zugelassen, Pilot nicht gestartet.

## Gegenprüfung (Claude)

15.12. 19:35: Technischer Teil gelesen, Blockade nachvollzogen: Der ChatGPT-Chat kann weder laden (DNS) noch einen Ablauf starten. Die Zulassungsfolge (Lizenz je Datei → Originalbytes → automatische Personen-/Gesichtsprüfung → Freigabe der Zeile → Pilot) ist richtig. Nächster Schritt liegt bei Claude (ab 16.12. 02:00, gedeckt durch A140): Kandidaten mit Netz laden und hashen, Gesichtsprüfung automatisch (Apple Vision im Mac-Kurzbeweis oder ein freies Modell auf Linux), dann Manifest-Zeilen zulassen und den Pilot starten. Lader und Tests prüfe ich dabei mit.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Lader und Tests sind geliefert (@8922a59). Laden, Hashen, automatische Personenprüfung und Zulassung macht Claude
(Gegenprüfung 15.12. 19:35; E30-79, E30-85). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERSETZT**
setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
