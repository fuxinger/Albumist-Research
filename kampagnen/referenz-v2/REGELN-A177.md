# A177 — Referenz an die Regeln vom 17. bis 22.12.2026 angepasst

22.12.2026 · Claude, statt ChatGPT (Fuchs 22.12.2026: „Das wichtigste von chatgpt können wir hier oder in einem anderen
Strang übernehmen“). Ausgang: `kampagnen/referenz-v2` @3258ccca, Eintrag für Eintrag gleich übernommen. Quellen sind nur
`docs/DECISIONS.md` und `docs/KNOWN_LIMITATIONS.md` der App @3882334, diese Referenz und die fünf Programme in
`referenz-v2-swift/`. Bis zu dem Commit, der diese Datei anlegt, wurde kein App-Code, kein App-Test, keine Ausgabe der App
und keine Befunde-Liste geöffnet. Grenze der Unabhängigkeit: Das Projektgedächtnis blendet beim Arbeiten Notizen anderer
Stränge ein, einige nennen Einzelheiten der App. Kein Sollwert unten stützt sich darauf; jeder nennt seinen Wortlaut.

Nur ausgedachte Daten. Kein Tor. Flughäfen sind öffentliche Punkte (Keflavík, Kopenhagen), weil die Regeln echte Flughäfen
meinen.

## Was sich ändert

| Regel (Wortlaut) | bisher | jetzt | Ort | richtiger und falscher Fall |
|---|---|---|---|---|
| E30-90 (5) „Ein Foto in seinem Reise-Album gilt als sortiert.“, E30-92 T2-F2 „auch wenn es in ein Themen- oder Monats-Album passt“ | sortiert erst, wenn das Foto in **jedem** verlangten Bereich liegt (12 Fotos: 7 sortiert, 5 nicht, obwohl alle im Reise-Album lagen) | Reise-Album allein genügt (12 von 12); nur Monats- oder Stadt-Album genügt nicht | `properties.rm5`, `rm5_eligibility_witness`, `rm5_repeated_city`; im Lebenszyklus `P5_TRIP_ALBUM_PHOTOS_SORTED` | `test_trip_album_sorts_although_a_month_album_is_missing`, `test_trip_album_photo_is_sorted` |
| E30-90 (16) „nur ergänzt, wenn es schon Fotos dieser Reise enthält; sonst entsteht ein neues Album mit dem Zeitraum im Namen“; T3-F1 ein Foto genügt, ein leeres Album zählt nicht; T3-F4 in jedem Ordner; T3-F5 Album eines anderen Vorschlags; T3-F6 gleich trotz Groß/klein, Akzent, Leerzeichen | Name des neuen Albums genau wie der Vorschlag; Ergänzen ohne Bedingung | neues Album neben einem gleichnamigen trägt Name plus Zeitraum mit Jahr; kein neues Album mit vergebenem Namen; ohne gemeinsames Foto kein Ergänzen, mit einem kein neues Album | `lifecycle_compare`: `P16_…` und `F6_EXACT_NEW_ALBUMS` | `RulesOfDecember` |
| dieselbe Regel für Albumists eigene Empfehlung | gab es nicht; in den Welten „gleicher Name“, „anderer Ordner“, „leer“ gewann bis dahin der Name | neues Album mit Zeitraum; „ganz“ und „teilweise“ weiter ergänzen | `test_generator_g6_user_albums.recommendation` | `test_own_recommendation_per_world` |
| E30-91 F-30 „kein offener Vorschlag, nicht im Startpaket“ (zwei Reisen in dieselbe Stadt) | Stadt-Album durfte offen und in der Auswahl sein | bei genau zwei Reisen ein Fund; ab drei nur gezählt (Stelle 1) | `outcome_compare`, `lifecycle_compare` | `CityOfTrips`, `test_city_of_two_trips_is_not_in_the_selection` |
| E30-91 R3 vier Tage ohne Foto am selben Ort bleiben eine Reise | ab vier Tagen zwei Reisen (R-M7) | vier Tage: eine; fünf bis sieben wie damals eine, länger offen (Stelle 3) | Welt `far-pause`, `properties_r2.boundary` | `test_e30_91_r3_…`, `test_one_trip_worlds_reject_a_split` |
| E30-91 R4 Fotos am Flughafen nahe zu Hause „gehören ins Reise-Album“ | keine Welt | Hin- und Rückweg im Album | Welt `home-airport` | `test_r4_…` |
| E30-91 R5 zugeschickte Fotos von zu Hause „kommen nicht ins Reise-Album“ | ausdrücklich nicht entschieden, herausgerechnet | im Album ein Fund, unabhängig davon, ob die App den Absender kennt | Welt `multi-target`, `SHARED_HOME_PHOTO_IN_TRIP_ALBUM` | `test_r5_…` |
| E30-91 R7 Pendeln „gibt nur das Album des Orts“ | keine Welt | keine Reise, Album des Orts mit allen Fotos | Welt `commute` | `test_r7_…` |
| E30-91 R10 wer zu Hause kaum fotografiert, „bekommt ohne Antwort den Urlaubsort als Zuhause“ | Urlaubsfoto als Zuhause war ein Fund | ohne bestätigtes Zuhause nicht beurteilt (Stelle 2); mit bestätigtem unverändert hart | Welten `sparse-home`, `home-14`, `home-30` | `test_r10_…` |
| E30-91 R11 ein einzelnes Foto zu Hause weniger als 10 Stunden vor der Abreise trennt | nur ein voller Tag zu Hause trennte (sonst „nicht gemessen“) | zwei Reisen | Welt `home-before-departure`, `boundary` | `test_e30_91_r11_…` |
| E30-91 R17 zweimal derselbe ferne Ort: zwei Reisen erst nach einem möglichen ganzen Tag zu Hause | „nicht gemessen“ | unter 24 Stunden eine, sicher mehr als ein Tag zwei, dazwischen offen | Welten `home-evening`, `home-full-day`, `boundary` | `test_e30_91_r17_…` |
| E30-106 (4) Fotos auf See „bleiben im Reisealbum“ | keine Welt | Hafen, See, Hafen: eine Reise mit allen Fotos | Welt `at-sea` | `test_sea_photos_may_not_be_dropped` |
| E30-110 (2) ab fünf Fotos schlägt Albumist den Tag am Flughafen trotzdem vor | keine Welt | eine Reise | Welt `airport-day` | `test_e30_110_airport_day_…` |
| E30-110 (5) näher als 300 km trennen mehr als 72 Stunden ohne Foto | ab vier Tagen zwei, darunter „nicht gemessen“ | über 72 Stunden zwei, sonst eine | Welten `near-pause`, `near-pause-short`, `boundary` | `test_e30_110_5_near_pause` |
| E30-110 (6) weniger als fünf Fotos sind keine Kurzreise | „nicht gemessen“ | zählt nicht für die drei Kurzreisen aus E30-50 und gibt keinen eigenen Vorschlag | Welt `small-visits`, `rm7` | `test_e30_110_6_…` |
| E30-69 (2) zwei ferne Orte „solange höchstens drei Kalendertage ohne Foto dazwischen liegen“ (KNOWN_LIMITATIONS, 22.12.2026) | vier Tage offen | zwei Reisen | Welt `gap-four` | `test_separate_trips_reject_a_merge` |
| E30-91 R1 Ausflug ab 30 km ist eine Reise (bleibt wie heute) | keine Welt | 40 km eine, 20 km keine | Welten `outing-40`, `outing-20` | `test_e30_110_airport_day_and_r1_outings` |

