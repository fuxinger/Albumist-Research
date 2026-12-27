"""Prüft die Textreferenz A169 offline. Kein OCR- oder App-Test."""
import argparse
from collections import defaultdict
from datetime import date, datetime, time
import json
from pathlib import Path
import re

TODAY = date(2026, 12, 28)
MONTHS = {"JUL": 7, "DEC": 12, "MÄRZ": 3}


def expand(year, profile):
    # Nur die beiden konkret belegten zweistelligen Beispiele dieses Testprofils.
    if len(year) == 4:
        return int(year)
    if profile == "Kamera":
        return {"98": 1998}.get(year)
    if profile == "Labor":
        return {"98": 1998, "59": 1959}.get(year)
    return None


def numeric(year, first=None, second=None, *, profile, fixed=False):
    y = expand(year, profile)
    if not y or y > TODAY.year:
        return None
    if first is None:
        return f"{y:04d}"
    if second is None:
        month = date(y, int(first), 1)
        return month.isoformat()[:7] if month <= TODAY else None
    pairs = [(first, second)]
    if not fixed:
        pairs.append((second, first))
    candidates = set()
    for month, day in pairs:
        try:
            candidates.add(date(y, int(month), int(day)))
        except ValueError:
            pass
    if len(candidates) == 1:
        value = candidates.pop()
        if value <= TODAY:
            return value.isoformat()
    return None


def imprint(text, profile):
    """Kleine Grammatik für diese Beispiele. Keine Ersetzung von Lesefehlern."""
    s = text.replace("’", "'").upper()
    match = re.fullmatch(r"(.+) (\d{2}:\d{2}(?::\d{2})?)", s)
    if match:
        time.fromisoformat(match[2])  # ungültige Uhrzeit verwirft den ganzen Treffer
        s = match[1]
    match = re.fullmatch(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?", s)
    if match:
        return numeric(*match.groups(), profile=profile, fixed=True)
    match = re.fullmatch(r"'(\d{2}) (\d{1,2}) (\d{1,2})", s)
    if match:
        return numeric(*match.groups(), profile=profile, fixed=True)
    match = re.fullmatch(r"(\d{1,2})([ ./])(\d{1,2})\2'?(\d{2}|\d{4})", s)
    if match:
        return numeric(match[4], match[1], match[3], profile=profile)
    match = re.fullmatch(r"(?:(\d{1,2}) )?(JUL|DEC|MÄRZ) (?:\. )?(\d{2}|\d{4})", s)
    if match:
        return numeric(match[3], MONTHS[match[2]], match[1], profile=profile, fixed=True)
    return None


def reference(text, filename, profile=None):
    if filename:
        match = re.fullmatch(r"Aufnahme_(.+)_\d{3}\.tif", text)
        if not match:
            match = re.fullmatch(r"(\d{4}(?:-\d{2}){0,2}) - \d+\.jpeg", text)
        if not match:
            return None
        text = match[1]
    try:
        return imprint(text, profile)
    except ValueError:
        return None


def questions(images):
    days = defaultdict(list)
    for row in images:
        if set(row) != {"zeit", "ort", "aufdruck"} or any(
            type(row[k]) is not bool for k in ("ort", "aufdruck")
        ):
            raise ValueError("Nur lokale Zeit und zwei Wahrheitswerte zulässig")
        stamp = datetime.fromisoformat(row["zeit"])
        if stamp.tzinfo is not None or stamp.isoformat(timespec="minutes") != row["zeit"]:
            raise ValueError("Lokale Minutenangabe erwartet")
        if not row["ort"]:
            days[stamp.date()].append(row["aufdruck"])
    return sum(len(day) >= 10 and sum(day) >= 3 for day in days.values())


def check(data):
    if data["version"] != 1 or data["stichtag"] != TODAY.isoformat():
        raise ValueError("Falsche Version oder falscher Stichtag")
    for group, prefix, count in (("aufdrucke", "A", 40), ("dateinamen", "D", 20),
                                 ("mediatheken", "M", 15)):
        rows = data[group]
        if [r["id"] for r in rows] != [f"{prefix}{i:02}" for i in range(1, count+1)]:
            raise ValueError(f"{group}: IDs fehlen, vertauscht oder doppelt")
        if prefix != "M" and len({r["text"] for r in rows}) != count:
            raise ValueError(f"{group}: doppelter Text")
        for r in rows:
            if prefix == "M":
                actual = r["fragen"]
                if type(actual) is not int or not r["bilder"]:
                    raise ValueError(r["id"])
                expected = questions(r["bilder"])
                basis = "Auftrag" if r["id"] in {"M01", "M02", "M03", "M04"} else "Vorschlag"
                if r["basis"] != basis:
                    raise ValueError(f"{r['id']}: falscher Regelstatus")
            else:
                if r["quelle"] not in (set("CNUWL") if prefix == "A" else set("EFP")):
                    raise ValueError(f"{r['id']}: Quelle fehlt")
                value = reference(r["text"], prefix == "D", r.get("profil"))
                level = {0: "unklar", 4: "jahr", 7: "monat", 10: "tag"}[len(value or "")]
                expected = {"stufe": level, "wert": value}
                actual = r["soll"]
                if r["id"] in {"A01", "A02", "A03", "A04", "A05", "A06", "A09", "A13", "A14"}:
                    profile = "Labor" if r["id"] in {"A13", "A14"} else "Kamera"
                    if (r["profil"] != profile or reference(r["text"], False) is not None
                            or r["ohneProfil"] != {"stufe": "unklar", "wert": None}):
                        raise ValueError(f"{r['id']}: Jahrhundert ohne Beleg")
                elif "profil" in r or "ohneProfil" in r:
                    raise ValueError(f"{r['id']}: unerwartetes Profil")
            if actual != expected:
                raise ValueError(f"{r['id']}: erwartet {expected}, gefunden {actual}")
    if data["mediatheken"][2]["bilder"] != data["mediatheken"][14]["bilder"]:
        raise ValueError("M03 und M15 müssen ununterscheidbar sein")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datei", nargs="?", type=Path,
                        default=Path(__file__).with_name("scans-v1.json"))
    args = parser.parse_args()
    try:
        check(json.loads(args.datei.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"FEHLER: {exc}\n")
    print("A169 OK: 40 Aufdrucke, 20 Dateinamen, 15 Mediatheken")
