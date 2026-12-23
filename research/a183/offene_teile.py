#!/usr/bin/env python3
"""A183: welche Teile des Mac-Auftrags noch zu rechnen sind (für a183-plan.yml).

Ein Teil ist erledigt, wenn sein Artefakt da ist. Er wird nicht wiederholt, wenn sein Mac-Job an einem Schritt gescheitert ist (failure);
„cancelled“ ohne Mac („not acquired by Runner“) und abgelaufenes Warten zählen nicht als Fehler.
Aufruf: python3 offene_teile.py <mac-auftrag.json> <artefakte.json> <jobs.json>   (Antworten der GitHub-API, mehrere Seiten hintereinander)
"""
import json, re, sys


def seiten(pfad):
    text, lesen, k = open(pfad).read(), json.JSONDecoder(), 0
    while (k := k + len(text[k:]) - len(text[k:].lstrip())) < len(text):
        wert, k = lesen.raw_decode(text, k)
        yield wert


def offen(auftrag, artefakte, jobs):
    da = {a["name"] for a in artefakte if not a["expired"]}
    kaputt = {m[1] for j in jobs if j["conclusion"] == "failure" and (m := re.search(r"\((\w+)\) / apple$", j["name"]))}
    alle = [str(t) for t in auftrag.get("nur", [*range(auftrag["teile"]), *auftrag["dazu"]])]
    return [t for t in alle if f"a183-apple-{t}" not in da and t not in kaputt]


if __name__ == "__main__":
    auftrag = json.load(open(sys.argv[1]))
    teile = offen(auftrag, [a for s in seiten(sys.argv[2]) for a in s["artifacts"]], [j for s in seiten(sys.argv[3]) for j in s["jobs"]])
    print("teile=" + json.dumps(teile), f"von={auftrag['teile']}", f"ende={auftrag['ende']}", sep="\n")