Nachtrag nach dem ersten Blick in die App (22.12.2026): `outcome_compare` sah für F-30 zuerst nur Alben an, die die App selbst
`made_of_trips` nennt, und erkannte die Schreibweise der Album-Arten im Export nicht. Die Prüfung lief also leer. Jetzt
entscheiden die Fotos (jedes Foto des Stadt-Albums gehört zu einer von genau zwei Reisen), wie im Lebenszyklus und wie im Wortlaut
„aus zwei Reisen in dieselbe Stadt“; eine unbekannte Schreibweise ist ungemessen. Es ist die einzige Änderung eines Sollwerts nach
dem ersten Lauf.

Dazu eine Verschärfung ohne neue Regel: Der Export der App nennt erkannte Reisen, aber keine Vorschläge. Bisher hatten nur
die Welten `four` und `five` einen Sollwert dafür, alle anderen blieben „nicht gemessen“. Jetzt hat jede Welt, deren Regel
von „Reise“ spricht, auch einen Sollwert für die erkannten Reisen (`CORE_TRIPS_DIFFER`). Fotos, über die nur das Album
entscheidet (Flughafen, zugeschickt), zählen dort nicht. `four` und `five` haben umgekehrt jetzt auch einen Sollwert für die
Vorschläge (E30-58 R2). Die Eingaben der 18 alten Welten sind unverändert, die neuen stehen dahinter.

## Was gleich bleibt

