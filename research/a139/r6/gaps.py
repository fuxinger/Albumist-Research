"""Git-only A139 inventory. Optional local recount of five pinned A140 CSV files."""
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
import re

PINS = {
    'oi.md': '37164fbd97e75d513001df90f940c0ef2fed1c33',
    'food.md': '3b232e8706c40a8d5033fd5d59982833726c8022',
    'oi.py': '53b10e3d88c1a8f292ca832dc224bfc6366a1063',
    'taxonomy.swift': '702a01dca893fc8423cbf995144b836146186968',
    'commons.json': '08dda9d50296effc42b207097ac32ef3e36e4578c075b4009ec5a35fbb533d10',
}
LABELS = ('home.renovation', 'food.dish', 'work.construction')


def read(root, name):
    raw = (root/name).read_bytes()
    digest = (hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
              if len(PINS[name])==40 else hashlib.sha256(raw).hexdigest())
    if digest != PINS[name]:
        raise ValueError('pin mismatch: '+name)
    return raw.decode()


def bounds(parts, proxy_counts, minimum):
    # A file may carry both licences. The maximum is generous even before grouping.
    lo, hi = max(parts), sum(parts)
    ceiling = hi + sum(proxy_counts.values())
    return dict(commons_min_distinct=lo, commons_max_distinct=hi,
                proxy_counts=proxy_counts, optimistic_ceiling=ceiling,
                missing_even_at_ceiling=max(0, minimum-ceiling),
                direct_raw_gap=max(0,minimum-hi), qualified_groups=None)


def recount(folder, pins, people, words):
    for name, digest in pins.items():
        with (folder/name).open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest() != digest:
                raise ValueError('OI SHA mismatch: '+name)
    with (folder/'oidv7-class-descriptions.csv').open(encoding='utf-8-sig',newline='') as stream:
        classes = {mid:name.casefold() for mid,name in csv.reader(stream)}
    people = {n.casefold() for n in people}
    if not people <= set(classes.values()):
        raise ValueError('incomplete person categories')
    wanted = {w.replace('_',' ') for w in words} | {'food'}
    mapped = {mid:name for mid,name in classes.items() if name in wanted}
    result = {'unmapped':sorted(wanted-set(mapped.values()))}
    totals = set()
    for split, short in [('validation','val'),('test','test')]:
        with (folder/f'{split}-annotations-bbox.csv').open(encoding='utf-8-sig',newline='') as f:
            excluded = {r['ImageID'] for r in csv.DictReader(f) if classes.get(r['LabelName']) in people}
        hits = {name:set() for name in mapped.values()}
        with (folder/f'oidv7-{short}-annotations-human-imagelabels.csv').open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                name = mapped.get(row['LabelName'])
                if name and float(row['Confidence'])==1 and row['ImageID'] not in excluded:
                    hits[name].add(row['ImageID'])
        broad = hits.pop('food',None)
        chosen = set().union(*hits.values())
        if chosen & totals:
            raise ValueError('dish ImageID in both splits')
        totals.update(chosen)
        result[split] = dict(by_name={n:len(v) for n,v in sorted(hits.items())},
                             unique=len(chosen), also_food=None if broad is None else len(chosen & broad),
                             outside_food=None if broad is None else len(chosen-broad))
    result['unique_candidates'] = len(totals)
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('inputs',type=Path)
    parser.add_argument('--oi-dir',type=Path)
    args=parser.parse_args()
    data={name:read(args.inputs,name) for name in PINS}
    contract=json.loads(Path(__file__).with_name('contract.json').read_text())
    if contract['taxonomy_blob']!=PINS['taxonomy.swift']:
        raise ValueError('taxonomy mismatch')
    minimum=sum(contract['counts'][key] for key in
                ('development_positive_per_label_min','test_positive_per_label_min'))
    raw=json.loads(data['commons.json'])['commons']
    old=data['oi.md']
    out=dict(schema='a139-gaps/1',minimum=minimum,labels={},dish_recount=None)
    for label in LABELS:
        line,=[s for s in data['taxonomy.swift'].splitlines() if 'c("'+label+'"' in s]
        words=json.loads(line[line.index('['):line.rindex(']')+1])
        if label=='food.dish':
            row,=[s for s in data['food.md'].splitlines() if s.startswith('| food.dish |')]
            fields=[x.strip() for x in row.split('|')]
            parts=[int(v)-int(q) for v,q in zip(fields[4:6],fields[6].split('/'),strict=True)]
            proxies={}
        else:
            q=raw[label]
            parts=[q[k]['count']-q[k+'_q5']['count'] for k in ('cc0','by')]
            row,=[s for s in old.splitlines() if s.startswith('- `'+label+'`:')]
            proxies={n:int(v)+int(t) for n,v,t in re.findall(r'([A-Za-z]+) \d+/(\d+) \+ \d+/(\d+)',row)}
            if len(proxies)!=2:
                raise ValueError('proxy data incomplete')
        out['labels'][label]=dict(terms=words,**bounds(parts,proxies,minimum))
    if args.oi_dir:
        # Only parse literal constants from the reviewed A140 file. No network calls.
        constants={n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(data['oi.py']).body
                   if isinstance(n,ast.Assign) and n.targets[0].id in ('PINS','PEOPLE')}
        out['dish_recount']=recount(args.oi_dir,constants['PINS'],constants['PEOPLE'],
                                   out['labels']['food.dish']['terms'])
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
