"""Aufruf mit der CSV aus IT-05."""
from csv import DictReader
import sys
with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
    rows = list(DictReader(f, delimiter=';'))
x = [float(r['LONG_X_4326_CENTROID']) for r in rows]
y = [float(r['LAT_Y_4326_CENTROID']) for r in rows]
print(len(rows), len(set(r['ID_EDIF'] for r in rows)), min(x), min(y), max(x), max(y))
print(list(rows[0]))
