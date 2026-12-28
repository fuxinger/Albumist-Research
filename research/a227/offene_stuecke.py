#!/usr/bin/env python3
"""A227: welche Stücke von auftrag.json noch zu rechnen sind (für a227-runde.yml, wie A183 `offene_teile.py`).

Ein Stück ist erledigt, wenn sein Artefakt da ist. Es wird nicht wiederholt, wenn sein Mac-Job an einem Schritt gescheitert ist (failure);
„cancelled“ ohne Mac („not acquired by Runner“) und abgelaufenes Warten zählen nicht als Fehler.
Aufruf: python3 offene_stuecke.py <auftrag.json> <artefakte.json> <jobs.json>   (Antworten der GitHub-API, mehrere Seiten hintereinander)
"""
import json, re, sys


def seiten(pfad):
    text, lesen, k = open(pfad).read(), json.JSONDecoder(), 0
    while (k := k + len(text[k:]) - len(text[k:].lstrip())) < len(text):
        wert, k = lesen.raw_decode(text, k)
        yield wert


def offen(auftrag, artefakte, jobs):
    da = {a["name"] for a in artefakte if not a["expired"]}
    kaputt = {m[1] for j in jobs if j["conclusion"] == "failure" and (m := re.search(r"\((\d+)\) / apple$", j["name"]))}
    return [str(s) for s in auftrag["stuecke"] if f"a227-{s}" not in da and str(s) not in kaputt]


if __name__ == "__main__":
    auftrag = json.load(open(sys.argv[1]))
    stuecke = offen(auftrag, [a for s in seiten(sys.argv[2]) for a in s["artifacts"]], [j for s in seiten(sys.argv[3]) for j in s["jobs"]])
    print("stuecke=" + json.dumps(stuecke), f"zugleich={auftrag['zugleich']}", f"schloss={auftrag['schloss']}", f"ende={auftrag['ende']}",
          f"vorrang={auftrag.get('vorrang', 'nein')}", sep="\n")
