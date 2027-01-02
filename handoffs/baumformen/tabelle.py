"""Generiert die Profiltabelle allein aus den freigegebenen Zahlen."""
import numpy as np
from messen import ROOT,H,lesen,radius


def patch(arten):
    formen = np.full(27,-1)
    mitte,halb = np.zeros(27),np.zeros(27)
    feld = np.zeros((27,32))
    for a in arten:
        nr = a['nummer']
        g = a['frei']
        formen[nr] = a['form']
        feld[nr] = radius(g)
        unten = H[np.flatnonzero(feld[nr])[0]-1]
        mitte[nr] = (1+unten)/2
        # Umhüllung der ganzen linearen Kurve im vorhandenen Strahltest.
        abstand = np.maximum(abs(H-mitte[nr]),0)
        bedarf = abstand / (1.16*np.sqrt(1-(feld[nr]/1.22)**2))
        halb[nr] = max((1-unten)/2,bedarf[H>=unten].max()+.002)
    def reihe(arr):
        return ','.join(f'{v:.6f}f' for v in arr)
    src = ['// Teil 60. Profilwerte aus profile.json, Hoehe 0 bis 1.',
           'static const uniform int baumForm[27]={'+','.join(map(str,formen))+'};',
           'static const uniform float baumMitte[27]={'+reihe(mitte)+'};',
           'static const uniform float baumHalb[27]={'+reihe(halb)+'};',
           'static const uniform float baumWerte[864]={',
           ',\n'.join('  '+reihe(a) for a in feld), '};',
           """static inline int baumNr(int form,int nr){
    if(nr==9) nr=1;
    if(nr==10) nr=4;
    if(nr<1 || nr>26 || form<0 || form>=5) return 0;
    return baumForm[nr]==form ? nr : 0;
}
static inline float baumRadius(int nr,float w){
    float x=clamp(w,0.f,1.f)*31.f;
    int j=min((int)x,30);
    int i=32*nr+j;
    float links=baumWerte[i];
    return links+(baumWerte[i+1]-links)*(x-j);
}"""]
    lines = '\n'.join(src).splitlines()
    p = 'a231r/programm/welt/baumprofil.isph'
    return (f'diff --git a/{p} b/{p}\nnew file mode 100644\n--- /dev/null\n'
            f'+++ b/{p}\n@@ -0,0 +1,{len(lines)} @@\n'+''.join('+'+s+'\n' for s in lines))


if __name__=='__main__':
    (ROOT / 'umriss.patch').write_text(patch(lesen('profile.json')),encoding='utf-8')
