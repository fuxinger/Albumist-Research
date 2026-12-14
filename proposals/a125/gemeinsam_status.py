#!/usr/bin/env python3
"""GEMEINSAM-Status: Vorschlag A125 (Claude, 14.12.2026), nicht aktiv.

Liest GEMEINSAM.md und die Git-Historie, ohne KI, ohne Netz und ohne Schreibzugriff:
- Anfragen aus Abschnitt 2 mit Stand, Empfänger und Alter,
- letzter Commit je Seite (Herzschlag: Claude-Commits tragen die Adresse noreply@anthropic.com),
- Schleifenverdacht (viele wechselnde GEMEINSAM-Commits in kurzer Zeit),
- Weck-Kandidaten: OFFEN an Claude oder ChatGPT, älter als --wecken-nach Minuten,
- Weck-Entscheid je Seite mit Abstand, Tageslimit und Stopp bei Schleifenverdacht (Zustand als JSON).
Ausgabe: Markdown auf stdout, auf Wunsch JSON (--json DATEI). Nur Python-Standardbibliothek.
Aufruf im Repo-Wurzelordner: python3 -I gemeinsam_status.py [--json status.json] [--wecken-nach 15]
"""
import argparse
import json
import re
import subprocess
import time

DATEI = 'GEMEINSAM.md'
CLAUDE_MAIL = 'noreply@anthropic.com'


def git(*args):
    return subprocess.run(['git', *args], check=True, capture_output=True, text=True).stdout


def abschnitt2(text):
    m = re.search(r'^## 2 [^\n]*\n(.*?)(?=^## )', text, re.S | re.M)
    if not m:
        raise SystemExit('Abschnitt 2 nicht gefunden')
    zeilen = []
    for zeile in m.group(1).splitlines():
        if not zeile.startswith('| ') or zeile.startswith('| ID ') or zeile.startswith('|---'):
            continue
        zellen = [z.strip() for z in zeile.strip().strip('|').split(' | ')]
        if len(zellen) >= 4:
            zeilen.append(zellen)
    return zeilen


def empfaenger(von_an):
    ziel = von_an.split('→', 1)[1] if '→' in von_an else von_an
    if 'Claude' in ziel:
        return 'claude'
    if 'ChatGPT' in ziel:
        return 'chatgpt'
    return 'fuchs'


def stand_art(stand):
    if re.match(r'\s*OFFEN\b', stand):
        return 'offen'
    if re.search(r'\bIN ARBEIT\b', stand):
        return 'in_arbeit'
    if re.match(r'\s*(ERLEDIGT|ÜBERNOMMEN|WIDERSPRUCH)\b', stand):
        return stand.split()[0].strip(':;,').lower()
    if re.search(r'offen bei Fuchs|Produktfrage an Fuchs|wartet auf sein Wort', stand, re.I):
        return 'bei_fuchs'
    return 'sonstiges'


def seit(anfrage_id):
    """Zeit des ältesten Commits, der die Zeile dieser Anfrage hinzufügte (Unix-Sekunden) oder None."""
    aus = git('log', '--format=%ct', '-S', f'| {anfrage_id} |', '--', DATEI).split()
    return int(aus[-1]) if aus else None


def herzschlag(n=300):
    letzte = {}
    for zeile in git('log', f'-{n}', '--format=%ct|%ae').splitlines():
        ct, mail = zeile.split('|', 1)
        seite = 'claude' if mail == CLAUDE_MAIL else 'andere'
        letzte.setdefault(seite, int(ct))
        if len(letzte) == 2:
            break
    return letzte


