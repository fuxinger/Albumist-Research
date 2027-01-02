"""glTF 2.0 mit eingebetteten Daten, Y nach oben, ein Baum je Aufruf."""
import base64
import io
import json
import sys
from pathlib import Path
import numpy as np
from baum import ARTEN,baum


def uri(typ,data):
    return 'data:'+typ+';base64,'+base64.b64encode(data).decode('ascii')


def gltf(net):
    buf = bytearray()
    acc,views = [],[]
    def feld(arr,typ,element,grenzen=False):
        while len(buf)%4:
            buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        a = dict(bufferView=len(views)-1,componentType=element,count=len(arr),type=typ)
        if grenzen:
            a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        acc.append(a)
        return len(acc)-1
    pos = net['punkte'][:,[0,2,1]].astype('<f4')
    pos[:,2] *= -1
    rgb = net['farben']/255
    linear = np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    attr = dict(POSITION=feld(pos,'VEC3',5126,True),
                COLOR_0=feld(linear.astype('<f4'),'VEC3',5126),
                _WIND=feld(net['wind'].astype('<f4'),'SCALAR',5126))
    idx = feld(net['flaechen'].ravel().astype('<u2'),'SCALAR',5123)
    pbr = dict(metallicFactor=0,roughnessFactor=1)
    mat = dict(doubleSided=True,pbrMetallicRoughness=pbr)
    doc = dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],
               meshes=[dict(primitives=[dict(attributes=attr,indices=idx,material=0)])],
               accessors=acc,bufferViews=views,materials=[mat])
    if 'maske' in net:
        from PIL import Image
        im = Image.new('RGBA',(64,64),'white')
        im.putalpha(Image.fromarray(net['maske'].astype('uint8')*255))
        out = io.BytesIO()
        im.save(out,format='PNG')
        doc.update(images=[dict(uri=uri('image/png',out.getvalue()))],textures=[dict(source=0)])
        mat.update(alphaMode='MASK',alphaCutoff=.5)
        pbr['baseColorTexture'] = dict(index=0)
        attr['TEXCOORD_0'] = feld(np.array([[0,1],[1,1],[1,0],[0,0]],'<f4'),'VEC2',5126)
    doc['buffers'] = [dict(byteLength=len(buf),uri=uri('application/octet-stream',buf))]
    return json.dumps(doc,separators=(',',':'))+'\n'


if __name__=='__main__':
    args = list(map(int,sys.argv[1:]))
    art = args[0] if args else 1
    Path('baum.gltf').write_text(gltf(baum(*(args or [art]))),encoding='utf8')
    print(ARTEN[art]['name'])
