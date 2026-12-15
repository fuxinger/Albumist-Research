"""Metadata counts only; no images. Network runs need the existing A140 scope.
Run with directory containing the five SHA-pinned Open Images files from the
A140-ZAEHLUNG report. Commons queries are sequential and return counts only.
"""
import argparse, csv, hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path

MAPPING = {
    'nature.sunset': ('Q166564', ('Sunset',)),
    'misc.architecture': ('Q12271', ('Architecture','Skyscraper','Bridge','Tower','Castle','Fountain')),
    'misc.landmark': ('Q2319498', ('Landmark','Monument','Statue','Ruins')),
    'misc.art': ('Q838948', ('Art','Painting','Museum','Graffiti')),
    'animal.wildlife': ('Q16390140', ('Wildlife','Deer','Fox','Bear','Elephant','Giraffe','Zebra','Lion','Squirrel')),
    'vehicle.motorcycle': ('Q34493', ('Motorcycle',)),
    'work.construction': ('Q360418', ('Construction site','Crane (machine)','Bulldozer','Tractor')),
    'home.renovation': ('Q2144402', ('Renovation','Paintbrush','Toolbox','Power saw','Brick')),
}
# Candidate class names, not asserted to exist or be equivalent. Distinguish exact
# primary semantic class from proxies; the union is only a discovery upper bound.
PINS = {
 'oidv7-class-descriptions.csv':'84a4373a0efb7fd6d93fe19b0e7ceb6c1b855c233d13b9b78a9a33655c9fdce3',
 'oidv7-val-annotations-human-imagelabels.csv':'92ddbdfceb3626e044df5e89100b24f6c22a79c1888a4bddd00a6f231d86d56a',
 'validation-annotations-bbox.csv':'d8bbd59410af14835d7733165a7bb8a3f0213981b22dd5077b0b9f7878991ff2',
 'oidv7-test-annotations-human-imagelabels.csv':'917d3ca8c0a2e09d652fb3148e9264df6117bfcaccf425a60a29b23269487953',
 'test-annotations-bbox.csv':'fe22e579b9453875601576859d14ef3304058165de139c66b725e599202bd7b1'
}
PEOPLE=('Person','Man','Woman','Boy','Girl','Human face')

def query(qid, license, extra=''):
    q=f'haswbstatement:P180={qid} filetype:bitmap haswbstatement:P275={license}'
    return q+(' '+extra if extra else '')

def commons_count(q):
    params=dict(action='query',list='search',srnamespace=6,srinfo='totalhits',srlimit=1,format='json',srsearch=q)
    url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'User-Agent':'Albumist-research/1 metadata-count (no media download)'})
    with urllib.request.urlopen(req,timeout=25) as f:
        v=json.load(f)
    return int(v['query']['searchinfo']['totalhits'])

def commons():
    result={}
    for label,(qid,_) in MAPPING.items():
        row={}
        for name,lic,extra in [('cc0','Q6938433',''),('by','Q20007257',''),('cc0_q5','Q6938433','haswbstatement:P180=Q5'),('by_q5','Q20007257','haswbstatement:P180=Q5'),('cc0_new','Q6938433','creationdate:>=2025-09-01')]:
            q=query(qid,lic,extra)
            try: row[name]={'query':q,'count':commons_count(q)}
            except (OSError,ValueError,KeyError): row[name]={'query':q,'count':None,'status':'UNAVAILABLE'}
            time.sleep(.5)
        result[label]=row
    return result

def verify(path):
    with path.open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
    if h!=PINS[path.name]: raise ValueError('input SHA mismatch: '+path.name)

def counts(directory):
    for name in PINS: verify(directory/name)
    with (directory/'oidv7-class-descriptions.csv').open(newline='',encoding='utf-8-sig') as f:
        names={}
        for mid,name in csv.reader(f): names.setdefault(name,set()).add(mid)
    if any(not names.get(p) for p in PEOPLE): raise ValueError('person class absent')
    person=set().union(*(names[p] for p in PEOPLE))
    all_names={name for _,ns in MAPPING.values() for name in ns}
    wanted={name:names.get(name,set()) for name in all_names}
    reverse={}
    for name,mids in wanted.items():
        for mid in mids: reverse.setdefault(mid,set()).add(name)
    result={}
    for split,lf,bf in [('validation','oidv7-val-annotations-human-imagelabels.csv','validation-annotations-bbox.csv'),('test','oidv7-test-annotations-human-imagelabels.csv','test-annotations-bbox.csv')]:
        with (directory/bf).open(newline='',encoding='utf-8-sig') as f:
            people={x['ImageID'] for x in csv.DictReader(f) if x['LabelName'] in person}
        positive={name:set() for name in wanted}
        with (directory/lf).open(newline='',encoding='utf-8-sig') as f:
            for x in csv.DictReader(f):
                if float(x['Confidence'])==1:
                    for name in reverse.get(x['LabelName'],()): positive[name].add(x['ImageID'])
        result[split]={}
        for label,(_,ns) in MAPPING.items():
            present=[n for n in ns if wanted[n]]
            union=set().union(*(positive[n] for n in present))
            result[split][label]={'classes':{n:{'mids':sorted(wanted[n]),'positive':len(positive[n]) if wanted[n] else None,'without_person_box':len(positive[n]-people) if wanted[n] else None} for n in ns},'union_candidate_count':len(union) if present else None,'union_without_person_box':len(union-people) if present else None}
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--oi-dir',type=Path);p.add_argument('--commons',action='store_true');a=p.parse_args()
    result={'mapping':MAPPING,'commons':commons() if a.commons else None,'open_images':counts(a.oi_dir) if a.oi_dir else None,'warning':'Counts are candidate upper bounds, not independent groups or person clearance.'}
    print(json.dumps(result,sort_keys=True,indent=2))
