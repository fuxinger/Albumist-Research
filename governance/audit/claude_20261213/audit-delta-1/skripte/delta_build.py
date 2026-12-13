# Erzeugt die Tabellen der Delta-Prüfung 1 aus delta_daten.py und den Git-Rohdaten.
import csv, json, os, re, subprocess, sys, collections
sys.path.insert(0, '/home/claude/audit_work/delta/scripts')
import delta_daten as d

# Ohne Schalter gelten die an der Quelle nachgeprüften Korrekturen der Gegenprüfung (delta_korrekturen_gp.py);
# mit --vor-gegenpruefung entsteht der Stand der 98_*-Dateien, geschrieben nach /tmp.
VOR = '--vor-gegenpruefung' in sys.argv
if not VOR:
    import delta_korrekturen_gp  # noqa: F401

OUT = '/tmp/delta_vor_gegenpruefung' if VOR else '/mnt/project-files/audit-delta-1'
os.makedirs(OUT, exist_ok=True)
RAW = '/home/claude/audit_work/delta/out'
REPO = '/home/claude/Albumist-Research'
PIN, DELTA = '0ad28eab2f5728355b3b24c53694d53ae30e8021', 'c8d1e702b8e75dfee20ec28fc9563818e448936f'

def kategorie(pfad):
    p = pfad.lower()
    if p.startswith('governance/audit/'): return 'Audit-Übergabe', '-'
    if p.endswith('resume_current.md'): return 'Status (RESUME)', 'alle'
    if 'oracle_research_offensive' in p: return 'Plan Oracle-Offensive', 'Infrastruktur'
    if p.startswith('research/datasets/'): return 'Referenzen und Protokoll', 'T07, T12, T13'
    if p.startswith('research/testsuite/'): return 'Tore (Integration Medienzweig)', 'T01'
    n = p.rsplit('/', 1)[-1]
    if n.startswith('t07_'): return 'Task T07 OCR', 'T07'
    if n.startswith('t12_'): return 'Task T12 generiert', 'T12'
    if n.startswith('t03_t04'): return 'Task T03/T04 generiert', 'T03, T04'
    if n.startswith('t02_'): return 'Task T02 Metadaten', 'T02'
    if n.startswith('automated_gate'): return 'Task Tor-Regression', 'T01'
    return 'Task Infrastruktur', 'Infrastruktur'

GELESEN = {
 'governance/RESUME_CURRENT.md': 'V alle 16 neuen Einträge gelesen (Diff seit Pin)',
 'governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md': 'V vollständig gelesen',
 'research/datasets/INDEPENDENT_REFERENCE_CANDIDATES_20261213.md': 'V vollständig gelesen',
 'research/datasets/T07_INDEPENDENT_OCR_PROTOCOL_20261213.md': 'V vollständig gelesen',
 'governance/audit/CLAUDE_INDEPENDENT_AUDIT_20261213.md': 'V in Phase A gelesen (Mandat)',
 'governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md': 'V in Phase A gelesen (befolgter Auftrag)',
 'governance/audit/CLAUDE_MASTER_HANDOFF.md': 'T Gliederung (Vorfassung des befolgten Auftrags)',
 'research/testsuite/master10k/input_gate.py': 'V Diff gelesen; X lokal getestet',
 'research/testsuite/master10k/frozen_media_reader.py': 'V Diff gelesen; X lokal getestet',
}
TEIL = {
 't07_ocr_adaptive_cached_v1.py': 'T Methode gelesen (:22-49, :88-120)',
 't07_ocr_live_cascade_v1.py': 'T Ablauf gelesen (:59-107, :153)',
 't12_generated_scene_cascade_v2.py': 'T Generator und Detektoren gelesen (:37-124)',
 'oracle_offensive_dispatch_backup_v1.py': 'T Routing und Sicherung gelesen (:32-94)',
 'oracle_offensive_toolchain_v3.py': 'T Lieferkette gelesen (:56-175)',
 't02_candidate_evidence_binding_v1.py': 'T Bindung und Bericht gelesen (:76-126)',
 't07_berlin_reference_structure_v3.py': 'T Netzwerkgrenzen gelesen',
 't07_ocr_adaptive_recover_v2.py': 'T Sperrvertrag geprüft (:194)',
}