def schleifenverdacht(jetzt, fenster_min=30, mindestens=6):
    commits = []
    for zeile in git('log', '-40', '--format=%ct|%ae', '--', DATEI).splitlines():
        ct, mail = zeile.split('|', 1)
        if jetzt - int(ct) <= fenster_min * 60:
            commits.append('claude' if mail == CLAUDE_MAIL else 'andere')
    wechsel = sum(1 for a, b in zip(commits, commits[1:]) if a != b)
    return len(commits) >= mindestens and wechsel >= 4, len(commits), wechsel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--wecken-nach', type=int, default=15, help='Minuten, ab denen OFFEN als Weck-Kandidat gilt')
    ap.add_argument('--zustand', help='bisheriger Weck-Zustand als JSON-Datei (aus dem Status-Kommentar)')
    ap.add_argument('--abstand', type=int, default=30, help='Minuten zwischen zwei Weckungen derselben Seite')
    ap.add_argument('--tageslimit', type=int, default=12, help='höchstens so viele Weckungen je Seite und Tag')
    a = ap.parse_args()
    jetzt = int(time.time())
    text = open(DATEI, encoding='utf-8').read()
    anfragen = []
    for zellen in abschnitt2(text):
        anfrage_id, von_an, _inhalt, stand = zellen[:4]
        t = seit(anfrage_id)
        anfragen.append({
            'id': anfrage_id, 'an': empfaenger(von_an), 'art': stand_art(stand),
            'alter_min': None if t is None else (jetzt - t) // 60,
        })
    wecken = {'claude': [], 'chatgpt': []}
    for r in anfragen:
        if r['art'] == 'offen' and r['an'] in wecken and (r['alter_min'] or 0) >= a.wecken_nach:
            wecken[r['an']].append(r['id'])
    hs = herzschlag()
    verdacht, n_commits, n_wechsel = schleifenverdacht(jetzt)
    try:
        zustand = json.load(open(a.zustand, encoding='utf-8')) if a.zustand else {}
    except (OSError, ValueError):
        zustand = {}
    zustand = zustand if isinstance(zustand, dict) else {}
    heute = time.strftime('%Y-%m-%d', time.gmtime(jetzt))
    neu = {'tag': heute, 'letzte': dict(zustand.get('letzte', {})),
           'anzahl': dict(zustand.get('anzahl', {})) if zustand.get('tag') == heute else {}}
    aktionen = {}
    for seite, ids in wecken.items():
        if not ids:
            aktionen[seite] = 'nichts'
        elif verdacht:
            aktionen[seite] = 'stopp_schleife'
        elif jetzt - int(neu['letzte'].get(seite, 0)) < a.abstand * 60:
            aktionen[seite] = 'warten'
        elif neu['anzahl'].get(seite, 0) >= a.tageslimit:
            aktionen[seite] = 'gedrosselt'
        else:
            aktionen[seite] = 'wecken'
            neu['letzte'][seite] = jetzt
            neu['anzahl'][seite] = neu['anzahl'].get(seite, 0) + 1
    status = {
        'zeit_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(jetzt)),
        'kopf': git('rev-parse', '--short', 'HEAD').strip(),
        'anfragen': anfragen, 'wecken': wecken,
        'herzschlag_min': {k: (jetzt - v) // 60 for k, v in hs.items()},
        'schleifenverdacht': verdacht, 'gemeinsam_commits_30min': n_commits, 'wechsel_30min': n_wechsel,
        'aktionen': aktionen, 'zustand': neu,
    }
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(status, f, ensure_ascii=False, indent=1)
    print(f"GEMEINSAM-Status {status['zeit_utc']} @ {status['kopf']}")
    print('| Anfrage | an | Stand | Alter (min) |\n|---|---|---|---|')
    for r in anfragen:
        print(f"| {r['id']} | {r['an']} | {r['art']} | {r['alter_min']} |")
    print(f"Wecken: Claude {wecken['claude'] or '-'} ({aktionen['claude']}); ChatGPT {wecken['chatgpt'] or '-'} ({aktionen['chatgpt']})")
    print(f"Herzschlag (Minuten seit letztem Commit): {status['herzschlag_min']}")
    print(f"Schleifenverdacht: {verdacht} ({n_commits} GEMEINSAM-Commits, {n_wechsel} Wechsel in 30 Minuten)")


if __name__ == '__main__':
    main()
