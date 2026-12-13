import csv, json, sys, collections
sys.path.insert(0,'/home/claude/audit_work/scripts'); import findings, korrekturen_gp2, korrekturen_einfrieren
for f in findings.F:
    for mod in (korrekturen_gp2, korrekturen_einfrieren):
        for k,v in mod.U.get(f['id'],{}).items():
            assert k in f, (f['id'],k); f[k]=v
OUT='/mnt/project-files/audit-phase-a'
KL={'Fehler oder Widerspruch (belegt)':['B-03','B-05','B-06','B-07','B-09','B-16','B-17','B-26','B-27','B-29'],
    'Risiko oder Lücke (belegt)':['B-01','B-02','B-04','B-08','B-10','B-12','B-13','B-14','B-18','B-19','B-23','B-24','B-25','B-30','B-21'],
    'Hypothese':['B-11','B-15','B-28'],
    'nicht prüfbar':['B-20','B-22']}
klasse={i:k for k,ids in KL.items() for i in ids}
assert sorted(klasse)==sorted(f['id'] for f in findings.F), set(f['id'] for f in findings.F)^set(klasse)
def stufe(s):
    w=s.split()[0].strip('(,')
    return {'kritisch':'kritisch','hoch':'hoch','mittel':'mittel','niedrig':'niedrig'}[w]
cols=['id','klasse','stufe','prio','strang','titel','typ','schwere','quelle','tatsache','unsicherheit','auswirkung','alternativen','abhilfe','akzeptanz','abh','aufwand','gp']
head={'id':'befund_id','klasse':'klasse','stufe':'risikostufe','prio':'prioritaet','strang':'bereich','titel':'titel','typ':'typ','schwere':'schweregrad_detail',
 'quelle':'quelle_commit_pfad_zeile_oder_evidenz','tatsache':'beobachtete_tatsache','unsicherheit':'unsicherheit_gegenbeleg','auswirkung':'auswirkungen',
 'alternativen':'alternativen','abhilfe':'abhilfe','akzeptanz':'akzeptanzkriterium','abh':'abhaengigkeit','aufwand':'aufwand_kosten','gp':'gegenpruefung'}
rows=[]
for f in findings.F:
    r=dict(f); r['klasse']=klasse[f['id']]; r['stufe']=stufe(f['schwere']); rows.append({head[c]:r[c] for c in cols})
with open(f'{OUT}/06_befundregister.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=[head[c] for c in cols]); w.writeheader(); w.writerows(rows)
meta={'audit':'Albumist Master-Audit Phase A','stand':'2026-12-13','pins':{'albumist-ios':'cca53fa7dd995fa752735da4bbf5031a0b49564a',
 'Albumist-Research':'0ad28eab2f5728355b3b24c53694d53ae30e8021','Albumist-Research automation/media-evidence-v1 (PR #4)':'434072b67a1e898c4a0b7acf899d2624b8ec1fa8'},
 'auftrag':{'handoff':'governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md @ 7d70ddb','mandat':'CLAUDE_INDEPENDENT_AUDIT_20261213.md @ 201f550'},
 'pruefer':{'haupt':'Claude Opus 5.5 (claude-opus-5-5), Denkstufe max laut Sitzungseinstellung, nicht unabhängig verifizierbar',
  'gegenpruefung_1':'Unter-Agent, Modell fable, effort max (Agent-Aufruf)',
  'gegenpruefung_2':'Unter-Agent, Modell Fable 5.2 (claude-fable-5-2), effort max (Agent-Aufruf), Synthese-Prüfung'},
 'zaehlung':{k:sum(1 for r in rows if r['klasse']==k) for k in KL},'risikostufen':dict(collections.Counter(r['risikostufe'] for r in rows))}
json.dump({'meta':meta,'befunde':rows},open(f'{OUT}/06_befundregister.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(meta['zaehlung'], meta['risikostufen'])
print(collections.Counter((r['risikostufe'],r['prioritaet'].split()[0]) for r in rows))
