"""ELSTAT. Aufruf mit Tabelle 9 (2021, xlsx) und optional Tabelle 8 (2011, xls)."""
from collections import defaultdict
from pathlib import Path
import sys


def check(path):
    if Path(path).stat().st_size > 20_000_000:
        raise ValueError("Größenlimit")
    if path.endswith(".xlsx"):
        import openpyxl
        sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).active
        rows = list(sheet.values)
    else:
        import xlrd
        sheet = xlrd.open_workbook(path).sheet_by_index(0)
        rows = [sheet.row_values(i) for i in range(sheet.nrows)]
    start = next(i for i, row in enumerate(rows) if row[0] == 0)
    if "Ταράτσα" not in rows[start-3][10] or "Κεραμίδια" not in rows[start-2][11]:
        raise ValueError("Kopf prüfen")
    levels = defaultdict(dict)
    for r in rows[start:]:
        if r[0] == "" and not any(r[2:]):
            continue  # Leere Schlusszeile oder Fußnote in Spalte B (2011)
        lv, code = int(r[0]), str(r[1])
        values = [int(r[i]) for i in (3, 10, 11, 12, 13)]
        if min(values) < 0 or sum(values[1:]) != values[0] or code in levels[lv]:
            raise ValueError((lv,code,values))
        levels[lv][code] = values
        if code in ('3514501','4626001','1120701','4626001020101','2312602010101','2413201010101'):
            print(code,r[2],values,round(100*values[1]/values[0],2))
    national = next(iter(levels[0].values()))
    for lv, area in sorted(levels.items()):
        totals = list(map(sum, zip(*area.values())))
        print(lv,len(area),totals)
        if totals != national and (path.endswith(".xlsx") or lv <= 5):
            raise ValueError("Ebenensumme prüfen")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        check(name)
