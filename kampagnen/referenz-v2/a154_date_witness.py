"""A154: derive observed H5 coverage and date counterexamples (no app classifier)."""
from datetime import date, timedelta
from hashlib import sha1
from pathlib import Path
import h5_z223_z228 as h5
import test_h5_e30_72 as extra
import json

def blob(path):
    raw=Path(path).read_bytes()
    return sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

assert blob("h5_z223_z228.py")=="b4cd0a503d7484ee81685fbedc67af5e41056321"
assert blob("test_h5_e30_72.py")=="fb0f1b3cb5850f6fd7bd74588216e262d627b752"
assert blob("generator_g4_residence.py")=="b5d80296dff4c5cfd421313b53ab625b382ceacd"

rows=[]
for name, f in list(h5.grid())+list(extra.cases()):
    homes=set(f["truth"]["home_assets"])
    dates=sorted(a["captured_at"][:10] for a in f["assets"] if a["id"] in homes)
    assert dates and dates[0]=="2024-01-01"
    assert all(a["location"]["city"]=="s-H" for a in f["assets"] if a["id"] in homes)
    ex=h5.expectation(f)
    rows.append(dict(name=name,first_home=dates[0],last_home=dates[-1],home_days=len(dates),
                     expected_episodes=len(ex["trips"]),separators=ex["separators"]))
assert len(rows)==len({r["name"] for r in rows})==28

# G4 exact declared move and temporary return dates from pinned source.
# The historical residence origin preceding 2022 is unknown.
start=date(2022,1,1); change=date(2022,6,1)
g4=[(d,(change+timedelta(days=d)).isoformat()) for d in (364,366)]

# Controlled month-aligned effective-date counterfactual, supplied closed episode
# boundaries (distinct destination stays, 12 independent GPS photos each).
# For late cases the old-home setting is the deliberately stale fallback.
# Only counted focal stays, not total app output.
def count(stays, cutoff):
    return sum(day<cutoff for day in stays)

counter=[]
for name, right, wrong, stays, correct, erroneous in (
    ("early-1","2024-07-01","2024-01-01",("2024-03-10",),1,0),
    ("early-2","2024-07-01","2024-01-01",("2024-02-10","2024-05-10"),2,0),
    ("late-1","2024-07-01","2024-09-01",("2024-07-10",),0,1),
    ("late-2","2024-07-01","2024-10-01",("2024-07-10","2024-09-10"),0,2),
):
    assert count(stays,right)==correct and count(stays,wrong)==erroneous
    counter.append(dict(name=name,correct=right,wrong=wrong,stays=stays,expected=correct,
                        counterfactual=erroneous))
print(json.dumps(dict(h5=rows,g4=g4,counter=counter),indent=2))
