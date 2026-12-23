import csv, json, re, numpy as np
R='/tmp/nr/'; H='/tmp/hl/ein/'
tsv=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'))
TH="meer berge seen wald sonne sehen archi kunst essen boote flug zug hund katze pferd vogel auto motorrad fahrrad blumen".split()
ST="beleg ticket karte dokument schild".split()
ALLE=TH+ST+['mensch']
b=tsv(R+'bilder.tsv'); ids=[z['id'] for z in b]; pos={i:k for k,i in enumerate(ids)}
quelle=np.array([z['quelle'] for z in b]); teil=np.array([z['teil'] for z in b]); gruppe=np.array([z['gruppe'] for z in b])
wahr=np.full((len(ids),26),-1,np.int8)
for z in tsv(R+'themen.tsv'):
    if z['id'] not in pos: continue
    k=pos[z['id']]; wahr[k]=0
    for t in z['themen'].split():
        if t!='-': n,v=t.split('='); wahr[k,ALLE.index(n)]={'j':1,'u':-1,'n':0}[v]
c=dict(np.load(R+'coco.npz'))
COCO=dict(meer='meer',berge='berge',gerichte='essen',boote='boote',flugzeuge='flug',zuege='zug',hunde='hund',katzen='katze',pferde='pferd',voegel='vogel',autos='auto',motorraeder='motorrad',fahrraeder='fahrrad',blumen='blumen')
cid={int(i):k for k,i in enumerate(c['ids'])}
for k in np.flatnonzero(quelle=='coco'):
    q=cid[int(re.sub(r'\D','',ids[k]))]
    for j,t in enumerate(c['themen']): wahr[k,ALLE.index(COCO[str(t)])]=c['wahr'][q,j]
s=wahr[:,20:25]; stoerer=np.where((s==1).any(1),1,np.where((s==0).all(1),0,-1)).astype(np.int8)
def ordne(p): return np.array([pos[z['id']] for z in tsv(p)])
def lade(f,art=None):
    if f in('labels','abdruck'):
        x=np.fromfile(H+f'apple/{f}.f32','<f4').reshape(len(ids),-1); o=ordne(H+'apple/liste.tsv')
    else: x=np.load(H+f'modelle/{f}.npz')['bilder']; o=ordne(H+'modelle/liste.tsv')
    y=np.empty_like(x); y[o]=x; return y
LAB=json.load(open(H+'apple/kopf.json'))['labels']
utility=np.zeros(len(ids),bool)
for z in open(H+'apple/werte.jsonl'):
    w=json.loads(z); utility[pos[w['id']]]=bool(w.get('utility'))
APP=dict(meer=["ocean","beach","shore"],berge=["mountain","hill","cliff","glacier"],seen=["lake"],wald=["forest","jungle"],sonne=["sunset_sunrise"],
 sehen=["monument","statue","ruins"],archi=["skyscraper","bridge","tower","castle","fountain"],kunst=["art","painting","museum","graffiti"],
 essen=["pizza","pasta","hamburger","salad","sushi","steak","soup","sandwich","cake","dessert"],boote=["boat","sailboat","speedboat","rowboat","cruise_ship","yacht","kayak","canoe"],
 flug=["airplane","aircraft"],zug=["train","train_real","train_station","tramway","railroad","monorail"],hund=["dog"],katze=["cat","kitten"],pferd=["horse"],
 vogel=["bird","parrot","gull","swan","hummingbird"],auto=["car","automobile","sportscar","convertible","suv"],motorrad=["motorcycle","scooter"],fahrrad=["bicycle"],
 blumen=["flower","blossom","rose","tulip","sunflower"])
DOK=["document","receipt","printed_page","paper","envelope","letter","text","menu","ticket","invoice"]
def spalten(n): return [LAB.index(x) for x in n if x in LAB]
