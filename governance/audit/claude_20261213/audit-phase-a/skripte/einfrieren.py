# Vor dem Einfrieren: B.4 aus dem Register erzeugen, Kopf und F.7 nachziehen, 08, 10 und 11 schreiben.
import json, re, collections
D = '/mnt/project-files/audit-phase-a'
REG = json.load(open(f'{D}/06_befundregister.json', encoding='utf-8'))
B = {b['befund_id']: b for b in REG['befunde']}
rep_path = f'{D}/07_masterbericht.md'
rep = open(rep_path, encoding='utf-8').read()

def once(s, old, new):
    # wiederholbar: ist die neue Fassung schon da und die alte nicht mehr, bleibt der Text gleich
    if old != new and old not in s and s.count(new) == 1:
        return s
    assert s.count(old) == 1, (s.count(old), old[:80])
    return s.replace(old, new)

STRANG = collections.OrderedDict([
 ('A', 'Produktstrategie, Innovation'), ('B', 'iOS, Swift, Architektur'),
 ('C', 'Wissenschaft, Algorithmen, KI, Hybride'), ('D', 'Daten, Rechte, Referenzen, Statistik'),
 ('E', 'Testarchitektur, Evidenz'), ('F', 'Infrastruktur, Leistung, Automatisierung, Kosten, Recovery'),
 ('G', 'Sicherheit, Datenschutz, Fotoschutz'), ('H', 'UX, Design, Barrierefreiheit, Wettbewerb'),
 ('I', 'Integration, alternative Gesamtarchitekturen'), ('J', 'Gegenprüfung, Synthese')])
S_MAP = {'S-01': ['G', 'B'], 'S-02': ['G'], 'S-03': ['G'], 'S-04': ['G'], 'S-05': ['H'],
         'S-06': ['E'], 'S-07': ['E'], 'S-08': ['B']}
NOTE = {'H': 'Design und Bedienung ungeprüft (F.2)'}
per = collections.defaultdict(list)
for bid, b in B.items():
    for i, s in enumerate(x.strip() for x in b['bereich'].split('/')):
        per[s].append((bid, i == 0))
s_per = collections.defaultdict(list)
for sid, ss in S_MAP.items():
    for i, s in enumerate(ss):
        s_per[s].append((sid, i == 0))

# 1. B.4 neu: Spalte "Befunde" aus dem Register
sec = rep.split('### B.4 Fachstränge A bis J')[1].split('### B.5')[0]
new_sec = sec
for line in sec.splitlines():
    m = re.match(r'\| ([A-J]) ([^|]+)\| ([^|]+)\| ([^|]+)\|$', line)
    if not m:
        continue
    s = m.group(1)
    cell = ', '.join(sorted(x for x, _ in per[s]))
    if s_per[s]:
        cell += '; ' + ', '.join(sorted(x for x, _ in s_per[s]))
    if s in NOTE:
        cell += '; ' + NOTE[s]
    new_line = f'| {s} {m.group(2)}| {m.group(3)}| {cell} |'
    new_sec = once(new_sec, line, new_line)
rep = once(rep, sec, new_sec)

# 2. Kopfzeile "Dateien"
rep = once(rep,
 "| Dateien | `01` Quellen- und Abdeckungsmatrix (3.788 Zeilen) · `02` Inventar (477) · `03` Verpflichtungen (1.876) · `04` Suites T01–T14 · `05` Produktanforderungen (25) · `06` Befundregister (30 Befunde, CSV und JSON) · `09` Fortsetzungspunkt · `98_*` Stände vor Gegenprüfung 2 · `99_*` Vorentwurf vor Gegenprüfung 1 · `skripte/` |",
 "| Dateien | `00_INDEX.md` Übersicht und Prüfanleitung (`SHA256SUMS`) · `01` Quellen- und Abdeckungsmatrix (3.788 Zeilen) · `02` Inventar (477) · `03` Verpflichtungen (1.876) · `04` Suites T01–T14 · `05` Produktanforderungen (25) · `06` Befundregister (30 Befunde, CSV und JSON) · `08` Gegenprüfungen, `08b` Wortlaut der Gegenprüfung 2 · `09` Fortsetzungspunkt · `10` Executive Summary (Auszug aus A) · `11` eigenständige Fachbefunde je Strang · `98_*` Stände vor Gegenprüfung 2 · `99_*` Vorentwurf vor Gegenprüfung 1 · `skripte/` |")

# 3. F.7: Abgabeform und eigene Vereinheitlichung
rep = once(rep, 'Modelltabelle D.1 Nr. 9; Abgabeform im Index |',
 'Modelltabelle D.1 Nr. 9; Abgabeform: eigene Dateien `10` und `11`, Übersicht in `00_INDEX.md` |')
