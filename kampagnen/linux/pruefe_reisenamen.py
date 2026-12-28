"""Formprüfung und exakter Vergleich mit der Zwei-Orte-Regel, Python 3."""
import json
from pathlib import Path
import sys
import unicodedata

short = {'Freiburg im Breisgau':'Freiburg', 'Washington DC':'D.C.'}
de = {'Kobe':'Kōbe','Tokyo':'Tokio','Kyoto':'Kyōto','Strasbourg':'Straßburg',
      'Nice':'Nizza'}
en = {'Köln':'Cologne','München':'Munich'}


def predict(stops, lang):
    order = sorted(range(len(stops)),key=lambda i:-stops[i]['fotos'])
    if 3*stops[order[0]]['fotos'] >= 2*sum(x['fotos'] for x in stops):
        order=order[:1]
    names=[stops[i]['ort'] for i in sorted(order[:2])]
    translated=[lang.get(n,short.get(n,n)) for n in names]
    title=' & '.join(translated)
    if len(title)>24:
        top=stops[order[0]]['ort']
        return lang.get(top,short.get(top,top))
    return title


def check(rows):
    if [r['id'] for r in rows] != [cc+f'{i:02}' for cc in ('DE','US','FR','JP') for i in range(1,11)]:
        raise ValueError('Länder oder Anzahl')
    miss=[]
    for r in rows:
        stops=r['orte']
        if not stops or any(type(x['fotos'])!=int or x['fotos']<=0 for x in stops):
            raise ValueError(r['id']+' Zähler')
        for k in ('de','en'):
            title=r[k]
            if not title.strip() or len(unicodedata.normalize('NFC', title))>24:
                raise ValueError(r['id']+' Länge '+k)
        if [r['de'],r['en']] != [predict(stops,lang) for lang in (de,en)]:
            miss.append(r['id'])
    print(f'40 Reisen, 80 Titel OK. Beide Sprachen exakt: {40-len(miss)}/40. Abweichungen:', *miss)


if __name__=='__main__':
    source = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('reisenamen-v1.json')
    check(json.loads(source.read_text(encoding='utf-8')))
