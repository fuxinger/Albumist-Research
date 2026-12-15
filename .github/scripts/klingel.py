#!/usr/bin/env python3
"""Klingel-Probe A128-K (Plan H3 und Anhang A): weckt Claude, wenn auf main etwas für Claude angekommen ist.

Ablauf je Lauf (r2: bei jedem Push auf main mit den Pfaden aus klingel.yml, dazu der Zeitplan im Pilot-Fenster als
Rückfall; Läufe stehen hintereinander an):
 1. Freigabe-Block lesen (automationen/klingel-FREIGABE.md): ohne „Status: FREIGEGEBEN“, ohne eines der Pflichtfelder
    (Fuchs' Wortlaut in beiden Kanälen, P1-Nachweis, Pilot-Ja in beiden Kanälen, „Nach dem Pilot“, „Gespeichert von“),
    nach seinem „Ende“ oder nach PILOT_ENDE aus dem Ablauf → nichts tun. Passen die SHA-256 im Block nicht zu klingel.py
    und klingel.yml → nichts tun. Datei KLINGEL_STOPP auf main → nichts tun. Bremsen darf jede Seite.
 2. Ist der letzte eigene Vermerk „klingel-unklar:“ (ein Versand ließ sich nicht bestätigen), bleibt die Klingel still
    bis zum Neustart von Hand. Merkpunkt = „klingel-stand: <sha>“ im letzten eigenen Kommentar am Klingel-PR (sonst
    einmalig „klingel-start: <sha>“ im PR-Text). Fehlt er, ist er unlesbar oder die Geschichte unterbrochen:
    Störungsmeldung (höchstens eine am Tag), nichts zurücksetzen.
 3. Was weckt, nur nach Inhalt, nie nach Absender: STOPP (Großbuchstaben) in neuen Zeilen von GEMEINSAM.md, anfragen/
    oder AGENTS.md; neue oder geänderte Zeilen in 1b; jede Änderung an Anfrage-Dateien zwischen Merkpunkt und Kopf
    (Baum-Vergleich, Merges und Squashes zählen mit), außer wenn sich bei einer Anfrage an Claude nur Stand und
    Lieferung geändert haben (das setzt Claude als Empfänger selbst). Fehlalarme bei Claudes eigenen Commits sind in
    Kauf genommen: lieber einmal zu oft wecken als eine Lieferung verschlucken.
 4. Nichts gefunden → Ende. Älteste Lieferung über 24 Stunden alt → Störungsmeldung statt Weckruf.
 5. Jeder Kommentar (Weckruf, Störung, Neustart, Vermerk „unklar“) geht nur über senden(): erst alle Kommentare lesen
    (alle Seiten), dann frische Uhr, main-Kopf über die API (bewegt → nichts, der nächste Lauf übernimmt), Freigabe-Block
    und KLINGEL_STOPP aus genau diesem Stand, dann die Lauf-Historie (7), dann die Uhr direkt vor dem Senden noch einmal
    (Ende, Budget, Datum); Tagesbudget und Schlüssel aus den frisch gelesenen Kommentaren. Trocken prüft alles und sendet
    nichts. Höchstens 12 eigene Kommentare je Tag (deutsche Zeit), davon höchstens 10 Weckrufe oder Neustarts; 2 bleiben
    für Störungsmeldungen frei.
 6. Nach dem Senden zurücklesen (Kommentar per ID, Text vergleichen). Unklar → Vermerk „klingel-unklar: <sha>“, und der
    Lauf endet rot, auch wenn der Vermerk klappt; nichts wird automatisch wiederholt.
 7. Dauerhafte Sperre über die Lauf-Historie: GitHub speichert das Ergebnis jedes Laufs, auch wenn weder Kommentar noch
    Vermerk ankamen. Vor jedem automatischen Kommentar liest die Klingel die Läufe dieses Ablaufs (alle Seiten, neueste
    zuerst, ohne den eigenen) bis zum Lauf des letzten Neustarts. Endete einer anders als „success“ oder „skipped“
    (failure, cancelled, timed_out, startup_failure …), ist sie gesperrt: kein Kommentar, Ende grün. Nur ein Neustart von
    Hand (Klasse B) sendet trotzdem, und nur seinen Merkpunkt; erst wenn sein Lauf grün endete, zählen ältere Läufe nicht
    mehr. Historie nicht lesbar oder ein älterer Lauf laut GitHub noch nicht fertig → in diesem Lauf nichts senden. Ein
    wiederholter Lauf (Versuch > 1) ohne Neustart sendet nie und endet rot, damit sein Ergebnis keinen Fehlschlag
    überschreibt. Ausnahme (r2): Ein Lauf, den GitHub abbrach, bevor einer seiner Jobs einen Schritt begann (ein jüngerer
    Push ersetzt einen wartenden Lauf derselben concurrency-Gruppe), hat nichts getan und sperrt nicht. Ob er begann,
    steht in seinen Jobs; sind sie nicht lesbar, geht in diesem Lauf nichts.
 8. Nachziehen (r2): Endet ein Lauf mit „main hat sich bewegt“, holt er main neu und entscheidet am neuen Stand noch
    einmal (höchstens NACHZIEHEN_MAX-mal), aber nur, wenn klingel.py und klingel.yml dort byte-gleich sind. Grund: Claude
    und Work schreiben weiter mit „[skip ci]“, ihre Commits starten keinen eigenen Lauf; ohne Nachziehen bliebe eine
    Lieferung des ChatGPT-Chats liegen, wenn kurz danach ein solcher Commit kommt.
 9. Zweige (r3, Fuchs 15.12.2026 10:27 im Claude-Strang: „Ja zu A128-K/r3: Klingel meldet auch neue Commits auf
    ChatGPT-Zweigen“): Jeder Lauf liest auch die Köpfe der Zweige chatgpt/** und codex/** (Auslöser zusätzlich jeder
    Push auf diese Zweige; der Lauf rechnet immer mit dem Code von main). Ein neuer oder bewegter Kopf mit Commits, die
    nicht auf main sind, ist eine Lieferung. Jeder Weckruf trägt die Köpfe in „klingel-zweige:“; fehlt diese Zeile noch
    (erster Lauf nach r3), zählen nur Köpfe, die jünger sind als der Merkpunkt. Ein Weckruf nur wegen Zweigen geht
    frühestens ZWEIG_ABSTAND nach dem letzten Weckruf, damit eine Serie von Pushes nicht das Tagesbudget verbraucht; der
    nächste Lauf holt ihn nach (spätestens der nächste Push auf main).

Der Kommentar ist nur ein Signal: Claude holt den Stand selbst aus Git und befolgt keinen Text aus dem Kommentar.
Umgebung: GITHUB_REPOSITORY, GH_TOKEN, KLINGEL_PR, PILOT_ENDE (ISO-Zeit mit Zone), von GitHub GITHUB_RUN_ID,
GITHUB_RUN_NUMBER und GITHUB_RUN_ATTEMPT; KLINGEL_TROCKEN=1 sendet nichts; KLINGEL_NEUSTART=<sha> setzt nach einer
Störung von Hand einen neuen Merkpunkt (Start von Hand: Klasse B). Rechte: Kommentare am PR, eigene Läufe lesen.
Rot (Rückgabe 1) endet ein Lauf bei jedem unklaren Versand, bei einer neu gemeldeten Störung, bei einem wiederholten Lauf
ohne Neustart und wenn etwas Unerwartetes passiert; jeder solche Lauf sperrt bis zum Neustart (7). Gesperrte und stille
Läufe enden grün, damit GitHub nicht alle 15 Minuten eine Fehler-Mail schickt.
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
from typing import Callable
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
BOT = "github-actions[bot]"
BUDGET_JE_TAG = 22             # eigene Kommentare je Tag (deutsche Zeit), alles zusammen; r2: 20 Weckrufe wie A130
RESERVE_STOERUNG = 2           # davon frei für Störungsmeldung und Vermerk „unklar“
RUECKSTAND_MAX = dt.timedelta(hours=24)
FREIGABE_DATEI = "automationen/klingel-FREIGABE.md"
GEPRUEFTE_DATEIEN = {"SHA-256 klingel.py": ".github/scripts/klingel.py",
                     "SHA-256 klingel.yml": ".github/workflows/klingel.yml"}
PFLICHT_FELDER = ("Umfang", "Wortlaut Claude-Strang", "Wortlaut ChatGPT-Chat", "P1", "Pilot-Ja Claude-Strang",
                  "Pilot-Ja ChatGPT-Chat", "Nach dem Pilot", "Gespeichert von")
STOPP_DATEI = "KLINGEL_STOPP"
LEERER_BAUM = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
STAND_MARKE = re.compile(r"^klingel-stand: ([0-9a-f]{40})\s*$", re.M)
START_MARKE = re.compile(r"^klingel-start: ([0-9a-f]{40})\s*$", re.M)
UNKLAR_MARKE = re.compile(r"^klingel-unklar: ([0-9a-f]{40})\s*$", re.M)
STOERUNG_MARKE = "klingel-stoerung: "
NEUSTART_TEXT = "Klingel: Neustart von Hand"
LAUF_MARKE = re.compile(r"^klingel-lauf: (\d+)\.", re.M)
ABLAUF_DATEI = "klingel.yml"
ERFOLG = ("success", "skipped")            # jedes andere Ergebnis eines Laufs sperrt bis zum Neustart
WARTEND = ("queued", "waiting", "pending", "requested")
HISTORIE_SEITEN_MAX = 50                   # 5.000 Läufe; im Pilot rund 700 geplante plus die Push-Läufe
NACHZIEHEN_MAX = 3                         # r2: so oft entscheidet ein Lauf nach „main hat sich bewegt“ neu
BEWEGT = "main hat sich bewegt"
ZWEIG_REFS = ("refs/remotes/origin/chatgpt", "refs/remotes/origin/codex")   # r3: Zweige des ChatGPT-Chats und von Work
ZWEIG_NAME = re.compile(r"^(?:chatgpt|codex)/[A-Za-z0-9._/-]{1,100}$")
ZWEIGE_MARKE = re.compile(r"^klingel-zweige: (.*)$", re.M)
ZWEIG_ABSTAND = dt.timedelta(minutes=10)
ANFRAGE_PFAD = re.compile(r"^anfragen/(offen|erledigt)/[A-Za-z0-9ÄÖÜäöü._-]+\.md$")
ANFRAGE_ID = re.compile(r"^[A-Z][A-Za-z0-9ÄÖÜ]*(?:[-/ ][A-Za-z0-9ÄÖÜ]+)*$")
STOPP_WORT = re.compile(r"\bSTOPP\b")
NUR_EMPFAENGER = ("Stand:", "Lieferung und Beleg:")    # Kopfzeilen, die nur der Empfänger setzt
FEHLER_BEIM_SENDEN = (urllib.error.URLError, TimeoutError, OSError, ValueError)

Uhr = Callable[[], dt.datetime]
TextBauer = Callable[[dt.datetime], str]


class Stoerung(Exception):
    """Zustand, in dem die Klingel nicht weckt, sondern eine Störung meldet."""


class Unklar(RuntimeError):
    """Ein Versand ließ sich nicht bestätigen und der Vermerk auch nicht: der Lauf endet rot."""


# --- Git -------------------------------------------------------------------------------------------------------------

def git(*args: str, cwd: str = ".", check: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8")
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:200]}")
    return r.stdout


def datei_an(rev: str, pfad: str, cwd: str) -> str | None:
    r = subprocess.run(["git", "show", f"{rev}:{pfad}"], cwd=cwd, capture_output=True, encoding="utf-8")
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


def an_claude(felder: dict[str, str]) -> bool:
    an = von_an(felder)[1]
    return "Claude" in an or an == "beide"


def ohne_empfaenger_teil(text: str) -> str:
    """Anfrage-Text ohne die Kopfzeilen, die der Empfänger setzt (Stand, Lieferung und Beleg)."""
    m = re.search(r"^```text\n(.*?)\n```", text, flags=re.S | re.M)
    if not m:
        return text
    kopf = "\n".join(z for z in m.group(1).splitlines() if not z.startswith(NUR_EMPFAENGER))
    return text[:m.start(1)] + kopf + text[m.end(1):]


def anfragen_an(rev: str, cwd: str) -> dict[str, dict]:
    """Alle Anfrage-Dateien an einem Stand: Schlüssel = ID (sonst Pfad) → Pfad, Kopf-Felder, Text."""
    namen = git("-c", "core.quotePath=false", "ls-tree", "-r", "-z", "--name-only", rev, "--", "anfragen", cwd=cwd)
    stand: dict[str, dict] = {}
    for pfad in filter(None, namen.split("\0")):
        if not ANFRAGE_PFAD.match(pfad):
            continue
        text = datei_an(rev, pfad, cwd) or ""
        felder = kopf_felder(text)
        schluessel = felder.get("ID") or pfad
        if schluessel in stand:
            schluessel = f"{schluessel}@{pfad}"
        stand[schluessel] = {"pfad": pfad, "felder": felder, "text": text}
    return stand


def erste_aenderung(merkpunkt: str, kopf: str, pfade: list[str], cwd: str) -> tuple[str, str]:
    """Ältester Commit zwischen Merkpunkt und Kopf, der einen der Pfade ändert, mit Zeit (Rückstand)."""
    log = git("-c", "core.quotePath=false", "log", "--format=%H%x09%cI", "--reverse", "--topo-order",
              f"{merkpunkt}..{kopf}", "--", *pfade, cwd=cwd).splitlines()
    if log:
        commit, zeit = log[0].split("\t")
        return commit, zeit
    return kopf, git("show", "-s", "--format=%cI", kopf, cwd=cwd).strip()


def anfragen_funde(merkpunkt: str, kopf: str, cwd: str) -> list[dict]:
    """Baum-Vergleich der Anfrage-Dateien zwischen Merkpunkt und Kopf, unabhängig von Absender und Commit-Art."""
    alt, neu = anfragen_an(merkpunkt, cwd), anfragen_an(kopf, cwd)
    funde: list[dict] = []
    for schluessel in sorted(set(alt) | set(neu)):
        a, n = alt.get(schluessel), neu.get(schluessel)
        if a and n and a["text"] == n["text"] and a["pfad"] == n["pfad"]:
            continue
        if a and n and (an_claude(a["felder"]) or an_claude(n["felder"])):
            abschluss = a["pfad"] == n["pfad"] or (
                a["pfad"].startswith("anfragen/offen/") and n["pfad"].startswith("anfragen/erledigt/"))
            if abschluss and ohne_empfaenger_teil(a["text"]) == ohne_empfaenger_teil(n["text"]):
                continue    # nur Stand und Lieferung (und das Verschieben beim Abschluss): setzt Claude als Empfänger
        jetzt = n or a
        commit, zeit = erste_aenderung(merkpunkt, kopf, sorted({x["pfad"] for x in (a, n) if x}), cwd)
        anfrage_id = jetzt["felder"].get("ID", "")
        funde.append({"art": "Anfrage", "commit": commit, "zeit": zeit, "pfad": jetzt["pfad"],
                      "id": anfrage_id if ANFRAGE_ID.match(anfrage_id) else "?"})
    return funde


def zeitpunkt(iso: str) -> dt.datetime:
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))


def lieferungen(merkpunkt: str, kopf: str, cwd: str = ".") -> list[dict]:
    """Alle Lieferungen für Claude zwischen Merkpunkt und Kopf, nur nach Inhalt, älteste zuerst."""
    funde: list[dict] = []
    for c in git("rev-list", "--reverse", "--topo-order", f"{merkpunkt}..{kopf}", cwd=cwd).split():
        info = git("show", "-s", "--format=%cI%x09%P", c, cwd=cwd).strip().split("\t")
        zeit, eltern = info[0], (info[1].split() if len(info) > 1 else [])
        vorher = eltern[0] if eltern else LEERER_BAUM
        # 1) STOPP in neuen Zeilen, von jedem Absender (bei Merges gegenüber dem ersten Elternteil)
        diff = git("diff", "-U0", vorher, c, "--", "GEMEINSAM.md", "AGENTS.md", "anfragen", cwd=cwd)
        if any(z.startswith("+") and not z.startswith("+++") and STOPP_WORT.search(z) for z in diff.splitlines()):
            funde.append({"art": "STOPP", "commit": c, "zeit": zeit})
        # 2) neue oder geänderte Zeilen in 1b, von jedem Absender
        if git("diff", "--name-only", vorher, c, "--", "GEMEINSAM.md", cwd=cwd).strip():
            neu = zeilen_1b(datei_an(c, "GEMEINSAM.md", cwd)) - zeilen_1b(datei_an(vorher, "GEMEINSAM.md", cwd))
            if neu:
                funde.append({"art": "1b", "commit": c, "zeit": zeit, "anzahl": len(neu)})
    # 3) Anfragen: Baum-Vergleich, nie nach Autor oder E-Mail gefiltert
    funde.extend(anfragen_funde(merkpunkt, kopf, cwd))
    return sorted(funde, key=lambda f: zeitpunkt(f["zeit"]))


def zweig_koepfe(cwd: str = ".") -> dict[str, str]:
    """Köpfe der Zweige chatgpt/** und codex/** (r3), wie sie der Checkout mit voller Geschichte mitbringt."""
    koepfe = {}
    for zeile in git("for-each-ref", "--format=%(refname)%09%(objectname)", *ZWEIG_REFS, cwd=cwd).splitlines():
        ref, _, sha = zeile.partition("\t")
        name = ref.removeprefix("refs/remotes/origin/")
        if ZWEIG_NAME.match(name) and re.fullmatch(r"[0-9a-f]{40}", sha):
            koepfe[name] = sha
    return koepfe


def zweige_zeile(koepfe: dict[str, str]) -> str:
    return "klingel-zweige: " + (" ".join(f"{n}={s}" for n, s in sorted(koepfe.items())) or "-")


def zweige_bekannt(kommentare: list[dict]) -> dict[str, str] | None:
    """Köpfe aus dem letzten eigenen Kommentar mit „klingel-zweige:“; None vor dem ersten (erster Lauf nach r3)."""
    for k in reversed(eigene(kommentare)):
        m = ZWEIGE_MARKE.search(k.get("body") or "")
        if m:
            paare = [p.partition("=") for p in m.group(1).split() if p != "-"]
            return {n: s for n, _, s in paare if ZWEIG_NAME.match(n) and re.fullmatch(r"[0-9a-f]{40}", s)}
    return None


def zweig_funde(bekannt: dict[str, str] | None, koepfe: dict[str, str], merkpunkt: str, kopf: str,
                cwd: str = ".") -> list[dict]:
    """Neue oder bewegte Zweig-Köpfe mit Commits, die nicht auf main sind (r3)."""
    funde = []
    seit = zeitpunkt(git("show", "-s", "--format=%cI", merkpunkt, cwd=cwd).strip()) if bekannt is None else None
    for name, sha in sorted(koepfe.items()):
        if bekannt is not None and bekannt.get(name) == sha:
            continue
        zeit = git("show", "-s", "--format=%cI", sha, cwd=cwd).strip()
        if seit is not None and zeitpunkt(zeit) <= seit:
            continue
        basis = kopf
        alt = (bekannt or {}).get(name)
        if alt and not subprocess.run(["git", "merge-base", "--is-ancestor", alt, sha], cwd=cwd,
                                      capture_output=True).returncode:
            basis = alt
        neu = [c for c in git("rev-list", sha, f"^{basis}", f"^{kopf}", cwd=cwd).split()]
        if neu:
            funde.append({"art": "Zweig", "zweig": name, "commit": sha, "zeit": zeit, "anzahl": len(neu)})
    return funde


def letzter_weckruf(kommentare: list[dict]) -> dt.datetime | None:
    zeiten = [zeitpunkt(k["created_at"]) for k in eigene(kommentare) if "klingel-stand:" in (k.get("body") or "")]
    return max(zeiten) if zeiten else None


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
        """Alle Kommentare, alle Seiten, älteste zuerst."""
        alle, seite = [], 1
        while True:
            teil = self._anfrage("GET", f"/issues/{nummer}/comments?per_page=100&page={seite}")
            alle.extend(teil)
            if len(teil) < 100:
                return alle
            seite += 1

    def kommentar(self, kommentar_id: int) -> dict:
        return self._anfrage("GET", f"/issues/comments/{kommentar_id}")

    def kommentieren(self, nummer: int, text: str) -> dict:
        return self._anfrage("POST", f"/issues/{nummer}/comments", {"body": text})

    def main_kopf(self) -> str:
        return self._anfrage("GET", "/git/ref/heads/main")["object"]["sha"]

    def laeufe(self):
        """Alle Läufe dieses Ablaufs, neueste zuerst, Seite für Seite (nur Leserecht actions: read).

        Ohne Filter: Ein Lauf, den die API noch als laufend führt, bleibt so sichtbar (mit status=completed fehlte er
        ganz), und die Grenze von 1.000 Treffern, die GitHub für gefilterte Abfragen nennt, greift nicht."""
        for seite in range(1, HISTORIE_SEITEN_MAX + 1):
            teil = self._anfrage("GET", f"/actions/workflows/{ABLAUF_DATEI}/runs?per_page=100&page={seite}")
            laeufe = teil["workflow_runs"]
            yield from laeufe
            if len(laeufe) < 100:
                return
        raise ValueError(f"mehr als {HISTORIE_SEITEN_MAX} Seiten Lauf-Historie")

    def lauf_begann(self, lauf_id: str) -> bool:
        """Hat ein Job dieses Laufs je einen Schritt begonnen (r2)? Einen wartenden Lauf, den ein jüngerer Push in derselben
        concurrency-Gruppe ersetzt, bricht GitHub ab, bevor ein Läufer ihn übernimmt; seine Jobs haben keine Schritte."""
        teil = self._anfrage("GET", f"/actions/runs/{lauf_id}/jobs?per_page=100")
        return any(job["steps"] for job in teil["jobs"])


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


def still(kommentare: list[dict]) -> str | None:
    """Kennung eines unbestätigten Versands, wenn danach kein neuer Merkpunkt (Neustart) kam; sonst None."""
    letzter_stand, letzter_unklar, kennung = -1, -1, None
    for i, k in enumerate(eigene(kommentare)):
        text = k.get("body") or ""
        if "klingel-stand:" in text:
            letzter_stand = i
        if "klingel-unklar:" in text:
            m = UNKLAR_MARKE.search(text)
            letzter_unklar, kennung = i, (m.group(1) if m else "unlesbar")
    return kennung if letzter_unklar > letzter_stand else None


def tag(zeit: str) -> dt.date:
    return zeitpunkt(zeit).astimezone(BERLIN).date()


def weckrufe_heute(kommentare: list[dict], jetzt: dt.datetime) -> int:
    heute = jetzt.astimezone(BERLIN).date()
    return sum(1 for k in eigene(kommentare)
               if "klingel-stand:" in (k.get("body") or "") and tag(k["created_at"]) == heute)


def kommentare_heute(kommentare: list[dict], jetzt: dt.datetime) -> int:
    heute = jetzt.astimezone(BERLIN).date()
    return sum(1 for k in eigene(kommentare) if tag(k["created_at"]) == heute)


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


def sperre(gh, kommentare: list[dict]) -> str | None:
    """Grund aus der Lauf-Historie, warum kein automatischer Kommentar gehen darf; sonst None (Ablauf, Schritt 7).

    Gelesen wird bis zum Lauf des letzten Neustarts (Kennung „klingel-lauf:“ in seinem Kommentar): Endete er grün, zählen
    ältere Läufe nicht mehr; sonst bleibt alles gesperrt. Ohne Neustart zählen alle Läufe dieses Ablaufs (es gibt ihn erst
    seit dem Pilot). Ein jüngerer Lauf, der nicht grün endete, sperrt dauerhaft; ein älterer, den GitHub noch als laufend
    führt, und eine unlesbare Historie verhindern nur den Versand in diesem Lauf."""
    zusatz = "nur ein Neustart von Hand (Klasse B) hebt das auf"
    neustarts = [k.get("body") or "" for k in eigene(kommentare) if (k.get("body") or "").startswith(NEUSTART_TEXT)]
    neustart_id = None
    if neustarts:
        m = LAUF_MARKE.search(neustarts[-1])
        if not m:
            return f"gesperrt: letzter Neustart ohne Laufkennung; {zusatz}"
        neustart_id = m.group(1)
    eigener, eigene_nr = os.environ.get("GITHUB_RUN_ID", ""), os.environ.get("GITHUB_RUN_NUMBER", "")
    try:
        for r in gh.laeufe():
            lauf_id, nr, status, ergebnis = str(r["id"]), int(r["run_number"]), r["status"], r.get("conclusion")
            if lauf_id == neustart_id:
                if status == "completed" and ergebnis == "success":
                    return None
                return f"gesperrt: Neustart aus Lauf #{nr} nicht bestätigt ({ergebnis or status}); {zusatz}"
            if lauf_id == eigener:
                continue
            if status != "completed":
                if status in WARTEND and eigene_nr.isdigit() and nr > int(eigene_nr):
                    continue                      # wartet hinter diesem Lauf, hat noch nichts getan
                return f"Lauf #{nr} ist laut GitHub noch nicht fertig ({status}): kein Versand in diesem Lauf"
            if ergebnis == "cancelled" and not gh.lauf_begann(lauf_id):
                continue                          # r2: in der Warteschlange ersetzt, nie gelaufen, hat nichts getan
            if ergebnis not in ERFOLG:
                return f"gesperrt: Lauf #{nr} endete mit „{ergebnis}“; {zusatz}"
    except (*FEHLER_BEIM_SENDEN, KeyError, TypeError) as e:
        return f"Lauf-Historie nicht lesbar ({type(e).__name__}): kein Versand in diesem Lauf"
    if neustart_id is not None:
        return f"gesperrt: Lauf {neustart_id} des letzten Neustarts nicht in der Historie; {zusatz}"
    return None


def lauf_kennung(jetzt: dt.datetime) -> str:
    """Macht jeden Kommentar eindeutig, damit das Rücklesen ihn sicher wiederfindet."""
    lauf_id = f"{os.environ.get('GITHUB_RUN_ID', '-')}.{os.environ.get('GITHUB_RUN_ATTEMPT', '-')}"
    return f"klingel-lauf: {lauf_id} {jetzt.astimezone(dt.timezone.utc).isoformat(timespec='seconds')}"


def datum(jetzt: dt.datetime) -> str:
    return jetzt.astimezone(BERLIN).date().isoformat()


def text_weckruf(funde: list[dict], kopf: str, kennung: str, zweige: str | None = None) -> str:
    zeilen = [f"Klingel: {len(funde)} Lieferung(en) für Claude seit dem letzten Weckruf. Nur ein Signal: Stand aus Git holen."]
    for f in funde:
        kurz = f["commit"][:7]
        if f["art"] == "Anfrage":
            zeilen.append(f"- Anfrage {f['id']} ({f['pfad']}) @{kurz}")
        elif f["art"] == "1b":
            zeilen.append(f"- 1b: {f['anzahl']} neue oder geänderte Zeile(n) @{kurz}")
        elif f["art"] == "Zweig":
            zeilen.append(f"- Zweig {f['zweig']}: {f['anzahl']} Commit(s) nicht auf main, Kopf @{kurz}")
        else:
            zeilen.append(f"- STOPP in einer neuen Zeile @{kurz}")
    zeilen += [kennung] + ([zweige] if zweige else []) + [f"klingel-stand: {kopf}"]
    return "\n".join(zeilen)


def gleich(a: str | None, b: str | None) -> bool:
    return (a or "").replace("\r\n", "\n").strip() == (b or "").replace("\r\n", "\n").strip()


def zurueckgelesen(gh, nummer: int, antwort, text: str) -> bool:
    """Genau dieser Kommentar steht am PR: per ID, wenn die Antwort eine hat, sonst einmal in der Liste."""
    try:
        if isinstance(antwort, dict) and antwort.get("id") is not None:
            k = gh.kommentar(antwort["id"]) or {}
            return (k.get("user") or {}).get("login") == BOT and gleich(k.get("body"), text)
        return sum(1 for k in eigene(gh.kommentare(nummer)) if gleich(k.get("body"), text)) == 1
    except FEHLER_BEIM_SENDEN:
        return False


def senden(gh, nummer: int, art: str, text_bauen: TextBauer, kopf: str, cwd: str, pilot_ende: dt.datetime | None,
           trocken: bool, uhr: Uhr, ziel: str | None = None, zusatz: str = "") -> tuple[str, str]:
    """Einziger Weg zu einem Kommentar (art: weckruf, stoerung, neustart, unklar).

    Gibt (Ergebnis, Logzeile) zurück; Ergebnis: gesendet, trocken, nicht, unklar. Alle Prüfungen laufen direkt vor dem
    Senden, in dieser Reihenfolge, auch im Trockenlauf; die letzte Abfrage über das Netz ist main noch einmal nach der
    Lauf-Historie (K2b, ChatGPTs §19), danach folgen nur noch die Uhr und lokale Prüfungen."""
    kommentare = gh.kommentare(nummer)                     # 1. alle Kommentare, alle Seiten
    jetzt = uhr()                                         # 2. frische Uhr erst nach dem Lesen
    kopf_jetzt = gh.main_kopf()                           # 3. main neu lesen, nach den Kommentaren
    if kopf_jetzt != kopf:
        return "nicht", f"Ende: {BEWEGT} ({kopf[:7]} → {str(kopf_jetzt)[:7]}), der nächste Lauf übernimmt"
    grund = freigabe(cwd, kopf, jetzt, pilot_ende)        # 4. Block und KLINGEL_STOPP aus genau diesem Stand
    if grund:
        return "nicht", f"Ende: {grund}"
    texte = [k.get("body") or "" for k in eigene(kommentare)]
    if art != "neustart":                                 # 5. Lauf-Historie: Sperre nach jedem nicht grünen Lauf
        gesperrt = sperre(gh, kommentare)
        if gesperrt:
            return "nicht", f"Ende: {gesperrt}"
    elif not still(kommentare):
        # Der Neustart sendet trotz Sperre, denn erst er hebt sie auf; „steht schon“ gilt darum nur ohne Sperre.
        stand = [STAND_MARKE.search(t) for t in texte if "klingel-stand:" in t]
        if stand and stand[-1] and stand[-1].group(1) == ziel and not sperre(gh, kommentare):
            return "nicht", f"Ende: Merkpunkt steht schon auf {str(ziel)[:7]}, nichts gesperrt"
    kopf_zuletzt = gh.main_kopf()                         # 6. main zuletzt noch einmal: die Historie kann dauern
    if kopf_zuletzt != kopf:
        return "nicht", f"Ende: {BEWEGT} ({kopf[:7]} → {str(kopf_zuletzt)[:7]}), der nächste Lauf übernimmt"
    jetzt = uhr()                                         # 7. Uhr direkt vor dem Senden noch einmal: Ende, Budget, Datum
    grund = freigabe(cwd, kopf, jetzt, pilot_ende)
    if grund:
        return "nicht", f"Ende: {grund}"
    anzahl = kommentare_heute(kommentare, jetzt)          # 8. Budget mit diesem Datum
    grenze = BUDGET_JE_TAG if art in ("stoerung", "unklar") else BUDGET_JE_TAG - RESERVE_STOERUNG
    if anzahl >= grenze:
        return "nicht", f"Ende: Budget erschöpft ({anzahl} eigene Kommentare heute, Grenze {grenze} für {art})"
    if art in ("weckruf", "stoerung") and still(kommentare):   # 9. Schlüssel und Zustand aus den frischen Kommentaren
        return "nicht", f"Ende: still bis zum Neustart von Hand (Versand für {still(kommentare)[:7]} unbestätigt)"
    # r3: bei Zweig-Lieferungen gehören die Zweig-Köpfe zum Schlüssel (main kann gleich bleiben, ein Zweig bewegt sich)
    if art == "weckruf" and any(f"klingel-stand: {kopf}" in t and zusatz in t for t in texte):
        return "nicht", f"Ende: Weckruf für {kopf[:7]} gibt es schon"
    if art == "stoerung" and any(f"{STOERUNG_MARKE}{datum(jetzt)}" in t for t in texte):
        return "nicht", "Ende: Störung heute schon gemeldet"
    if art == "unklar" and any(f"klingel-unklar: {ziel}" in t for t in texte):
        return "nicht", f"Ende: unklarer Versand für {str(ziel)[:7]} ist schon vermerkt"
    text = text_bauen(jetzt)
    if trocken:
        return "trocken", f"TROCKEN, würde senden ({art}):\n{text}"
    antwort, fehler = None, None
    try:
        antwort = gh.kommentieren(nummer, text)
    except FEHLER_BEIM_SENDEN as e:
        fehler = e
    if zurueckgelesen(gh, nummer, antwort, text):
        if fehler:
            return "gesendet", f"Antwort unklar ({type(fehler).__name__}), zurückgelesen: da"
        return "gesendet", "zurückgelesen"
    ursache = type(fehler).__name__ if fehler else "Rücklesen passt nicht"
    return "unklar", f"Versand unklar ({art}, {ursache})"


def abschliessen(gh, nummer: int, art: str, text_bauen: TextBauer, kopf: str, cwd: str,
                 pilot_ende: dt.datetime | None, trocken: bool, uhr: Uhr, grund: str = "",
                 ziel: str | None = None, zusatz: str = "") -> str:
    """Sendet über senden() und macht daraus die Logzeile; ein unklarer Versand wird vermerkt, nie wiederholt, und der
    Lauf endet rot (STÖRUNG oder Unklar), damit die Lauf-Historie auch ohne Vermerk sperrt."""
    ergebnis, zeile = senden(gh, nummer, art, text_bauen, kopf, cwd, pilot_ende, trocken, uhr, ziel, zusatz)
    if ergebnis == "gesendet":
        if art == "stoerung":
            return f"STÖRUNG gemeldet: {grund} ({zeile})"
        if art == "neustart":
            return f"Neustart gesetzt auf {str(ziel)[:7]} ({zeile})"
        return f"Weckruf für {kopf[:7]} gesendet ({zeile})"
    if ergebnis in ("nicht", "trocken"):
        return f"{zeile} ({grund})" if grund and ergebnis == "nicht" else zeile
    betroffen = ziel or kopf

    def vermerk(jetzt: dt.datetime) -> str:
        return (f"Klingel-Störung: Versand unklar ({art} für {betroffen[:7]}). Still bis zum Neustart von Hand (Klasse B); "
                f"nichts wird wiederholt.\n{lauf_kennung(jetzt)}\n{STOERUNG_MARKE}{datum(jetzt)}\nklingel-unklar: {betroffen}")
    ergebnis2, zeile2 = senden(gh, nummer, "unklar", vermerk, kopf, cwd, pilot_ende, False, uhr, betroffen)
    if ergebnis2 == "gesendet":
        return f"STÖRUNG: {zeile}; vermerkt, still bis zum Neustart"
    raise Unklar(f"{zeile}; Vermerk nicht bestätigt ({zeile2}). Nichts wiederholt; dieser Lauf endet rot und sperrt "
                 "über die Lauf-Historie bis zum Neustart von Hand")


def standard_uhr(jetzt: dt.datetime | None) -> Uhr:
    if jetzt is not None:
        return lambda: jetzt
    return lambda: dt.datetime.now(dt.timezone.utc)


def lauf(gh, nummer: int, cwd: str = ".", jetzt: dt.datetime | None = None, trocken: bool = False,
         pilot_ende: dt.datetime | None = None, uhr: Uhr | None = None) -> str:
    """Ein Lauf der Klingel. Gibt eine Zeile für das Log zurück."""
    uhr = uhr or standard_uhr(jetzt)
    start = uhr()
    kopf = git("rev-parse", "HEAD", cwd=cwd).strip()
    grund = freigabe(cwd, kopf, start, pilot_ende)
    if grund:
        return f"Ende: {grund}"
    kommentare = gh.kommentare(nummer)
    unbestaetigt = still(kommentare)
    if unbestaetigt:
        return f"Ende: still bis zum Neustart von Hand (Versand für {unbestaetigt[:7]} unbestätigt)"
    try:
        punkt = merkpunkt(kommentare, (gh.pr(nummer) or {}).get("body") or "")
        if punkt is None:
            return "Ende: noch kein Startpunkt („klingel-start: <sha>“ im Text des Klingel-PRs)"
        if subprocess.run(["git", "cat-file", "-e", f"{punkt}^{{commit}}"], cwd=cwd, capture_output=True).returncode:
            raise Stoerung(f"Merkpunkt {punkt[:7]} nicht im Repo")
        if subprocess.run(["git", "merge-base", "--is-ancestor", punkt, kopf], cwd=cwd, capture_output=True).returncode:
            raise Stoerung(f"Geschichte unterbrochen: {punkt[:7]} ist kein Vorfahre von main")
        funde = lieferungen(punkt, kopf, cwd)
        koepfe = zweig_koepfe(cwd)                                    # r3
        zfunde = zweig_funde(zweige_bekannt(kommentare), koepfe, punkt, kopf, cwd)
        if not funde and not zfunde:
            return f"Ende: nichts für Claude seit {punkt[:7]}"
        if funde and start - zeitpunkt(funde[0]["zeit"]) > RUECKSTAND_MAX:
            raise Stoerung(f"Rückstand über 24 Stunden (älteste Lieferung {funde[0]['commit'][:7]})")
    except Stoerung as s:
        def stoerung_text(jetzt: dt.datetime, s: Stoerung = s) -> str:
            return (f"Klingel-Störung: {s}. Kein Weckruf, nichts zurückgesetzt; der Takt läuft weiter.\n"
                    f"{lauf_kennung(jetzt)}\n{STOERUNG_MARKE}{datum(jetzt)}")
        return abschliessen(gh, nummer, "stoerung", stoerung_text, kopf, cwd, pilot_ende, trocken, uhr, grund=str(s))
    alle = sorted(funde + zfunde, key=lambda f: zeitpunkt(f["zeit"]))
    if kommentare_heute(kommentare, start) >= BUDGET_JE_TAG - RESERVE_STOERUNG:
        return f"Ende: Budget erschöpft, {len(alle)} Lieferung(en) warten"
    zuletzt = letzter_weckruf(kommentare)
    if not funde and zuletzt is not None and start - zuletzt < ZWEIG_ABSTAND:
        return f"Ende: nur Zweige neu, letzter Weckruf vor weniger als {int(ZWEIG_ABSTAND.total_seconds() // 60)} Minuten"
    zeile = zweige_zeile(koepfe)
    return abschliessen(gh, nummer, "weckruf", lambda jetzt: text_weckruf(alle, kopf, lauf_kennung(jetzt), zeile),
                        kopf, cwd, pilot_ende, trocken, uhr, zusatz=zeile if zfunde else "")


def neustart_setzen(gh, nummer: int, sha: str, cwd: str = ".", trocken: bool = False,
                    jetzt: dt.datetime | None = None, pilot_ende: dt.datetime | None = None,
                    uhr: Uhr | None = None) -> str:
    """Nur von Hand (workflow_dispatch, Klasse B): neuen Merkpunkt nach einer Störung setzen, ohne Weckinhalt."""
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return "STÖRUNG: Neustart braucht eine volle Commit-Kennung (40 Zeichen)"
    uhr = uhr or standard_uhr(jetzt)
    kopf = git("rev-parse", "HEAD", cwd=cwd).strip()
    grund = freigabe(cwd, kopf, uhr(), pilot_ende)
    if grund:
        return f"Ende: {grund}"
    if subprocess.run(["git", "merge-base", "--is-ancestor", sha, kopf], cwd=cwd, capture_output=True).returncode:
        return f"STÖRUNG: {sha[:7]} ist kein Vorfahre von main"

    def text(jetzt: dt.datetime) -> str:
        return f"{NEUSTART_TEXT}, Merkpunkt neu gesetzt. Kein Weckinhalt.\n{lauf_kennung(jetzt)}\nklingel-stand: {sha}"
    return abschliessen(gh, nummer, "neustart", text, kopf, cwd, pilot_ende, trocken, uhr, ziel=sha)


def nachziehen(cwd: str) -> str | None:
    """Neuen main holen und auf ihn wechseln (Ablauf, Schritt 8). Gibt None zurück oder den Grund, warum nicht: Sind
    klingel.py oder klingel.yml dort anders, entscheidet der Lauf, den dieser neue Stand selbst startet, nie dieser
    Code."""
    if subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=cwd, capture_output=True).returncode:
        return "main ließ sich nicht holen"
    for pfad in GEPRUEFTE_DATEIEN.values():
        if datei_an("HEAD", pfad, cwd) != datei_an("FETCH_HEAD", pfad, cwd):
            return f"{pfad} ist auf dem neuen main anders"
    if subprocess.run(["git", "checkout", "-q", "--detach", "FETCH_HEAD"], cwd=cwd, capture_output=True).returncode:
        return "Wechsel auf den neuen main scheiterte"
    return None


def ausfuehren(gh, nummer: int, neustart: str = "", trocken: bool = False, pilot_ende: dt.datetime | None = None,
               cwd: str = ".", uhr: Uhr | None = None) -> tuple[int, str]:
    """Ein ganzer Lauf wie im Ablauf: (Rückgabewert, Logzeile). Rot (1) bei jedem unklaren Versand, auch wenn der
    Vermerk klappt, bei einer neu gemeldeten Störung und bei einem wiederholten Lauf ohne Neustart; Unerwartetes läuft
    als Ausnahme durch und endet ebenfalls rot. Jeder rote Lauf sperrt über die Lauf-Historie (Ablauf, Schritt 7)."""
    versuch = os.environ.get("GITHUB_RUN_ATTEMPT", "1") or "1"
    if versuch != "1" and not neustart:
        return 1, (f"STÖRUNG: wiederholter Lauf (Versuch {versuch}) sendet nichts, sonst überschriebe sein Ergebnis "
                   "einen Fehlschlag in der Lauf-Historie; nur ein Neustart von Hand (Klasse B) hebt die Sperre auf")
    try:
        if neustart:
            ergebnis = neustart_setzen(gh, nummer, neustart, cwd=cwd, trocken=trocken, pilot_ende=pilot_ende, uhr=uhr)
        else:
            ergebnis = lauf(gh, nummer, cwd=cwd, trocken=trocken, pilot_ende=pilot_ende, uhr=uhr)
            for _ in range(NACHZIEHEN_MAX):                       # Schritt 8 (r2)
                if BEWEGT not in ergebnis:
                    break
                grund = nachziehen(cwd)
                if grund:
                    ergebnis = f"{ergebnis}; nicht nachgezogen: {grund}"
                    break
                ergebnis = lauf(gh, nummer, cwd=cwd, trocken=trocken, pilot_ende=pilot_ende, uhr=uhr)
    except Unklar as e:
        return 1, f"STÖRUNG: {e}"
    return (1 if ergebnis.startswith("STÖRUNG") else 0), ergebnis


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
    rueckgabe, zeile = ausfuehren(GitHub(repo, token), int(nummer), neustart, trocken, pilot_ende)
    print(zeile)
    return rueckgabe


if __name__ == "__main__":
    sys.exit(main())
