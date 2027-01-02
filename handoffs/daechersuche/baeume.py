"""Teil 49 B3. python3 baeume.py *.glb   (lokale Dateien, ohne Zusatzpakete).
Nur statische GLB 2.0 mit unveränderten Knoten. Y ist oben. Angegeben sind
Modellmaße inklusive Fuß und Blattflächen, keine Geländemessungen.
"""
import hashlib
import json
from pathlib import Path
import struct
import sys


def messen(pfad):
    if pfad.stat().st_size > 20_000_000:
        raise ValueError("Über 20 MB")
    d = pfad.read_bytes()
    magic, version, laenge, n, typ = struct.unpack_from("<4sIII4s", d)
    assert (magic, version, laenge, typ) == (b"glTF", 2, len(d), b"JSON")
    g = json.loads(d[20:20+n])
    assert struct.unpack_from("<I4s", d, 20+n) == (len(d)-28-n, b"BIN\0")
    assert not g.get("skins") and not g.get("animations")
    assert all(not {"translation", "rotation", "matrix", "scale"} & node.keys()
               for node in g["nodes"])

    def lesen(i, form, typ):
        a = g["accessors"][i]
        b = g["bufferViews"][a["bufferView"]]
        assert a["type"] == typ and b["buffer"] == 0 and "sparse" not in a
        start = 28+n + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        code = struct.Struct("<"+form[a["componentType"]])
        schritt = b.get("byteStride", code.size)
        return [code.unpack_from(d, start+k*schritt) for k in range(a["count"])]

    punkte = []
    dreiecke = 0
    for mesh in g["meshes"]:
        for pr in mesh["primitives"]:
            assert pr.get("mode", 4) == 4 and not pr.get("targets")
            xyz = lesen(pr["attributes"]["POSITION"], {5126:"3f"}, "VEC3")
            ind = lesen(pr["indices"], {5123:"H", 5125:"I"}, "SCALAR")
            assert len(ind) % 3 == 0 and max(ind)[0] < len(xyz)
            dreiecke += len(ind)//3
            punkte.extend(xyz[k] for k, in set(ind))
    masse = [max(v)-min(v) for v in zip(*punkte)]
    x, y, z = masse
    return dict(datei=pfad.name, bytes=len(d), sha256=hashlib.sha256(d).hexdigest(),
                dreiecke=dreiecke, verwendete_punktindizes=len(punkte), netze=len(g["meshes"]),
                bilder=[a["mimeType"] for a in g.get("images", []) if "bufferView" in a],
                xyz=[round(v, 4) for v in masse], breite_durch_hoehe=round(max(x,z)/y, 3))


if __name__ == "__main__":
    for datei in sys.argv[1:]:
        print(json.dumps(messen(Path(datei))))
