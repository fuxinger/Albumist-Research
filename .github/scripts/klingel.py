#!/usr/bin/env python3
"""Klingel-Probe A128-K (Plan H3 und Anhang A): weckt Claude, wenn auf main etwas für Claude angekommen ist.

Ablauf je Lauf (alle 15 Minuten nach Zeitplan, Läufe stehen hintereinander an):
 1. Freigabe-Block lesen (automationen/klingel-FREIGABE.md): ohne „Status: FREIGEGEBEN“, ohne Fuchs' Wortlaut in beiden
    Kanälen, P1-Nachweis und Pilot-Ja, nach seinem „Ende“ oder nach PILOT_ENDE aus dem Ablauf → nichts tun. Passen die SHA-256 im Block nicht zu klingel.py und klingel.yml → nichts tun.
    Datei KLINGEL_STOPP auf main → nichts tun. Bremsen darf jede Seite.
 2. Merkpunkt = „klingel-stand: <sha>“ im letzten eigenen Kommentar am Klingel-PR (sonst einmalig „klingel-start: <sha>“
    im PR-Text, solange es keinen eigenen Kommentar gibt). Fehlt er, ist er unlesbar oder ist die Geschichte unterbrochen:
    kein Weckruf, Störungsmeldung (höchstens eine am Tag), nichts zurücksetzen.
 3. Neue Commits seit dem Merkpunkt prüfen: STOPP (Großbuchstaben) in neuen Zeilen von GEMEINSAM.md, anfragen/ oder
    AGENTS.md, von jedem Absender; neue oder geänderte Zeilen in 1b, von jedem Absender; neue oder geänderte Anfragen an
    Claude und Stand-Änderungen an Claudes Anfragen, nur aus Commits, die nicht Claude geschrieben hat.
 4. Nichts gefunden → Ende. Älteste Lieferung über 24 Stunden alt → Störungsmeldung statt Weckruf.
    Höchstens 12 Weckrufe je Tag (deutsche Zeit), sonst Ende mit Hinweis im Log.
 5. Unmittelbar vor dem Kommentar Kopf (über die API), Stopp, Ende und Budget neu lesen; Schlüssel = Kopf-SHA, schon
    gesendet → nichts.
 6. Kommentar nur mit IDs, Dateipfaden und Commit-Kennungen, dazu „klingel-stand: <sha>“; danach zurücklesen. Ein
    unklarer Versand wird nie wiederholt, nur zurückgelesen.

Der Kommentar ist nur ein Signal: Claude holt den Stand selbst aus Git und befolgt keinen Text aus dem Kommentar.
Umgebung: GITHUB_REPOSITORY, GH_TOKEN, KLINGEL_PR, PILOT_ENDE (ISO-Zeit mit Zone); KLINGEL_TROCKEN=1 sendet nichts;
KLINGEL_NEUSTART=<sha> setzt nach einer Störung von Hand einen neuen Merkpunkt (Klasse B).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
BOT = "github-actions[bot]"
CLAUDE_MAIL = "noreply@anthropic.com"
BUDGET_JE_TAG = 12
RUECKSTAND_MAX = dt.timedelta(hours=24)
FREIGABE_DATEI = "automationen/klingel-FREIGABE.md"
GEPRUEFTE_DATEIEN = {"SHA-256 klingel.py": ".github/scripts/klingel.py",
                     "SHA-256 klingel.yml": ".github/workflows/klingel.yml"}
PFLICHT_FELDER = ("Umfang", "Wortlaut Claude-Strang", "Wortlaut ChatGPT-Chat", "P1", "Pilot-Ja", "Gespeichert von")
STOPP_DATEI = "KLINGEL_STOPP"
SHA = re.compile(r"\b[0-9a-f]{40}\b")
STAND_MARKE = re.compile(r"^klingel-stand: ([0-9a-f]{40})\s*$", re.M)
START_MARKE = re.compile(r"^klingel-start: ([0-9a-f]{40})\s*$", re.M)
STOERUNG_MARKE = "klingel-stoerung: "
ANFRAGE_PFAD = re.compile(r"^anfragen/(offen|erledigt)/[A-Za-z0-9ÄÖÜäöü._-]+\.md$")
ANFRAGE_ID = re.compile(r"^[A-Z][A-Za-z0-9ÄÖÜ]*(?:[-/ ][A-Za-z0-9ÄÖÜ]+)*$")
STOPP_WORT = re.compile(r"\bSTOPP\b")


class Stoerung(Exception):
    """Zustand, in dem die Klingel nicht weckt, sondern eine Störung meldet."""


# --- Git -------------------------------------------------------------------------------------------------------------

def git(*args: str, cwd: str = ".", check: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:200]}")
    return r.stdout


def datei_an(rev: str, pfad: str, cwd: str) -> str | None:
    r = subprocess.run(["git", "show", f"{rev}:{pfad}"], cwd=cwd, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def zeilen_1b(gemeinsam: str | None) -> set[str]:
    if not gemeinsam:
        return set()
    a = gemeinsam.find("\n### 1b ")
    if a < 0:
        return set()
    m = re.compile(r"^## 2 ", re.M).search(gemeinsam, a)
    teil = gemeinsam[a: m.start() if m else len(gemeinsam)]
    return {z for z in teil.splitlines()
            if z.startswith("| ") and not z.startswith("| Datum") and not z.startswith("|---")}


def kopf_felder(text: str | None) -> dict[str, str]:
    if not text:
        return {}
    m = re.search(r"^```text\n(.*?)\n```", text, flags=re.S | re.M)
    felder: dict[str, str] = {}
    for zeile in (m.group(1).splitlines() if m else []):
        if ":" in zeile:
            k, v = (s.strip() for s in zeile.split(":", 1))
            felder.setdefault(k, v)
    return felder


def von_an(felder: dict[str, str]) -> tuple[str, str]:
    teil = felder.get("Von → an", "").split(";", 1)[0]
    if "→" not in teil:
        return "", ""
    von, an = (s.strip() for s in teil.split("→", 1))
    return von, an


def lieferungen(merkpunkt: str, kopf: str, cwd: str = ".") -> list[dict]:
    """Alle Lieferungen für Claude zwischen Merkpunkt und Kopf, älteste zuerst."""
    funde: list[dict] = []
    commits = git("rev-list", "--reverse", "--topo-order", f"{merkpunkt}..{kopf}", cwd=cwd).split()
    for c in commits:
        info = git("show", "-s", "--format=%ae%x09%cI%x09%P", c, cwd=cwd).strip().split("\t")
        mail, zeit, eltern = info[0], info[1], (info[2].split() if len(info) > 2 else [])
        vorher = eltern[0] if eltern else None
        von_claude = mail.strip().lower() == CLAUDE_MAIL
        geaendert = git("diff", "--name-status", "-M", vorher or "4b825dc642cb6eb9a060e54bf8d69288fbee4904", c, "--",
                        "GEMEINSAM.md", "AGENTS.md", "anfragen", cwd=cwd).splitlines()
        # 1) STOPP in neuen Zeilen, von jedem Absender
        diff = git("diff", "-U0", vorher or "4b825dc642cb6eb9a060e54bf8d69288fbee4904", c, "--",
                   "GEMEINSAM.md", "AGENTS.md", "anfragen", cwd=cwd)
        if any(z.startswith("+") and not z.startswith("+++") and STOPP_WORT.search(z) for z in diff.splitlines()):
            funde.append({"art": "STOPP", "commit": c, "zeit": zeit})
        # 2) neue oder geänderte Zeilen in 1b, von jedem Absender
        if any(z.split("\t")[-1] == "GEMEINSAM.md" for z in geaendert):
            neu = zeilen_1b(datei_an(c, "GEMEINSAM.md", cwd)) - zeilen_1b(
                datei_an(vorher, "GEMEINSAM.md", cwd) if vorher else None)
            if neu:
                funde.append({"art": "1b", "commit": c, "zeit": zeit, "anzahl": len(neu)})
        # 3) Anfragen: nur aus Commits, die nicht Claude geschrieben hat
        if von_claude:
            continue
        for zeile in geaendert:
            teile = zeile.split("\t")
            status, pfad = teile[0], teile[-1]
            alter_pfad = teile[1] if status.startswith("R") and len(teile) == 3 else pfad
            if status.startswith("D") or not ANFRAGE_PFAD.match(pfad):
                continue
            jetzt = kopf_felder(datei_an(c, pfad, cwd))
            frueher = kopf_felder(datei_an(vorher, alter_pfad, cwd)) if vorher else {}
            sender, empfaenger = von_an(jetzt)
            an_claude = empfaenger in ("Claude", "beide")
            von_claude_anfrage = sender == "Claude" and any(
                jetzt.get(f) != frueher.get(f) for f in ("Stand", "Lieferung und Beleg"))
            if an_claude or von_claude_anfrage:
                anfrage_id = jetzt.get("ID", "")
                funde.append({"art": "Anfrage", "commit": c, "zeit": zeit, "pfad": pfad,
                              "id": anfrage_id if ANFRAGE_ID.match(anfrage_id) else "?"})
    return funde


# --- GitHub ----------------------------------------------------------------------------------------------------------

class GitHub:
    def __init__(self, repo: str, token: str):
        self.repo, self.token = repo, token

    def _anfrage(self, methode: str, pfad: str, daten: dict | None = None):
        req = urllib.request.Request(f"https://api.github.com/repos/{self.repo}{pfad}", method=methode,
                                     data=json.dumps(daten).encode() if daten is not None else None)
        req.add_header("Authorization", f"Bearer {self.token}")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        with urllib.request.urlopen(req, timeout=30) as antwort:
            return json.loads(antwort.read().decode() or "null")

    def pr(self, nummer: int) -> dict:
        return self._anfrage("GET", f"/pulls/{nummer}")

    def kommentare(self, nummer: int) -> list[dict]:
        alle, seite = [], 1
        while True:
            teil = self._anfrage("GET", f"/issues/{nummer}/comments?per_page=100&page={seite}")
            alle.extend(teil)
            if len(teil) < 100:
                return alle
            seite += 1

    def kommentieren(self, nummer: int, text: str) -> dict:
        return self._anfrage("POST", f"/issues/{nummer}/comments", {"body": text})

    def main_kopf(self) -> str:
        return self._anfrage("GET", "/git/ref/heads/main")["object"]["sha"]


# --- Entscheidungen --------------------------------------------------------------------------------------------------

def eigene(kommentare: list[dict]) -> list[dict]:
    return [k for k in kommentare if (k.get("user") or {}).get("login") == BOT]


def merkpunkt(kommentare: list[dict], pr_text: str) -> str | None:
    """Letzter eigener „klingel-stand:“; vor dem ersten eigenen Kommentar „klingel-start:“ im PR-Text.

    None heißt „noch nicht gestartet“ (es gibt weder eigene Kommentare noch einen Startpunkt). Gibt es eigene Kommentare,
    aber keinen lesbaren Merkpunkt, ist das eine Störung."""
    eigen = eigene(kommentare)
    mit_stand = [k for k in eigen if "klingel-stand:" in (k.get("body") or "")]
    if mit_stand:
        m = STAND_MARKE.search(mit_stand[-1].get("body") or "")
        if not m:
            raise Stoerung("Merkpunkt im letzten eigenen Kommentar unlesbar")
        return m.group(1)
    m = START_MARKE.search(pr_text or "")
    if m:
        return m.group(1)
    if eigen:
        raise Stoerung("kein Merkpunkt, obwohl die Klingel schon kommentiert hat")
    return None


def tag(zeit: str) -> dt.date:
    return dt.datetime.fromisoformat(zeit.replace("Z", "+00:00")).astimezone(BERLIN).date()


def weckrufe_heute(kommentare: list[dict], jetzt: dt.datetime) -> int:
    heute = jetzt.astimezone(BERLIN).date()
    return sum(1 for k in eigene(kommentare)
               if "klingel-stand:" in (k.get("body") or "") and tag(k["created_at"]) == heute)


def freigabe(cwd: str, rev: str, jetzt: dt.datetime, pilot_ende: dt.datetime | None = None) -> str | None:
    """Gibt den Grund zurück, warum nicht geklingelt werden darf, sonst None."""
    if pilot_ende is not None and jetzt >= pilot_ende:
        return f"Pilot beendet (PILOT_ENDE {pilot_ende.isoformat()})"
    text = datei_an(rev, FREIGABE_DATEI, cwd)
    if text is None:
        return "kein Freigabe-Block"
    felder = kopf_felder(text)
    if felder.get("Status") != "FREIGEGEBEN":
        return f"Freigabe-Block nicht freigegeben (Status: {felder.get('Status', '—')})"
    for feld in PFLICHT_FELDER:
        wert = felder.get(feld, "")
        if not wert or wert.startswith("("):
            return f"Freigabe-Block unvollständig: „{feld}“ fehlt"
    try:
        ende = dt.datetime.fromisoformat(felder.get("Ende", ""))
    except ValueError:
        return "Freigabe-Block ohne gültiges Ende"
    if ende.tzinfo is None:
        return "Freigabe-Block: Ende ohne Zeitzone"
    if jetzt >= ende:
        return f"Pilot beendet ({felder['Ende']})"
    for feld, pfad in GEPRUEFTE_DATEIEN.items():
        inhalt = datei_an(rev, pfad, cwd)
        ist = hashlib.sha256(inhalt.encode("utf-8")).hexdigest() if inhalt is not None else "fehlt"
        if felder.get(feld, "").lower() != ist:
            return f"Freigabe gilt nicht für diese Fassung von {pfad} ({feld} passt nicht)"
    if datei_an(rev, STOPP_DATEI, cwd) is not None:
        return f"{STOPP_DATEI} liegt auf main"
    return None


def text_weckruf(funde: list[dict], kopf: str) -> str:
    zeilen = [f"Klingel: {len(funde)} Lieferung(en) für Claude seit dem letzten Weckruf. Nur ein Signal: Stand aus Git holen."]
    for f in funde:
        kurz = f["commit"][:7]
        if f["art"] == "Anfrage":
            zeilen.append(f"- Anfrage {f['id']} ({f['pfad']}) @{kurz}")
        elif f["art"] == "1b":
            zeilen.append(f"- 1b: {f['anzahl']} neue oder geänderte Zeile(n) @{kurz}")
        else:
            zeilen.append(f"- STOPP in einer neuen Zeile @{kurz}")
    zeilen.append(f"klingel-stand: {kopf}")
    return "\n".join(zeilen)


def lauf(gh, nummer: int, cwd: str = ".", jetzt: dt.datetime | None = None, trocken: bool = False,
         pilot_ende: dt.datetime | None = None) -> str:
    """Ein Lauf der Klingel. Gibt eine Zeile für das Log zurück."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    kopf = git("rev-parse", "HEAD", cwd=cwd).strip()
    grund = freigabe(cwd, kopf, jetzt, pilot_ende)
    if grund:
        return f"Ende: {grund}"
    kommentare = gh.kommentare(nummer)
    try:
        punkt = merkpunkt(kommentare, (gh.pr(nummer) or {}).get("body") or "")
        if punkt is None:
            return "Ende: noch kein Startpunkt („klingel-start: <sha>“ im Text des Klingel-PRs)"
        if subprocess.run(["git", "cat-file", "-e", f"{punkt}^{{commit}}"], cwd=cwd, capture_output=True).returncode:
            raise Stoerung(f"Merkpunkt {punkt[:7]} nicht im Repo")
        if subprocess.run(["git", "merge-base", "--is-ancestor", punkt, kopf], cwd=cwd, capture_output=True).returncode:
            raise Stoerung(f"Geschichte unterbrochen: {punkt[:7]} ist kein Vorfahre von main")
        funde = lieferungen(punkt, kopf, cwd)
        if not funde:
            return f"Ende: nichts für Claude seit {punkt[:7]}"
        aeltester = dt.datetime.fromisoformat(funde[0]["zeit"])
        if jetzt - aeltester > RUECKSTAND_MAX:
            raise Stoerung(f"Rückstand über 24 Stunden (älteste Lieferung {funde[0]['commit'][:7]})")
    except Stoerung as s:
        return stoerung_melden(gh, nummer, kommentare, str(s), jetzt, trocken)
    if weckrufe_heute(kommentare, jetzt) >= BUDGET_JE_TAG:
        return f"Ende: Budget von {BUDGET_JE_TAG} Weckrufen heute erschöpft, {len(funde)} Lieferung(en) warten"
    # Unmittelbar vorher neu lesen: Kopf (über die API), Stopp, Ende, Budget, Schlüssel
    kopf2 = gh.main_kopf()
    if kopf2 != kopf:
        return f"Ende: main hat sich bewegt ({kopf[:7]} → {str(kopf2)[:7]}), der nächste Lauf übernimmt"
    grund = freigabe(cwd, kopf, jetzt, pilot_ende)
    if grund:
        return f"Ende: {grund}"
    kommentare = gh.kommentare(nummer)
    if weckrufe_heute(kommentare, jetzt) >= BUDGET_JE_TAG:
        return "Ende: Budget erschöpft (beim Nachlesen)"
    if any(f"klingel-stand: {kopf}" in (k.get("body") or "") for k in eigene(kommentare)):
        return f"Ende: Weckruf für {kopf[:7]} gibt es schon"
    text = text_weckruf(funde, kopf)
    if trocken:
        return "TROCKEN, würde senden:\n" + text
    try:
        gh.kommentieren(nummer, text)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        nachher = gh.kommentare(nummer)
        if any(f"klingel-stand: {kopf}" in (k.get("body") or "") for k in eigene(nachher)):
            return f"Weckruf für {kopf[:7]} gesendet (Antwort unklar, zurückgelesen: da)"
        raise RuntimeError(f"Senden unklar ({type(e).__name__}), zurückgelesen: nicht da; nicht wiederholt") from e
    nachher = gh.kommentare(nummer)
    treffer = sum(1 for k in eigene(nachher) if f"klingel-stand: {kopf}" in (k.get("body") or ""))
    if treffer != 1:
        raise RuntimeError(f"Zurücklesen: {treffer} Weckrufe für {kopf[:7]} statt genau einem")
    return f"Weckruf für {kopf[:7]} gesendet ({len(funde)} Lieferung(en)), zurückgelesen"


