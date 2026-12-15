
# Numerical projection of six digest-verified ZIPs; no raw logs.
import signal
signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("bounded analysis")))
signal.alarm(120)
app="398df90a321d01e622640f4dcf0b2e09e34871c5";run="49525308357"
generator={"Tests/AlbumistEngineTests/RandomLibraryTests.swift":"7d0a97b61b8c4b35c7fb3d5204f425da44807ca0","Tests/AlbumistEngineTests/LoadTests.swift":"2de6fb2b0e3760a9a0a277739cfb0b0fcd0324af","Sources/AlbumistTestSupport/Fixtures.swift":"920f7ee239e1a90404411409f08f933f2ddf47c4"}
reg=[230,582,967,1667,1830,16314]
groups=[("x64",165001,[(313.5,166),(323.3,174),(321.3,174),(317.5,174),(317.6,174)]),("arm",175001,[(352.7,154),(349.7,154),(350.0,154),(345.1,171),(347.2,171)]),("arm",170001,[(357.5,159),(352.3,166),(351.1,166),(366.9,174),(366.1,174)]),("x64",160001,[(534.6,175),(525.5,175),(523.0,176),(519.4,178),(539.1,179)]),("x64",None,[(4.6,137)])]
docs=[];matrix=[]
for arch,start,rows in groups:
    counter=start is None
    d=dict(schema=SCHEMA,art="gegenprobe" if counter else "bereich",arch=arch,maschine="x86_64" if arch=="x64" else "aarch64",kerne=4,app_commit=app,patch_sha256=PATCH,patch="uebersprungen",regressionen=reg,generator=generator,breite=4,erster=start,anzahl=1 if counter else 5000,liste=[175182] if counter else [],lauf=run,versuch="1",bloecke=[])
    for i,(t,rss) in enumerate(rows):
        first=175182 if counter else start+1000*i
        red=counter or first==175001
        d["bloecke"].append(dict(erster=first,anzahl=1 if counter else 1000,sekunden=t,max_rss_mb_bisher=rss,status="rot" if red else "gruen",exit=1 if red else 0,faelle=7 if counter else 1006,rote_seeds=[175182] if red else [],haenger=[],zeilen=["Expectation failed"] if red else []))
    docs.append(d)
    if not counter:matrix.append(dict(arch=arch,erster=start,anzahl=5000,liste=""))
total=dict(schema=SCHEMA,je_arch={arch:dict(neue_seeds=10000,neue_seeds_gruen_geprueft=green,rot=red,regression_rot=[],haenger=[],absturz=[],rechnerfehler=[],sekunden=t,max_rss_mb=rss,faelle_je_sekunde=rate) for arch,green,red,t,rss,rate in [("arm",9999,[175182],3538.6,174,2.83),("x64",10000,[],4234.8,179,2.36)]},funde=[dict(seed=175182,arch="arm",stufe="bestätigt",regression=False)],app_befund=True,rechnerfehler=False,ergebnisse=4,gegenproben=1,patch=["uebersprungen"])
assert digest(docs)=="35c269a513cf095695fadc226b0e56e9764eeb7a0ae5184859efb4aa988b170e" and digest(total)=="8fb41ac0077da2751c5251b5a8cefab500b23cd35ff6200f743f0c9285751bbc"
out=summarize(docs,matrix=matrix,gesamt=total,synthetic=False,regression_seeds=reg)
assert out["findings"]==total["funde"] and out["missing_primary_jobs"]==0 and all(out["aggregate_check"][k] for k in ("finding_set_matches","primary_count_matches","counter_count_matches","upstream_app_befund")) and not out["aggregate_check"]["upstream_rechnerfehler"]
for arch,z in out["lanes"].items():
    assert z["resolved_new_seeds"]==10000 and z["green_new_seeds"]==total["je_arch"][arch]["neue_seeds_gruen_geprueft"]
    assert z["reported_swift_cases"]==10060 and z["regression_unique_observed"]==6 and z["regression_red"]==0
    assert z["incomplete_blocks"]==0 and z["attempted_unresolved"]==0
    assert z["compute_seconds"]==total["je_arch"][arch]["sekunden"] and z["max_child_rss_mb"]==total["je_arch"][arch]["max_rss_mb"]
assert out["lanes"]["x64"]["counter_jobs"]==1 and out["lanes"]["x64"]["counter_seconds"]==4.6
out["limitations"].append("Numerical projection of six digest-verified public artifacts; fixed failure category only, no raw logs. Six regressions independently pinned in app source. Patch status reported skipped. Counterprobe separate from primary totals.")
signal.alarm(0)
print(json.dumps(dict(status="RUN4_VERIFIED",summary=out,primary_cases=20120,counter_cases=7),ensure_ascii=False,allow_nan=False,sort_keys=True))