| Regel | Sollwert |
|---|---|
| E30-90 (11) „Vielleicht passend“ nicht von selbst ins Album | unverändert: ein neues Album enthält genau die sicheren Fotos des Vorschlags (`F6_EXACT_NEW_ALBUMS`) |
| E30-91 R2 Land mit den meisten Fotos, sonst das erste | stand schon in `proposal_facts.py` @3258ccca |
| E30-91 R8 vom Nutzer getippter gleicher Name | unverändert in den Albumwelten; Punkt 16 gilt nur für Namen, die Albumist wählt |
| E30-91 R12 in einem von zwei passenden Alben derselben Art | unverändert, jetzt mit eigenem Test (`test_r12_…`) |
| E30-91 R15 Fotos von zu Hause nicht im Album des Heimatlands | unverändert (`HOME_PHOTO_IN_PLACE_ALBUM`) |
| E30-91 R16 nach „Nicht jetzt“ nicht sortiert | unverändert: ohne Album nicht sortiert |
| E30-98 immer mit Städten | trifft keinen Sollwert: `settings.cities` meint die Stadt-Alben, die Orte liefert der Test-Geocoder |
| Späte Fotos (F11) | unverändert: Das von Albumist angelegte Album enthält Fotos der Reise und wird ergänzt |

## Was die fünf Vergleiche nicht sehen

Die Exporte enthalten dafür kein Feld oder keine Handlung; ein stilles „grün“ gibt es dafür nicht:
E30-91 R6 (Antwort „Warst du dabei?“), R9 („Seit wann“; dafür `a154_home_since_witness.py`), der Frage-Teil von R7;
E30-92 T1 (Zahl der Reisen und Länder), T2-F4 bis F8, T3-F8; E30-106 (1) Wohnmobil (braucht die Antwort „Kein Zuhause“),
(2), (3), (5) bis (9); E30-110 (1) und (3) Länderzählung, (4) Foto in zwei Stadtalben.

## Offene Stellen im Wortlaut (Antworten des Fragen-Strangs, 22.12.2026, vor dem ersten Blick in die App)

1. F-30 sagt „aus zwei Reisen in dieselbe Stadt“. Bei drei und mehr Reisen: nur gezählt, kein Fund; die Frage geht gebündelt an
   Fuchs. Vorschlag: gilt für jedes Stadt-Album, das nur aus Reisen besteht.
2. R10 nennt keine Zahl für „kaum“: Drei Welten bleiben ohne Urteil.
3. Derselbe ferne Ort: Die Vorlage zu R3 nennt „bis 7 Tage“ als damaligen Stand, Fuchs entschied „eine Reise, wie heute“. Fünf
   bis sieben Tage prüfen darum nur, ob es so geblieben ist; darüber kein Urteil.
4. T3-F1 „mindestens ein Foto“ geht KNOWN_LIMITATIONS (Z297) vor, aber nur bei gleichem Namen.
5. Pause zwischen zwei fernen Orten mit 5 bis 150 km Abstand, oder zwischen nah und fern: nur eine Leseart des Bau-Strangs,
   kein Urteil.
6. T3-F2: Für Monate genügt die Form: Name, dann Leerzeichen oder Komma, dann ein Zeitraum mit Jahr.

## Verträge

Unverändert: alle Eingaben für die App, alle Trace-, Kontext- und Plan-Formate. Neu im Lebenszyklus-Bericht: `witnessed`
zählt, wie oft eine Welt die neuen Regeln überhaupt berührt (gleicher Name, Stadt aus Reisen, Fotos in Reise-Alben). Steht
dort 0, hat der Lauf die Regel nicht geprüft. `shared_actor_controlled` bleibt im Kontext, entscheidet aber nichts mehr.
Das Profil `isolated` in `run_witness_bundle.py` ist entfallen: Es band eine ältere `properties.py` ohne Punkt 5, die auf
`main` nie lag. `v1/` enthält die beiden alten Module, die diese Referenz braucht, unverändert (@4ebb3d9b).

## Tests nachrechnen

331 Tests, rund 40 Sekunden. Neun davon brauchen zwei gepinnte Beispiele und den Generator, der noch nur auf dem Zweig
`chatgpt/a141-generator-v2-r3-20261216` liegt; ohne beides brechen sie laut ab, die übrigen laufen.

```sh
git archive origin/chatgpt/a141-generator-v2-r3-20261216 kampagnen/generator-v2 | tar x -C <ordner>
B=$PWD/kampagnen/referenz-v1-swift/beispiele/z207-stratified-2; cd kampagnen/referenz-v2
PYTHONPATH=v1:<ordner>/kampagnen/generator-v2 A148_ORIGINAL_LIBRARY=$B.library.json A148_ORIGINAL_RESULT=$B.result.json \
  python3 -B -m unittest discover
python3 -B run_witness_bundle.py --profile full --v2-dir . --reference-dir v1 --output <neu>   # 209 Prüfungen, 12 s
```
