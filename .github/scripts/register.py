#!/usr/bin/env python3
"""Anfragen als Dateien und Register-Prüfung (A128-O, Plan H4).

  python3 .github/scripts/register.py index     Übersicht der offenen Anfragen in GEMEINSAM.md §2 neu erzeugen
  python3 .github/scripts/register.py pruefen   Verstöße als FEHLER melden (Exit 1), Planungsgrenzen als HINWEIS

`pruefen` vergleicht auch mit der Basis des Umzugs (Archiv-Link in §2, über `git show`): Jede damals nicht
abgeschlossene §2-Zeile muss als Datei existieren, mit gleicher Richtung und gleichem „Stand vor dem Umzug“.

Die Prüfung ist kein Tor: Sie meldet nur. Optionen: --repo PFAD (Wurzel des Research-Repos, Standard: zwei Ebenen über
diesem Skript), --claude-md PFAD_ODER_URL (Standard: docs/CHATGPT.md auf main des App-Repos,
seit 29.12.2026; vorher CLAUDE.md), --ohne-netz (Rahmenvergleich
überspringen, dann HINWEIS statt Vergleich).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import urllib.request
from dataclasses import dataclass, field

STAENDE = ("OFFEN", "REGISTRIERT", "ÜBERNOMMEN", "ERLEDIGT", "WIDERSPRUCH", "BLOCKIERT", "ERSETZT")
ABGESCHLOSSEN = ("ERLEDIGT", "ERSETZT")
SEITEN = ("Claude", "ChatGPT", "beide", "Fuchs")
ALTE_SEITEN = ("Original-Claude",)  # ChatGPTs frühere Bezeichnung für Claude, nur in umgezogenen Anfragen
FELDER = ("ID", "Revision", "Von → an", "Klasse", "Stand", "Zeit und Basis", "Freigabe", "Frist", "Lieferung und Beleg",
          "Abnahme")
ID_MUSTER = re.compile(r"^[A-Z][A-Za-z0-9ÄÖÜ]*(?:[-/ ][A-Za-z0-9ÄÖÜ]+)*$")
GROESSE_MAX = 25_000          # Regel 9: höchstens 25 KB (wie überall im Register in 1.000 Byte gezählt)
ZEILE_MAX = 400               # Regel 9: eine Zeile in §2 höchstens 400 sichtbare Zeichen
JETZT_MAX = 1_500             # Regel 9: je Seite ein Jetzt-Stand von höchstens 1.500 Zeichen
OFFEN_JE_RICHTUNG = 3         # Plan H4: nur Planungsgrenze, kein Fehler
INDEX_ANFANG = "<!-- ANFRAGEN-INDEX:ANFANG -->"
INDEX_ENDE = "<!-- ANFRAGEN-INDEX:ENDE -->"
INDEX_KOPF = ("| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |\n"
              "|---|---|---|---|---|")
INDEX_INHALT = 30             # Zeichen je Zelle der Übersicht; Einzelheiten in der Datei (Regel 9: 25 KB)
INDEX_STAND = 30
UMZUG_ABSCHNITT = "## Stand vor dem Umzug"
UMZUG_LINK = re.compile(r"\[§2 bis zum Umzug @[0-9a-f]{7,40}\]\(https://github\.com/fuxinger/Albumist-Research/blob/"
                        r"([0-9a-f]{40})/GEMEINSAM\.md[^)]*\)")
UMBENANNT = {"FF1 / Z190": "FF1", "FF2 Karte": "FF2", "Master-Übergabe": "A123-MASTER"}  # alte §2-ID → Datei-ID
RAHMEN_ANFANG = "<!-- A128-RAHMEN:ANFANG -->"
RAHMEN_ENDE = "<!-- A128-RAHMEN:ENDE -->"
CLAUDE_MD_URL = "https://raw.githubusercontent.com/fuxinger/albumist-ios/main/docs/CHATGPT.md"


@dataclass
class Anfrage:
    pfad: str                  # relativ zur Wurzel, z. B. anfragen/offen/A128-r2.md
    titel: str = ""
    felder: dict = field(default_factory=dict)
    fehler: list = field(default_factory=list)
    alt_stand: str | None = None   # Abschnitt „Stand vor dem Umzug“ (nur umgezogene Anfragen)

    @property
    def umgezogen(self) -> bool:
        return self.alt_stand is not None

    @property
    def id(self) -> str:
        return self.felder.get("ID", "")

    @property
    def stand(self) -> str:
        return self.felder.get("Stand", "").split(" ", 1)[0].rstrip(":,;")

    @property
    def von_an(self) -> tuple[str, str]:
        teil = self.felder.get("Von → an", "").split(";", 1)[0]
        if "→" not in teil:
            return "", ""
        von, an = (s.strip() for s in teil.split("→", 1))
        return von, an


def lies(pfad: str) -> str:
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def schreib(pfad: str, text: str) -> None:
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


def sichtbar(text: str) -> int:
    """Zeichen ohne Link-Ziele, wie Regel 9 zählt."""
    return len(re.sub(r"\]\([^)]*\)", "]", text))


def dateiname_fuer(anfrage_id: str) -> str:
    return re.sub(r"[/ ]", "-", anfrage_id) + ".md"


def lies_anfrage(wurzel: str, pfad: str) -> Anfrage:
    a = Anfrage(pfad=pfad)
    try:
        text = lies(os.path.join(wurzel, pfad))
    except OSError as e:
        a.fehler.append(f"nicht lesbar: {e}")
        return a
    zeilen = text.splitlines()
    if UMZUG_ABSCHNITT in zeilen:
        rest = zeilen[zeilen.index(UMZUG_ABSCHNITT) + 1:]
        ende = next((i for i, z in enumerate(rest) if z.startswith("## ")), len(rest))
        a.alt_stand = "\n".join(rest[:ende]).strip()
    if zeilen and zeilen[0].startswith("# "):
        a.titel = zeilen[0][2:].strip()
    else:
        a.fehler.append("erste Zeile ist kein Titel („# ID: …“)")
    m = re.search(r"^```text\n(.*?)\n```", text, flags=re.S | re.M)
    if not m:
        a.fehler.append("Kopf fehlt (Block ```text … ``` mit den Feldern aus AGENTS.md)")
        return a
    for zeile in m.group(1).splitlines():
        if not zeile.strip():
            continue
        if ":" not in zeile:
            a.fehler.append(f"Kopfzeile ohne „Feld: Wert“: {zeile[:60]}")
            continue
        schluessel, wert = (s.strip() for s in zeile.split(":", 1))
        if schluessel in a.felder:
            a.fehler.append(f"Feld doppelt: {schluessel}")
        a.felder[schluessel] = wert
    for f in FELDER:
        if not a.felder.get(f):
            a.fehler.append(f"Feld fehlt oder leer: {f}")
    if a.id and not ID_MUSTER.match(a.id):
        a.fehler.append(f"ID ungültig: {a.id}")
    klasse = a.felder.get("Klasse", "").split(" ", 1)[0]
    if klasse and klasse not in ("A", "B") and not (a.umgezogen and klasse == "—"):
        a.fehler.append(f"Klasse muss A oder B sein: {a.felder['Klasse']}")
    if a.felder.get("Stand") and a.stand not in STAENDE:
        a.fehler.append(f"Stand ungültig: {a.stand} (erlaubt: {', '.join(STAENDE)})")
    von, an = a.von_an
    seiten = SEITEN + (ALTE_SEITEN if a.umgezogen else ())
    if a.felder.get("Von → an") and (von not in seiten or an not in seiten):
        a.fehler.append(f"„Von → an“ ungültig: {a.felder['Von → an']} (Seiten: {', '.join(SEITEN)})")
    if a.id and os.path.basename(pfad) != dateiname_fuer(a.id):
        a.fehler.append(f"Dateiname passt nicht zur ID: erwartet {dateiname_fuer(a.id)}")
    if a.titel and a.id and not a.titel.startswith(a.id + ":"):
        a.fehler.append(f"Titel beginnt nicht mit „{a.id}:“")
    return a


def alle_anfragen(wurzel: str) -> list[Anfrage]:
    ergebnis = []
    for ordner in ("offen", "erledigt"):
        voll = os.path.join(wurzel, "anfragen", ordner)
        if not os.path.isdir(voll):
            continue
        for name in sorted(os.listdir(voll)):
            if name.endswith(".md"):
                ergebnis.append(lies_anfrage(wurzel, f"anfragen/{ordner}/{name}"))
    return ergebnis


def kuerze(text: str, laenge: int) -> str:
    text = " ".join(text.replace("|", "/").split())
    return text if len(text) <= laenge else text[: laenge - 1].rstrip() + "…"


def index_text(anfragen: list[Anfrage]) -> str:
    zeilen = [INDEX_KOPF]
    offen = [a for a in anfragen if a.pfad.startswith("anfragen/offen/")]
    for a in sorted(offen, key=lambda x: x.pfad):
        von, an = a.von_an
        titel = a.titel.split(":", 1)[1].strip() if ":" in a.titel else a.titel
        stand = kuerze(a.felder.get("Stand", "?"), INDEX_STAND)
        inhalt = kuerze(titel, INDEX_INHALT)
        zeilen.append(f"| {a.id or '?'} | {von} → {an} | {inhalt} | {stand} | [Datei]({a.pfad}) |")
    if not offen:
        zeilen.append("| — | — | keine offenen Anfragen | — | — |")
    return "\n".join(zeilen)


def ersetze_index(gemeinsam: str, neu: str) -> str | None:
    a = gemeinsam.find(INDEX_ANFANG)
    b = gemeinsam.find(INDEX_ENDE)
    if a < 0 or b < a or gemeinsam.count(INDEX_ANFANG) != 1 or gemeinsam.count(INDEX_ENDE) != 1:
        return None
    return gemeinsam[: a + len(INDEX_ANFANG)] + "\n" + neu + "\n" + gemeinsam[b:]


def abschnitt(text: str, anfang: str, ende_muster: str) -> str:
    a = text.find(anfang)
    if a < 0:
        return ""
    m = re.compile(ende_muster, re.M).search(text, a + len(anfang))
    return text[a: m.start() if m else len(text)]


def stand_wort(stand: str) -> str:
    return stand.lstrip("*").split(" ", 1)[0].rstrip(":,;*")


def zeilen_2(text: str) -> list[list[str]]:
    """Datenzeilen der alten §2-Tabelle, gelesen wie beim Umzug (Spalten: ID, Von → an, Inhalt, Stand, Verweis)."""
    ergebnis = []
    for zeile in abschnitt(text, "\n## 2 ", r"^## 3 ").splitlines():
        if zeile.startswith("| ") and not zeile.startswith("| ID") and not zeile.startswith("|---"):
            ergebnis.append([x.strip() for x in zeile.strip().strip("|").split(" | ")])
    return ergebnis


def basis_aus_git(wurzel: str, sha: str) -> str:
    r = subprocess.run(["git", "-C", wurzel, "show", f"{sha}:GEMEINSAM.md"], capture_output=True, text=True)
    if r.returncode != 0:
        letzte = (r.stderr or "").strip().splitlines()
        raise RuntimeError(letzte[-1] if letzte else f"git show Exit {r.returncode}")
    return r.stdout


def pruefe_umzug(gemeinsam: str, anfragen: list[Anfrage], lade_basis) -> list[str]:
    """Jede bis zum Umzug nicht abgeschlossene §2-Zeile der Basis existiert als Datei (offen/ oder erledigt/)."""
    m = UMZUG_LINK.search(abschnitt(gemeinsam, "\n## 2 ", r"^## 3 "))
    if not m:
        return ["Archiv-Link „§2 bis zum Umzug @…“ fehlt in §2; ohne ihn ist der Umzug nicht prüfbar"]
    sha = m.group(1)
    try:
        basis = lade_basis(sha)
    except Exception as e:  # fail-closed: ohne Basis kein Grün
        return [f"Basis des Umzugs @{sha[:7]} nicht lesbar ({e}); der Ablauf holt mit fetch-depth 0, lokal: git fetch"]
    zeilen = zeilen_2(basis)
    if not zeilen:
        return [f"Basis des Umzugs @{sha[:7]}: keine Zeilen in §2"]
    fehler = []
    nach_id = {a.id: a for a in anfragen if a.id}
    for c in zeilen:
        if len(c) < 4:
            fehler.append(f"Basis @{sha[:7]}: §2-Zeile ohne Stand: {c[0][:40]}")
            continue
        alt_id, richtung, stand = c[0], c[1], c[3]
        if stand_wort(stand) in ABGESCHLOSSEN:
            continue
        a = nach_id.get(UMBENANNT.get(alt_id, alt_id))
        if a is None:
            fehler.append(f"Anfrage {alt_id} (Basis @{sha[:7]}: {stand_wort(stand)}) fehlt als Datei unter anfragen/")
            continue
        if "→" in richtung:
            soll = " → ".join(x.strip() for x in richtung.split("→", 1))
            if " → ".join(a.von_an) != soll:
                fehler.append(f"{a.pfad}: „Von → an“ ist {' → '.join(a.von_an)}, in der Basis {soll}")
        if a.alt_stand is None:
            fehler.append(f"{a.pfad}: Abschnitt „{UMZUG_ABSCHNITT[3:]}“ fehlt (Basis @{sha[:7]})")
        elif a.alt_stand != stand:
            fehler.append(f"{a.pfad}: „{UMZUG_ABSCHNITT[3:]}“ weicht vom Wortlaut der Basis @{sha[:7]} ab")
    return fehler


def tausender(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def rahmen_normal(text: str) -> str | None:
    a = text.find(RAHMEN_ANFANG)
    b = text.find(RAHMEN_ENDE)
    if a < 0 or b < a:
        return None
    zeilen = [re.sub(r"^\s*>?\s?", "", z) for z in text[a + len(RAHMEN_ANFANG): b].splitlines()]
    return " ".join(" ".join(zeilen).split())


def lade_claude_md(quelle: str) -> str:
    if re.match(r"^https?://", quelle):
        with urllib.request.urlopen(quelle, timeout=20) as antwort:  # öffentliche Datei, nur lesen
            return antwort.read().decode("utf-8")
    return lies(quelle)


def pruefe(wurzel: str, claude_md: str | None, lade_basis=None) -> tuple[list[str], list[str]]:
    fehler: list[str] = []
    hinweise: list[str] = []
    gpfad = os.path.join(wurzel, "GEMEINSAM.md")
    gemeinsam = lies(gpfad)
    groesse = len(gemeinsam.encode("utf-8"))
    if groesse > GROESSE_MAX:
        fehler.append(f"GEMEINSAM.md hat {tausender(groesse)} Byte, höchstens {tausender(GROESSE_MAX)} (Regel 9)")

    teil2 = abschnitt(gemeinsam, "\n## 2 ", r"^## 3 ")
    if not teil2:
        fehler.append("Abschnitt „## 2“ fehlt in GEMEINSAM.md")
    for zeile in teil2.splitlines():
        if zeile.startswith("| ") and sichtbar(zeile) > ZEILE_MAX:
            fehler.append(f"Zeile in §2 hat {sichtbar(zeile)} Zeichen, höchstens {ZEILE_MAX}: {zeile[:50]}…")

    a3 = abschnitt(gemeinsam, "\n### 3a ", r"^### 3b ")
    if a3:
        j = a3.find("**Jetzt:**")
        k = a3.find("- Früherer Verlauf")
        jetzt = a3[j: k if k > j else len(a3)] if j >= 0 else a3
        if sichtbar(jetzt) > JETZT_MAX:
            fehler.append(f"3a „Jetzt“ hat {sichtbar(jetzt)} Zeichen, höchstens {JETZT_MAX} (Regel 9)")
    b3 = abschnitt(gemeinsam, "\n### 3b ", r"^## 4 ")
    if b3:
        b3_text = b3.split("\n", 2)[-1]
        if sichtbar(b3_text) > JETZT_MAX:
            fehler.append(f"3b hat {sichtbar(b3_text)} Zeichen, höchstens {JETZT_MAX} (Regel 9)")

    anfragen = alle_anfragen(wurzel)
    gesehen: dict[str, str] = {}
    offen_je_richtung: dict[tuple[str, str], int] = {}
    for a in anfragen:
        for f in a.fehler:
            fehler.append(f"{a.pfad}: {f}")
        if a.id:
            if a.id in gesehen:
                fehler.append(f"ID doppelt: {a.id} in {gesehen[a.id]} und {a.pfad}")
            gesehen[a.id] = a.pfad
        im_offen = a.pfad.startswith("anfragen/offen/")
        if a.stand in ABGESCHLOSSEN and im_offen:
            fehler.append(f"{a.pfad}: Stand {a.stand}, gehört nach anfragen/erledigt/ (im selben Commit verschieben)")
        if a.stand and a.stand not in ABGESCHLOSSEN and not im_offen:
            fehler.append(f"{a.pfad}: Stand {a.stand} in anfragen/erledigt/, gehört nach anfragen/offen/")
        if im_offen and a.stand == "OFFEN":
            offen_je_richtung[a.von_an] = offen_je_richtung.get(a.von_an, 0) + 1
    for (von, an), n in sorted(offen_je_richtung.items()):
        if n > OFFEN_JE_RICHTUNG:
            hinweise.append(f"{n} Anfragen {von} → {an} mit Stand OFFEN, geplant höchstens {OFFEN_JE_RICHTUNG}")

    fehler.extend(pruefe_umzug(gemeinsam, anfragen, lade_basis or (lambda sha: basis_aus_git(wurzel, sha))))

    neu = ersetze_index(gemeinsam, index_text(anfragen))
    if neu is None:
        fehler.append(f"Übersicht fehlt: genau ein {INDEX_ANFANG} und ein {INDEX_ENDE} in GEMEINSAM.md §2")
    elif neu != gemeinsam:
        fehler.append("Übersicht in §2 ist veraltet: python3 .github/scripts/register.py index")

    agents = os.path.join(wurzel, "AGENTS.md")
    rahmen_agents = rahmen_normal(lies(agents)) if os.path.exists(agents) else None
    if rahmen_agents is None:
        fehler.append(f"AGENTS.md fehlt oder hat keinen Rahmen zwischen {RAHMEN_ANFANG} und {RAHMEN_ENDE}")
    elif claude_md is None:
        hinweise.append("Rahmen nicht mit docs/CHATGPT.md im App-Repo verglichen (ohne Netz)")
    else:
        try:
            rahmen_claude = rahmen_normal(lade_claude_md(claude_md))
        except Exception as e:  # Netzfehler: melden, aber nicht als Verstoß werten
            hinweise.append(f"docs/CHATGPT.md im App-Repo nicht lesbar ({type(e).__name__}), Rahmen nicht verglichen")
        else:
            if rahmen_claude is None:
                fehler.append("docs/CHATGPT.md im App-Repo hat keinen Rahmen zwischen den Markierungen")
            elif rahmen_claude != rahmen_agents:
                fehler.append("Rahmen in AGENTS.md und docs/CHATGPT.md (App-Repo) verschieden (SHA-256 "
                              f"{hashlib.sha256(rahmen_agents.encode()).hexdigest()[:12]} gegen "
                              f"{hashlib.sha256(rahmen_claude.encode()).hexdigest()[:12]})")
    return fehler, hinweise


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("befehl", choices=("index", "pruefen"))
    p.add_argument("--repo", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    p.add_argument("--claude-md", default=CLAUDE_MD_URL)
    p.add_argument("--ohne-netz", action="store_true")
    args = p.parse_args(argv)
    if args.befehl == "index":
        gpfad = os.path.join(args.repo, "GEMEINSAM.md")
        alt = lies(gpfad)
        neu = ersetze_index(alt, index_text(alle_anfragen(args.repo)))
        if neu is None:
            print(f"FEHLER: Markierungen {INDEX_ANFANG} / {INDEX_ENDE} fehlen in GEMEINSAM.md")
            return 1
        if neu != alt:
            schreib(gpfad, neu)
            print("Übersicht in GEMEINSAM.md §2 neu erzeugt")
        else:
            print("Übersicht unverändert")
        return 0
    fehler, hinweise = pruefe(args.repo, None if args.ohne_netz else args.claude_md)
    for h in hinweise:
        print(f"HINWEIS: {h}")
    for f in fehler:
        print(f"FEHLER: {f}")
    print(f"Register-Prüfung: {len(fehler)} Fehler, {len(hinweise)} Hinweise (kein Tor)")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
