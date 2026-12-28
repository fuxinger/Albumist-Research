# Freie Vergleichsfotos (nur CC0 / gemeinfrei) von Wikimedia Commons, kleine Fassung samt Herkunft und Aufnahmerichtung
import requests,json,os,re,sys,concurrent.futures as cf
S=requests.Session(); S.headers['User-Agent']='landscape-research/1.0 (automated; generic client)'
Q={'zermatt':['Matterhorn sunrise','Matterhorn winter','Zermatt Matterhorn aerial','Matterhorn Riffelsee','Gornergrat Matterhorn'],
 'santorin':['Santorini caldera','Oia Santorini sunset','Santorini aerial','Fira Santorini'],
 'newyork':['Lower Manhattan aerial','Manhattan skyline sunset','New York aerial view','One World Trade Center aerial'],
 'rom':['Colosseum aerial','Rome aerial view','Rome skyline sunset','Colosseo Foro Romano'],
 'sossusvlei':['Sossusvlei dune','Deadvlei','Namib dunes aerial','Big Daddy dune'],
 'borabora':['Bora Bora aerial','Bora Bora lagoon','Mount Otemanu']}
A='https://commons.wikimedia.org/w/api.php'
def suche(q):
    r=S.get(A,params=dict(action='query',format='json',generator='search',gsrsearch=q+' incategory:"CC-Zero"',gsrnamespace=6,gsrlimit=15,prop='imageinfo',iiprop='url|extmetadata|size|mime|metadata',iiurlwidth=1400),timeout=60); r.raise_for_status(); return list(r.json().get('query',{}).get('pages',{}).values())
L={}
for g,qs in Q.items():
    os.makedirs('aus/'+g,exist_ok=True); da={}
    for q in qs:
        try:
            for p in suche(q): da[p['title']]=p
        except Exception as e: print('Suche',q,e)
    out=[]
    for t,p in da.items():
        i=p['imageinfo'][0]
        if i['mime'] not in('image/jpeg','image/png') or i['width']<1200: continue
        m=i.get('extmetadata',{}); ex={x['name']:x['value'] for x in (i.get('metadata') or []) if isinstance(x,dict) and re.match('GPS|Focal|Model|DateTimeOriginal|LensModel',str(x.get('name')))}
        out.append(dict(titel=t,url=i['descriptionurl'],klein=i['thumburl'],b=i['width'],h=i['height'],lizenz=m.get('LicenseShortName',{}).get('value'),von=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:80],exif=ex))
    out=out[:40]
    def hol(a):
        k,o=a
        try: r=S.get(o['klein'],timeout=60); r.raise_for_status(); o['datei']=f'{k:02d}.jpg'; open(f'aus/{g}/{k:02d}.jpg','wb').write(r.content)
        except Exception as e: o['fehler']=str(e)[:80]
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(hol,enumerate(out)))
    L[g]=out; print(g,len(da),'gefunden',len(out),'geholt',sum('GPSImgDirection' in o['exif'] for o in out),'mit Richtung',flush=True)
json.dump(L,open('aus/liste.json','w'),indent=1,ensure_ascii=False)
