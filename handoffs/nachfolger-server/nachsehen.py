"""Nur nachsehen, nichts ändern: für Fuchs in Oracles Cloud Shell (Claude, 2.1.2027).

Fragt Oracle ausschließlich mit Lesebefehlen und einer Platzanfrage, die nichts bucht. Zeigt Größen und Zustände in Worten, nie
Kennungen, Namen oder Adressen. Klappt eine Frage nicht, steht dort der Grund, und die übrigen laufen weiter."""
import json
import os
import re
import subprocess

A1, A2 = 'VM.Standard.A1.Flex', 'VM.Standard.A2.Flex'
LESEN = ('list', 'get', 'compute compute-capacity-report create')     # etwas anderes führt dieses Programm nicht aus


class Nein(Exception):
    pass


def oci(befehl, *rest):
    if not befehl.endswith(LESEN):
        raise Nein('nicht erlaubt')
    p = subprocess.run(['oci', '--output', 'json', *befehl.split(), *rest], capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL)
    if p.returncode:
        art = re.search(r'"code": "(\w+)"', p.stderr) or re.search(r'"status": (\d+)', p.stderr)
        raise Nein(art.group(1) if art else 'Fehler %d' % p.returncode)
    return json.loads(p.stdout)['data'] if p.stdout.strip() else []


def frage(was, f):
    try:
        f()
    except Nein as e:
        print('  ', was, 'ging nicht:', e)
    except Exception as e:
        print('  ', was, 'ging nicht:', type(e).__name__)


def main():
    konto = os.environ.get('OCI_TENANCY') or os.environ.get('OCI_CLI_TENANCY')
    if not konto:
        text = open(os.environ.get('OCI_CLI_CONFIG_FILE', '/etc/oci/config')).read()
        konto = re.search(r'ocid1\.tenancy\.\S+', text).group(0)
    orte = sorted(d['name'] for d in oci('iam availability-domain list', '--compartment-id', konto))
    fach = [konto] + [c['id'] for c in oci('iam compartment list', '--compartment-id', konto, '--compartment-id-in-subtree', 'true', '--all')
                      if c['lifecycle-state'] == 'ACTIVE']
    alle = lambda befehl, **k: [x for c in fach for x in oci(befehl, '--compartment-id', c, '--all', *k.get('mit', ()))]
    rechner = []

    def server():
        print('1. Server')
        for m in alle('compute instance list'):
            if m['lifecycle-state'] == 'TERMINATED':
                continue
            rechner.append(m)
            c, o = m['shape-config'], m.get('launch-options') or {}
            print('   %s, %g Kerne (OCPU), %g GB, %s, Ort %d, Netz %s' % (m['shape'], c['ocpus'], c['memory-in-gbs'], m['lifecycle-state'],
                  orte.index(m['availability-domain']) + 1, o.get('network-type', 'unbekannt')))

    def platten():
        print('2. Platten')
        for ort in orte:
            for v in alle('bv boot-volume list', mit=('--availability-domain', ort)):
                if v['lifecycle-state'] != 'TERMINATED':
                    print('   Startplatte %s GB, Leistung %s, %s, Ort %d, seit %s' % (v['size-in-gbs'], v.get('vpus-per-gb'), v['lifecycle-state'],
                          orte.index(ort) + 1, v['time-created'][:10]))
        for v in alle('bv volume list'):
            if v['lifecycle-state'] != 'TERMINATED':
                print('   weitere Platte %s GB, %s' % (v['size-in-gbs'], v['lifecycle-state']))

    def kopien():
        print('3. Sicherungen')
        for b in alle('bv boot-volume-backup list') + alle('bv backup list'):
            if b['lifecycle-state'] != 'TERMINATED':
                print('   %s GB, davon eigen %s GB, %s, vom %s' % (b['size-in-gbs'], b.get('unique-size-in-gbs'), b['lifecycle-state'], b['time-created'][:10]))

    def grenzen():
        print('4. Kostenlose Größe (A1): belegt und frei')
        for i, ort in enumerate(orte, 1):
            w = [oci('limits resource-availability get', '--compartment-id', konto, '--service-name', 'compute', '--limit-name', n,
                     '--availability-domain', ort) for n in ('standard-a1-core-count', 'standard-a1-memory-count')]
            print('   Ort %d: Kerne %s belegt, %s frei; Speicher %s belegt, %s frei' % (i, w[0]['used'], w[0]['available'], w[1]['used'], w[1]['available']))

    def platz():
        print('5. Ist gerade ein Platz frei (2 Kerne, 12 GB)?')
        was = json.dumps([{'instanceShape': A1, 'instanceShapeConfig': {'ocpus': 2, 'memoryInGBs': 12}}])
        for i, ort in enumerate(orte, 1):
            try:
                a = oci('compute compute-capacity-report create', '--compartment-id', konto, '--availability-domain', ort, '--shape-availabilities', was)
                print('   Ort %d: %s' % (i, ', '.join(s['availability-status'] for s in a['shape-availabilities'])))
            except Nein as e:
                print('   Ort %d ging nicht: %s' % (i, e))

    def abbild():
        print('6. Verträgt sich das System mit der kleinen Größe?')
        for m in rechner:
            if m['shape'] == A2:
                formen = {s['shape'] for s in oci('compute shape list', '--compartment-id', m['compartment-id'], '--availability-domain',
                                                  m['availability-domain'], '--image-id', m['image-id'], '--all')}
                print('   ', 'ja' if A1 in formen else 'nein, erlaubt sind %d andere' % len(formen))

    for was, f in (('Server', server), ('Platten', platten), ('Sicherungen', kopien), ('Grenzen', grenzen), ('Platz', platz), ('System', abbild)):
        frage(was, f)
    print('Fertig. Es wurde nichts geändert.')


if __name__ == '__main__':
    main()
