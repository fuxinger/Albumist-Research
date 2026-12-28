"""Korpus und Erwartungswerte prüfen, kein OCR-Klassifikator."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

HIDE = {'Karte','IBAN','Ausweis','Fahrerlaubnis','MRZ','PIN','Router',
        'Wiederherstellung','Rezept','Befund'}
OPEN = {'Bordkarte','Kennzeichen','Eintritt'}
CONTROL = {'Speisekarte','Fahrplan','Wegweiser','Museum','Laden','Preise'}
LANG = {'de','en','fr','es','it','tr','ja'}
CARDS = {'4000056655665556','4242424242424242','5200828282828210',
         '5555555555554444','378282246310005'}
LENGTHS = dict(DE=22, AT=20, FR=27, ES=24, IT=27, GB=22, NL=18, BE=16, CH=21, TR=26)


def check(folder, negative):
    texts=set()
    counts=Counter()
    languages={'zeigen':set(), 'verbergen':set()}
    cards=set()
    ibans=set()
    kinds=set()
    for i in range(1,81):
        key=f'K{i:02}'
        row=json.loads((folder/(key+'.json')).read_text(encoding='utf-8'))
        kind=row['art']
        text=row['ocr']
        if key!=row['id'] or not text.strip() or text in texts:
            raise ValueError(key+' Text/ID')
        if kind not in HIDE|OPEN|CONTROL:
            raise ValueError(key+' Kategorie')
        expected='verbergen' if kind in HIDE else 'zeigen'
        basis='E30-41' if kind in HIDE else 'Empfehlung' if kind in OPEN else 'Kontrolle'
        if negative and i==14:
            row['soll']='zeigen'
        if row['soll']!=expected or row['basis']!=basis:
            raise ValueError(key+' Sichtbarkeit oder Regelstatus')
        if kind=='Karte':
            number=text.splitlines()[-1].replace('O','0').replace(' ','')
            if number not in CARDS:
                raise ValueError(key+' unbekannte Testkarte')
            cards.add(number)
        if kind=='IBAN':
            code=re.search(r'[A-Z]{2}00[A-Z0-9 ]+',text)
            if not code:
                raise ValueError(key+' Prüfziffern müssen 00 sein')
            value=code[0].replace(' ','')
            if len(value)!=LENGTHS.get(value[:2]):
                raise ValueError(key+' Länge')
            ibans.add(value[:2])
        counts[expected]+=1
        kinds.add(kind)
        texts.add(text)
        languages[expected].add(row['sprache'])
    if counts!={'zeigen':30,'verbergen':50} or any(v!=LANG for v in languages.values()):
        raise ValueError('Verteilung')
    if cards!=CARDS or ibans!=set(LENGTHS) or kinds!=HIDE|OPEN|CONTROL:
        raise ValueError('Abdeckung')
    print('80 Texte, 50 verbergen, 30 zeigen, je 7 Sprachen OK')


if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--negativ']
    check(Path(args[0]) if args else Path(__file__).parent, '--negativ' in sys.argv)