lines = rep.split('\n')
idx = max(i for i, l in enumerate(lines) if l.startswith('| 4 Beobachtungen |'))
if not lines[idx + 1].startswith('| Eigene Durchsicht vor dem Einfrieren |'):
  lines.insert(idx + 1, '| Eigene Durchsicht vor dem Einfrieren | – | B.4 aus dem Feld `bereich` des Registers erzeugt; '
 'dabei B-11 um C, B-12 um D und B-30 um I ergänzt (`skripte/korrekturen_einfrieren.py`); '
 '`10` und `11` von `skripte/einfrieren.py`, die Tabelle je Befund in `08` von `skripte/gegenpruefung_08.py` aus Register und Bericht erzeugt |')
rep = '\n'.join(lines)
open(rep_path, 'w', encoding='utf-8').write(rep)

# 4. 10_executive_summary.md: Abschnitt A wortgleich
head = rep.split('## A. Kurzfazit (Executive Summary)')[1].split('\n## B.')[0].rstrip().rstrip('-').rstrip()
ex = ['# Albumist Master-Audit Phase A: Executive Summary', '',
 'Stand 13.12.2026. Wortgleicher Auszug aus `07_masterbericht.md`, Abschnitt A; Verweise auf Abschnitte und IDs '
 'beziehen sich auf den Masterbericht und `06_befundregister.csv`. Gepinnte Stände: iOS `cca53fa7dd99`, Research '
 '`0ad28eab2f57`, Medienzweig `434072b67a1e` (PR #4). Nur lesend erstellt. Keine Aussage erreicht K4 oder höher; '
 'daraus folgt keine Release- und keine wissenschaftliche Freigabe.', '', head.strip(), '']
open(f'{D}/10_executive_summary.md', 'w', encoding='utf-8').write('\n'.join(ex))

# 5. 11_eigenstaendige_fachbefunde.md
wo = {}
for line in rep.split('### B.4 Fachstränge A bis J')[1].split('### B.5')[0].splitlines():
    m = re.match(r'\| ([A-J]) [^|]+\| ([^|]+)\|', line)
    if m:
        wo[m.group(1)] = m.group(2).strip()
cpart = rep.split('### Eigenständige positive Befunde')[1].split('\n---')[0]
S_TXT = {}
for blk in re.split(r'\n- (?=\*\*S-\d\d)', '\n' + cpart.strip()):
    blk = blk.strip()
    m = re.match(r'(?:- )?\*\*(S-\d\d) ([^*]+)\*\*(.*)', blk, re.S)
    if m:
        S_TXT[m.group(1)] = (m.group(2).strip().rstrip('.'), ' '.join(m.group(3).split()))
assert sorted(S_TXT) == sorted(S_MAP), sorted(S_TXT)
def kopf(b):
    return f"{b['risikostufe']}, {b['prioritaet']}, {b['klasse']}"
out = ['# Albumist Master-Audit Phase A: Eigenständige fachliche Befunde je Strang', '',
 'Stand 13.12.2026. Erzeugt von `skripte/einfrieren.py` aus `06_befundregister.json` und `07_masterbericht.md` '
 '(B.4, C). Jeder Befund steht mit seiner beobachteten Tatsache einmal unter seinem Hauptstrang (erster Buchstabe im '
 'Feld `bereich`) und unter weiteren Strängen als Verweis. Quelle, Unsicherheit, Auswirkungen, Alternativen, Abhilfe, '
 'Akzeptanzkriterium, Abhängigkeit und Aufwand stehen im Register. Keine Aussage erreicht K4 oder höher; daraus folgt '
 'keine Freigabe.', '']
for s, name in STRANG.items():
    out += [f'## {s} {name}', '', f'Bewertungen im Masterbericht: {wo[s]}.', '']
    haupt = sorted(x for x, h in per[s] if h)
    neben = sorted(x for x, h in per[s] if not h)
    if haupt:
        out += ['**Befunde (Hauptstrang)**', '']
        for bid in haupt:
            b = B[bid]
            out.append(f"- **{bid}** ({kopf(b)}): {b['titel']}. {' '.join(b['beobachtete_tatsache'].split())}")
        out.append('')
    if neben:
        out += ['**Befunde aus anderen Strängen mit Bezug**', '']
        for bid in neben:
            out.append(f"- {bid} ({B[bid]['risikostufe']}, {B[bid]['prioritaet']}): {B[bid]['titel']}")
        out.append('')
    sh = sorted(x for x, h in s_per[s] if h)
    sn = sorted(x for x, h in s_per[s] if not h)
    if sh or sn:
        out += ['**Positive Befunde**', '']
        for sid in sh:
            out.append(f'- **{sid} {S_TXT[sid][0]}.** {S_TXT[sid][1]}')
        for sid in sn:
            out.append(f'- {sid} {S_TXT[sid][0]} (siehe Strang {S_MAP[sid][0]})')
        out.append('')
    if s in NOTE:
        out += [f'Hinweis: {NOTE[s]}.', '']
open(f'{D}/11_eigenstaendige_fachbefunde.md', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', {s: len(per[s]) for s in STRANG}, sorted(S_TXT))