def stoerung_melden(gh, nummer: int, kommentare: list[dict], grund: str, jetzt: dt.datetime, trocken: bool) -> str:
    heute = jetzt.astimezone(BERLIN).date().isoformat()
    if any(f"{STOERUNG_MARKE}{heute}" in (k.get("body") or "") for k in eigene(kommentare)):
        return f"STÖRUNG (heute schon gemeldet): {grund}"
    text = (f"Klingel-Störung: {grund}. Kein Weckruf, nichts zurückgesetzt; der Takt läuft weiter.\n"
            f"{STOERUNG_MARKE}{heute}")
    if trocken:
        return "TROCKEN, würde Störung melden:\n" + text
    gh.kommentieren(nummer, text)
    return f"STÖRUNG gemeldet: {grund}"


def neustart_setzen(gh, nummer: int, sha: str, cwd: str = ".", trocken: bool = False,
                    jetzt: dt.datetime | None = None, pilot_ende: dt.datetime | None = None) -> str:
    """Nur von Hand (workflow_dispatch, Klasse B): neuen Merkpunkt nach einer Störung setzen, ohne Weckinhalt."""
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return "STÖRUNG: Neustart braucht eine volle Commit-Kennung (40 Zeichen)"
    kopf = git("rev-parse", "HEAD", cwd=cwd).strip()
    grund = freigabe(cwd, kopf, jetzt or dt.datetime.now(dt.timezone.utc), pilot_ende)
    if grund:
        return f"Ende: {grund}"
    if subprocess.run(["git", "merge-base", "--is-ancestor", sha, kopf], cwd=cwd, capture_output=True).returncode:
        return f"STÖRUNG: {sha[:7]} ist kein Vorfahre von main"
    text = f"Klingel: Neustart von Hand, Merkpunkt neu gesetzt. Kein Weckinhalt.\nklingel-stand: {sha}"
    if trocken:
        return "TROCKEN, würde senden:\n" + text
    gh.kommentieren(nummer, text)
    return f"Neustart gesetzt auf {sha[:7]}"


