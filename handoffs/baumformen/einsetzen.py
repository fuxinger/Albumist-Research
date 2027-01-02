"""Erzeuge die vier privaten Diffs ausschließlich im lokalen Logs-Arbeitsbaum."""
import difflib
import hashlib
from pathlib import Path
import sys

SHA = {
    'welt2':'bc2363165ffec97d360aeb2c04279987de411225d85ac5e3e4a8e80312bf562e',
    'welt3':'03288f61736697ae7d216629dc3fa037d75aafbff49dbf8ba535f1b9b51a12ef',
    'laub':'f2fbff1862ff2c3d519154c3ebbdab60ed6c135c791374e8f70293c6dd9f3abf',
    'spiegel':'ccc335d64b0992b4ae6ad6c8f33e040b00b363f7822c571b33a94f2f7e647c56'
}


def baue(ort):
    diff = []
    for name,sha in SHA.items():
        pfad = 'a231r/programm/welt/'+name+'.isph'
        data = (ort / pfad).read_bytes()
        if hashlib.sha256(data).hexdigest()!=sha:
            raise ValueError('Abweichender Stand von '+pfad)
        alt = data.decode().splitlines(True)
        neu = [''] + alt
        def ersetze(n, a, b):
            if a not in neu[n]:
                raise ValueError((name,n,a))
            neu[n] = neu[n].replace(a,b).rstrip() + '\n'
        def sorte(form):
            return 'baumNr('+form+', (int)w.baum[e*8+7])'
        if name=='welt2':
            neu[4] = '#include "baumprofil.isph"\n' + neu[4]
            ersetze(4,'float w){','float w,int nr){\n  if(nr>0) return baumRadius(nr,w);\n')
            ersetze(7,'float h){','float h,int nr){')
            ersetze(7,'Kr k;', '''Kr k; if(nr>0){
    k.cz=h*baumMitte[nr];
    k.rz=h*baumHalb[nr];
    return k;
  }''')
            ersetze(8,'float stark)','float stark,int nr)')
            ersetze(9,'profil(art,hw)','profil(art,hw,nr)')
            ersetze(9,'Kr k=','if(nr>0) P=profil(art,hw,nr); else { Kr k=')
            ersetze(9,'float e1=', '} float e1=')
            ersetze(9,'float f=rho-P;', 'float f=rho-P; if(nr>0 && P<=0.f) return max(.01f,f)*r;')
            ersetze(9,'koerper(art,r,h)','koerper(art,r,h,0)')
            for n in (37,59,84):
                ersetze(n,'[e*8+5];','[e*8+5]; int nr='+sorte('art')+';')
            for n in (39,63,64,84):
                ersetze(n,'koerper(art,r,h)','koerper(art,r,h,nr)')
            for n in (42,43,64):
                ersetze(n,'saat,st)','saat,st,nr)')
            ersetze(43,'n_,te_)','n_,te_,nr)')
        elif name=='laub':
            ersetze(6,'&tief)','&tief,int nr)')
            ersetze(11,'koerper(art,r,h)','koerper(art,r,h,nr)')
            for n in (16,17):
                ersetze(n,'saat,st)','saat,st,nr)')
        else:
            form = 'ar' if name=='welt3' else 'art'
            ersetze(438 if name=='welt3' else 32,'koerper('+form+',r,h)',
                    'koerper('+form+',r,h,'+sorte(form)+')')
        diff.extend(difflib.unified_diff(alt,''.join(neu).splitlines(True),'a/'+pfad,'b/'+pfad,n=2))
    return ''.join(diff)


if __name__=='__main__':
    sys.stdout.write(baue(Path(sys.argv[1])))
