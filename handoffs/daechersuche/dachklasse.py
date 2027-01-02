"""Italienische ELE_CP-Stichproben. Python 3, nur Standardbibliothek."""
from collections import Counter
import json
from urllib.request import urlopen
from xml.etree import ElementTree

PI = ("https://geoservices.csi.it/ms/wfs/taims/rp-01/taimswfs/bdtre_imm?"
      "request=GetFeature&service=WFS&version=1.0.0&typename=ele_cp&maxfeatures=100")
UM = ("https://maps.regione.umbria.it/server/rest/services/"
      "STRATO_02_Immobili_ed_antropizzazioni/MapServer/5/query?where=1%3D1&")


def small(url):
    with urlopen(url, timeout=40) as raw:
        data = raw.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError("Größenlimit")
    return data


def main():
    xml = ElementTree.fromstring(small(PI))
    print("Piemont", Counter(v.text for v in xml.findall(".//{*}ele_cp_ty")))
    print("Mit Extrusionshöhe", sum(bool(v.text) for v in xml.findall(".//{*}ele_cp_qe")))
    print("Dimensionen", set(len(s.split(',')) for c in xml.findall(".//{*}LinearRing/{*}coordinates")
                              for s in c.text.split()))
    stat = ('groupByFieldsForStatistics=ele_cp_ty&outStatistics=%5B%7B%22statisticType%22'
            '%3A%22count%22%2C%22onStatisticField%22%3A%22objectid%22%2C%22outStatisticFieldName'
            '%22%3A%22n%22%7D%5D&returnGeometry=false&f=json')
    print("Umbrien", [r["attributes"] for r in json.loads(small(UM+stat))["features"]])
    sample = ('outFields=objectid,ele_cp_ty,scril,cod_istat&returnZ=true&outSR=7792'
              '&resultRecordCount=1000&orderByFields=objectid&f=json')
    rows = json.loads(small(UM+sample))["features"]
    heights = [[p[2] for ring in f["geometry"]["rings"] for p in ring] for f in rows]
    print("Umbrien",len(rows), "mit Z-Spanne >0,2 m",sum(max(z)-min(z)>.2 for z in heights))


if __name__ == "__main__":
    main()
