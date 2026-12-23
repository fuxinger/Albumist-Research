# Teil 12: Eigene Alben und Ordner des Nutzers durch die echte App (A148 G6, Regel F6)

Stand 17.12.2026. ChatGPTs G6-Welten (`test_generator_g6_user_albums.py` @b61339ea) liefen bisher nur gegen Attrappen.
Hier rechnet die echte App sie durch, über `AlbumWorldExportTests` (App-PR #176), und ChatGPTs `compare` urteilt. Nur
ausgedachte Daten.

## Was hier liegt

- `alben.py`: baut die sechs Welten mit ChatGPTs Code (gepinnt), schreibt sie mit den Namen und Ordnern der Alben und der
  Wahl des Nutzers ins Manifest (`a148-album-manifest/1`), lässt die App rechnen und bewertet. Zusätzlich zu ChatGPTs
  PASS/FINDING nennt der Bericht, welcher Teil abweicht (Vorschau, Operation, Anlegen, zweite Analyse, Rückgängig).
- `test_alben.py`: 7 Tests ohne Swift (Spuren wie von der App, dazu gezielt falsche).
- `laeufe/2026-12-17-alben/`: Bericht, Spuren der App, Logs (Eingaben weggelassen, sie entstehen gleich neu).

## Was die App je Welt tut

Die App bekommt die Welt wie in Teil 10 (ohne Wahrheit, Zuhause bestätigt). Dann wie `AppModel`: Analyse, Vorschau mit
der Wahl des Nutzers (zu seinem Album „Travel“ hinzufügen, oder ein neues Album „Travel“ in seinem Ordner „Reisen/Land“
anlegen), Anlegen, zweite Analyse, Rückgängig. Jeder Moment wird als ganzer Bestand von Fotos geschrieben
(`a148-album-trace/1`).

## Lauf (App 1ebe3d51 = main 460187b5 plus Tests, ChatGPT b61339ea)

| Welt | Wahl | Urteil | Was passiert |
|---|---|---|---|
| Reise schon von Hand im Album | hinzufügen | bestanden | nichts zu tun |
| Album teilweise gefüllt (mit fremdem Heimfoto) | hinzufügen | bestanden | nur die 8 fehlenden Fotos dazu, das fremde Foto bleibt |
| gleicher Name im selben Ordner | neu anlegen | Abweichung | zweites Album „Travel“ daneben, nach Hinweis in der Vorschau |
| gleicher Name in anderem Ordner | neu anlegen | bestanden | neues Album im Zielordner |
| leeres Album | hinzufügen | bestanden | alle 12 Fotos dazu |
| Album mit 6.001 Fotos daneben | neu anlegen | bestanden | das große Album bleibt unberührt |

In allen sechs Welten ändert die Vorschau nichts, nach dem Anlegen plant die zweite Analyse nichts mehr
(„alreadyComplete“), und Rückgängig stellt den alten Stand genau her, auch beim Album des Nutzers.

**Entschieden am 17.12. (E30-91 R8: so lassen, wie es ist); seit A177 besteht die Welt, siehe [LAUF-A177.md](LAUF-A177.md).**
Damals galt: **Die Abweichung ist eine Regelfrage, kein Fehler:** Wählt der Nutzer einen Namen, den es im selben Ordner schon gibt,
legt die App das Album daneben an und sagt vorher „Es gibt schon ein anderes Album „Travel“. Danach hast du zwei Alben mit
diesem Namen.“ (Befund P2-02, so gewollt seit PR #12). ChatGPTs Regel (nach Fable G6: „kein zweites Album gleichen Namens
im selben Ordner“) verbietet das. Ob es so bleibt, einen Zusatz bekommt oder ins vorhandene Album führt, entscheidet
Fuchs.

## Nachrechnen

```sh
# ChatGPTs Code wie in WELTEN.md nach /tmp/w auspacken; App-Checkout mit AlbumWorldExportTests (App-PR #176)
python3 -I kampagnen/referenz-v2-swift/alben.py --app <app> --chatgpt /tmp/w/kampagnen/referenz-v2 \
  --referenz /tmp/w/kampagnen/linux/referenz-v1 --out <neu>
python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_alben.py'
```
