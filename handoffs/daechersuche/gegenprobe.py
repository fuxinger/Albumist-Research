"""Engere Plausibilitätsprobe für Zagreb. Aus der FGDB geneigte Dreiecke paaren.
Python 3 mit GDAL und NumPy, neben zagreb.py ausführen. Kein Netz.
"""
from pathlib import Path
import math
import sys
import zipfile
import numpy as np
from osgeo import ogr
from zagreb import flaechen


def test(path):
    if path.stat().st_size>20_000_000:
        raise ValueError('Größenlimit')
    with zipfile.ZipFile(path) as z:
        root, = {s.split('/')[0] for s in z.namelist() if '.gdb/' in s}
    ds=ogr.Open(f"/vsizip/{path.resolve()}/{root}")
    layer=ds.GetLayer(0)
    assert layer.GetSpatialRef().GetAuthorityCode(None) == '4326'
    matches=0
    for f in layer:
        g=f.GetGeometryRef()
        zmax=f.GetField("Z_Max")
        edges={}
        found=False
        for face in flaechen(g):
            p=face.GetGeometryRef(0).GetPoints()
            if len(p)!=4 or p[0]!=p[-1] or abs(max(pt[2] for pt in p)-zmax)>.15:
                continue
            h=np.array(p[:3])
            h[:,:2]-=h[0,:2].copy()
            h[:,0]*=111195*math.cos(math.radians(p[0][1]))
            h[:,1]*=111195
            # Vertikale Flächen und kleinste Dreiecke ausschließen.
            area=abs(h[1,0]*h[2,1]-h[1,1]*h[2,0])/2
            if area<2:
                continue
            slope=np.linalg.solve(h[1:,:2],h[1:,2]-h[0,2])
            norm=np.linalg.norm(slope)
            angle=math.degrees(math.atan(norm))
            if not 10<angle<60:
                continue
            for i in range(3):
                j=(i+1)%3
                if abs(p[i][2]-p[j][2])>.15 or min(p[i][2],p[j][2])<zmax-.2:
                    continue
                if p[(i+2)%3][2]>=min(p[i][2],p[j][2])-.5:
                    continue
                edge=tuple(sorted((p[i],p[j])))
                if np.linalg.norm(h[i,:2]-h[j,:2])<1.5:
                    continue
                # Dritte Eckpunkte müssen auf verschiedenen Seiten der Kante liegen.
                u,v=edge
                w=p[(i+2)%3]
                side=(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])
                if (edge in edges and edges[edge][2]*side<0
                        and np.dot(edges[edge][0], slope/norm)<-0.8):
                    matches+=1
                    if matches==1:
                        print("Beispiel",f.GetFID(),round(edges[edge][1],1),round(angle,1))
                    found=True
                    break
                edges[edge]=(slope/norm,angle,side)
            if found:
                break
    print(path.name, matches, "Objekte mit Firstpaar")


if __name__=="__main__":
    for p in sys.argv[1:]:
        test(Path(p))