def main() -> int:
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GH_TOKEN", "")
    nummer = os.environ.get("KLINGEL_PR", "")
    trocken = os.environ.get("KLINGEL_TROCKEN") == "1"
    if not repo or not nummer.isdigit() or (not token and not trocken):
        print("Ende: GITHUB_REPOSITORY, KLINGEL_PR oder GH_TOKEN fehlt")
        return 1
    try:
        pilot_ende = dt.datetime.fromisoformat(os.environ.get("PILOT_ENDE", ""))
    except ValueError:
        pilot_ende = None
    if pilot_ende is None or pilot_ende.tzinfo is None:
        print("Ende: PILOT_ENDE fehlt oder hat keine Zeitzone; ohne festes Ende klingelt nichts")
        return 1
    neustart = os.environ.get("KLINGEL_NEUSTART", "").strip()
    if neustart:
        ergebnis = neustart_setzen(GitHub(repo, token), int(nummer), neustart, trocken=trocken, pilot_ende=pilot_ende)
    else:
        ergebnis = lauf(GitHub(repo, token), int(nummer), trocken=trocken, pilot_ende=pilot_ende)
    print(ergebnis)
    return 1 if ergebnis.startswith("STÖRUNG") else 0


if __name__ == "__main__":
    sys.exit(main())