def inventar():
    rows = []
    for line in open(f'{RAW}/commits.tsv', encoding='utf-8'):
        h, datum, titel = line.rstrip('\n').split('\t', 2)
        files = subprocess.run(['git', '-C', REPO, 'show', '--name-only', '--format=', h], capture_output=True, text=True).stdout.split()
        kats = sorted({kategorie(f)[0] for f in files})
        rows.append(dict(typ='commit', id=h[:12], datum=datum, pfad_oder_titel=titel, blob='-', zeilen_plus='', zeilen_minus='',
                         kategorie='; '.join(kats), suite='; '.join(sorted({kategorie(f)[1] for f in files})),
                         pruefstatus='M maschinell (Dateiliste)', detail=f'{len(files)} Datei(en): ' + ', '.join(f.rsplit('/', 1)[-1] for f in files)))
    num = {}
    for line in open(f'{RAW}/numstat.tsv', encoding='utf-8'):
        a, b, p = line.rstrip('\n').split('\t'); num[p] = (a, b)
    for line in open(f'{RAW}/files.tsv', encoding='utf-8'):
        p, blob, last = line.rstrip('\n').split('\t')
        kat, suite = kategorie(p)
        n = p.rsplit('/', 1)[-1]
        if p in GELESEN: st = GELESEN[p]
        elif n in TEIL: st = TEIL[n] + '; S Muster-Scan'
        elif p.startswith('research/testsuite/'): st = 'X lokal getestet; Blob gleich Medienzweig 434072b (Phase A)'
        else: st = 'S Muster-Scan (Kopf, Netz, Prozesse, Grenzen, Publikation)'
        rows.append(dict(typ='datei', id=last, datum='', pfad_oder_titel=p, blob=blob, zeilen_plus=num[p][0], zeilen_minus=num[p][1],
                         kategorie=kat, suite=suite, pruefstatus=st, detail=''))
    with open(f'{OUT}/20_delta_inventar.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows

COLS = [('id','befund_id'),('klasse','klasse'),('stufe','risikostufe'),('prio','prioritaet'),('bereich','bereich'),('titel','titel'),
        ('typ','typ'),('schwere','schweregrad_detail'),('quelle','quelle_commit_pfad_zeile_oder_evidenz'),('tatsache','beobachtete_tatsache'),
        ('unsicherheit','unsicherheit_gegenbeleg'),('auswirkung','auswirkungen'),('alternativen','alternativen'),('abhilfe','abhilfe'),
        ('akzeptanz','akzeptanzkriterium'),('abh','abhaengigkeit'),('aufwand','aufwand_kosten')]

def register(gp=None):
    rows = []
    for f in d.N:
        r = {h: f[k] for k, h in COLS}
        r['gegenpruefung'] = (gp or {}).get(f['id'], 'ausstehend')
        r['nachtrag'] = d.NACHTRAG
        rows.append(r)
    with open(f'{OUT}/21_delta_befundregister.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    meta = dict(audit='Albumist Master-Audit, Delta-Prüfung 1', stand='2026-12-13', nachtrag=d.NACHTRAG,
                pins={k: v[0] for k, v in d.PINS.items()}, phase_a='unverändert, /mnt/project-files/audit-phase-a/ (SHA256SUMS)',
                zaehlung=dict(collections.Counter(r['klasse'] for r in rows)), risikostufen=dict(collections.Counter(r['risikostufe'] for r in rows)))
    json.dump(dict(meta=meta, befunde=rows, positiv=[dict(id=a, titel=b, beleg=c) for a, b, c in d.NS],
                   neue_entscheidungen=[dict(id=a, entscheidung=b, befunde=c) for a, b, c in d.E_NEU]),
              open(f'{OUT}/21_delta_befundregister.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return rows, meta

def massnahmen():
    head = ['massnahme_id','massnahme','suite_bereich','quelle','geplant','implementiert','ausgefuehrt','technisch_verifiziert',
            'wissenschaftlich_validiert','evidenz_beansprucht','evidenz_belegt_auditor','produktbezug','pruefung_auditor','bewertung','befunde','hoechste_stufe']
    with open(f'{OUT}/22_massnahmenstatus.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(head); w.writerows([list(m) + [d.HOECHSTE[m[0]]] for m in d.M])
    return dict(collections.Counter(d.HOECHSTE[m[0]] for m in d.M))

def phase_a():
    with open(f'{OUT}/23_phase_a_befundstatus.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['befund_id','status_nach_delta','beleg','bemerkung']); w.writerows(d.B)
    return collections.Counter(re.split(r'[,;(]', s)[0].strip() for _, s, _, _ in d.B)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    gp = json.load(open(args[0], encoding='utf-8')) if args else getattr(d, 'GP_URTEIL', None)
    inv = inventar(); reg, meta = register(gp); m = massnahmen(); pa = phase_a()
    print('inventar', collections.Counter(r['typ'] for r in inv), 'befunde', meta['zaehlung'], meta['risikostufen'], 'massnahmen', m, 'phase_a', dict(pa))
