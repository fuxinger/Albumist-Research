#!/usr/bin/env python3
"""Abgleich Stufe 9. Python 3.9+, nur Standardbibliothek. Beispiel im Bericht."""
import argparse
import csv
import hashlib
import io
import math
import re
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "whc_en.xml": ("emilyalcu/enriching-unesco-world-heritage-list-with-wikidata",
                   "a8f001f4f43e3c534857c16258784f623c9b8bc7", "whc_en.xml",
                   "d85b4e426a187fdd3048d03111930e681262bfaebbdc55f69b3702f1cacdeee8"),
    "atlas.csv": ("kirkwood-justin/park-atlas-data",
                  "4ca52971c10b10c3ff86cf1beedaeb07384bc675", "parks.csv",
                  "fce50b46608e8f3db0e6122a474cbc16fad8d5161c9a7453f9e42ff9ba01085c"),
    "locodes.csv": ("datasets/un-locode", "25493ac333095d030669ba0c215592f668ad7b47",
                    "data/code-list.csv",
                    "1dc3bf5baf762ae644ec4247fefcb58f92cb1720fa84170417d71598b77843f0"),
}
EURO = "https://www.travelgumbo.com/wp-content/uploads/2019/12/wpTop100Cities19.pdf"
BOG = "https://observatorio.idt.gov.co/sites/default/files/2026-05/Investigacion%20viajeros%20en%20bogot%C3%A1%202025_08.05.2026.pdf#page=9"
SSA = "https://pt.scribd.com/document/1074313348/Anuario-OBS-Turismo-2026-02"
PIL = "https://jliflc.com/wp-content/uploads/2018/09/170-DAY-PAC-Information-Document-Design-online-fin.pdf#page=17"
PORTS = "https://www.iqcruising.com/"
SKI = "https://presse.tirol.at/app/uploads/2025/09/Bergwinter-Tirol-in-Zahlen-2025.pdf"
NC = "https://www.visitscotland.com/planning/travel-in-scotland/driving-road-trips/north-coast-500"
DE = "https://news.booking.com/de/wo-es-deutsche-reisende-in-diesem-sommer-hinzieht--bookingcom-enthuellt-die-top-reiseziele-fuer-die-warme-jahreszeit/"
# Jahreswerte der jeweiligen Häfen. Kein Rückschluss auf Landgänge.
CRUISE = {
    "BSNAS": (6070532, "Nassau Cruise Port",
              "https://nassaucruiseport.com/port/statistics"),
    "AGSJO": (806841, "Antigua Cruise Port",
              "https://antiguacruiseport.com/port/statistics | https://antiguacruiseport.com/port/"),
    "SXPHI": (1597940, "Port St. Maarten, vorläufig",
              "https://www.sxm-talks.com/local-news/port-st-maarten-strong-in-2025-marks-"
              "biggest-cruise-passenger-total-since-2019-the-peoples-tribune/ | https://portstmaarten.com/"),
}
CONTROL = {"Lima": "PELIM", "Bogotá": "COBOG", "Recife": "BRREC",
           "Salvador da Bahia": "BRSSA", "Johannesburg": "ZAJNB"}
# Gleiche Parkziele nur einmal, NPS-Punkt mit Zählung hat Vorrang.
SAME = {"27": "meve", "28": "yell", "75": "grca", "76": "ever", "134": "redw",
        "150": "maca", "151": "olym", "259": "grsm", "307": "stli", "308": "yose",
        "409": "havo", "721": "cave", "1466": "saan"}
EXTRA = {
    "637": (7442400, 2025, "Besuche (gerundet)", "https://cbgc.scol.com.cn/news/7286687?localTimeStamp=1771027661303"),
    "355": (2058539, 2025, "Besuche", "https://cataratasdoiguacu.com.br/blog/mais-de-2-milhoes-de-visitantes-e-recorde-de-nacionalidades-em-2025/"),
    "145": (734308, 2025, "Besuche", "https://www.datina.com.ar/naturaleza"),
    "326": (582550, 2025, "Besuche (vorläufig)", "https://dosweb.dos.gov.jo/databank/JordanInFigures/Jorinfo_2025.pdf#page=65"),
    "156": (519672, 2025, "Besuche", "https://www.nbs.go.tz/uploads/statistics/documents/en-1790933026-Statistical%20Abstract%202025.pdf#page=153"),
    "403": (71793, 2025, "Besuche", "https://www.nbs.go.tz/uploads/statistics/documents/en-1790933026-Statistical%20Abstract%202025.pdf#page=153"),
    "609": (432217, 2025, "Besuche", "https://travel.detik.com/travel-news/d-8302031/tn-komodo-dikunjungi-432-217-orang-sepanjang-2025-mayoritas-turis-asing"),
    "1003": (8510000, 2025, "Besuche (gerundet)", "https://www1.xinhuanet.com/politics/20261031/42e79325debe44ff8588256282bd816e/c.html"),
    "1279": (7274400, 2025, "Besuche (gerundet)", "https://szb.xzrbw.com/app_epaper/2026-01/09/content_9911850.html"),
    "547": (5168000, 2025, "Bergzugänge (gerundet)", "https://static.cninfo.com.cn/finalpage/2026-04-18/1225118314.PDF#page=11"),
    "1295": (248000, 2025, "Besuche (gerundet, vorläufig)", "https://www.knbs.or.ke/wp-content/uploads/2026/04/2026-Economic-Survey.pdf#page=334"),
    "39": (1204811, 2024, "Besuche", "https://www.mof.go.tz/uploads/documents/en-1757496956-ECONOMIC%20SURVEY%20BOOK%2C%202024%20SEPT_SENT%20FINAL.pdf#page=157"),
    "1013": (21234, 2023, "Besuche", "https://mtcp.sarawak.gov.my/web/attachment/show/?docid=Wkdja3FnWnJKK1BhQU9pZk9qVXNuQT09Ojq53y3x-ddKLUiPKZjYyXBW#page=23"),
    "437": (8029000, 2025, "Bergzugänge (gerundet)", "https://tjj.taian.gov.cn/art/2026/4/28/art_167293_10300912.html?xxgkhide=1"),
    "380": (1365199, 2025, "Besuche", "https://www.atlanticohoy.com/sociedad/garajonay-bate-record-teide-lidera-espana-se-dispara-presion-sobre-parques-nacionales-canarios_1564081_102_amp.html"),
}
# Euromonitor Top 100 City Destinations 2019, Ranking and Notes, Spalte 2018
# Rang | Ort | Gebiet | Wikidata | dort angezeigtes P625 | internationale Ankünfte in Tsd.
CITIES = """\
1|Hong Kong|HK|Q8646|22°17'N, 114°10'E|29262.7
2|Bangkok|TH|Q1861|13°45'N, 100°31'E|24177.5
3|London|GB|Q84|51°30'26"N, 0°7'39"W|19233.0
4|Macau|MO|Q14773|22°11'24"N, 113°32'17"E|18931.4
5|Singapore|SG|Q334|1°18'N, 103°48'E|18551.2
6|Paris|FR|Q90|48°51'24"N, 2°21'8"E|17560.2
7|Dubai|AE|Q612|25°16'11"N, 55°18'34"E|15920.7
8|New York City|US|Q60|40°42'46"N, 74°0'22"W|13600.0
9|Kuala Lumpur|MY|Q1865|3°8'52"N, 101°41'43"E|13434.3
10|Istanbul|TR|Q406|41°0'36"N, 28°57'37"E|13433.0
11|Delhi|IN|Q1353|28°42'N, 77°12'E|12645.3
12|Antalya|TR|Q6487|36°58'N, 30°40'E|12438.8
13|Shenzhen|CN|Q15174|22°32'48"N, 114°3'16"E|12202.1
14|Mumbai|IN|Q1156|19°4'33"N, 72°52'39"E|10590.1
15|Phuket|TH|Q844430|7°53'17"N, 98°23'51"E|10550.7
16|Rome|IT|Q220|41°53'35"N, 12°28'58"E|10065.4
17|Tokyo|JP|Q1490|35°41'22"N, 139°41'30"E|9985.1
18|Pattaya|TH|Q170919|12°56'58"N, 100°53'35"E|9606.4
19|Taipei|TW|Q1867|25°2'15"N, 121°33'45"E|9597.8
20|Mecca|SA|Q5806|21°25'21"N, 39°49'34"E|9565.2
21|Guangzhou|CN|Q16572|23°7'48"N, 113°15'36"E|9004.8
22|Prague|CZ|Q1085|50°5'15"N, 14°25'17"E|8948.6
23|Medina|SA|Q35484|24°28'12"N, 39°36'36"E|8547.2
24|Seoul|KR|Q8684|37°33'36"N, 126°59'24"E|8431.4
25|Amsterdam|NL|Q727|52°22'N, 4°53'E|8354.2
26|Agra|IN|Q42941|27°10'48"N, 78°1'12"E|8138.2
27|Miami|US|Q8652|25°50'51"N, 80°12'22"W|8121.3
28|Osaka|JP|Q35765|34°41'37.5"N, 135°30'7.6"E|7861.5
29|Los Angeles|US|Q65|34°4'57"N, 118°10'36"W|7500.0
30|Shanghai|CN|Q8686|31°13'57"N, 121°28'9"E|7483.5
31|Ho Chi Minh City|VN|Q1854|10°46'32"N, 106°42'7"E|7200.0
32|Denpasar|ID|Q11506|8°40'18"S, 115°14'2"E|7185.6
33|Barcelona|ES|Q1492|41°22'57"N, 2°10'37"E|6714.5
34|Las Vegas|US|Q23768|36°8'42"N, 115°2'39"W|6591.3
35|Milan|IT|Q490|45°28'1"N, 9°11'24"E|6481.3
36|Chennai|IN|Q1352|13°4'57"N, 80°16'30"E|6422.8
37|Vienna|AT|Q1741|48°12'30"N, 16°22'21"E|6410.3
38|Johor Bahru|MY|Q231318|1°27'20"N, 103°45'40"E|6396.0
39|Jaipur|IN|Q66485|26°54'54"N, 75°49'12"E|6383.4
40|Cancun|MX|Q8969|21°9'41.098"N, 86°49'29.320"W|6041.0
41|Berlin|DE|Q64|52°31'N, 13°23'E|5959.4
42|Cairo|EG|Q85|30°2'40"N, 31°14'9"E|5754.5
43|Athens|GR|Q1524|37°59'3"N, 23°43'41"E|5728.4
44|Orlando|US|Q49233|28°32'37"N, 81°22'41"W|5553.6
45|Moscow|RU|Q649|55°45'2"N, 37°37'3"E|5510.0
46|Venice|IT|Q641|45°26'23"N, 12°19'55"E|5502.5
47|Madrid|ES|Q2807|40°25'1"N, 3°42'12"W|5440.1
48|Hạ Long|VN|Q36077|20°57'5.84280"N, 107°5'6.75600"E|5294.8
49|Riyadh|SA|Q3692|24°38'18"N, 46°42'54"E|5267.5
50|Dublin|IE|Q1761|53°20'59"N, 6°15'37"W|5213.4
51|Florence|IT|Q2044|43°46'17"N, 11°15'15"E|5059.9
52|Hanoi|VN|Q1858|21°1'28.20"N, 105°50'28.21"E|4687.0
53|Toronto|CA|Q172|43°40'13"N, 79°23'12"W|4510.3
54|Johannesburg|ZA|Q34647|26°12'15.7"S, 28°2'29.9"E|4120.8
55|Sydney|AU|Q3130|33°52'4"S, 151°12'36"E|4090.6
56|Munich|DE|Q1726|48°8'15"N, 11°34'30"E|4066.6
57|Jakarta|ID|Q3630|6°10'48"S, 106°49'48"E|4033.0
58|Beijing|CN|Q956|39°54'14.51"N, 116°24'27.11"E|4002.4
59|Saint Petersburg|RU|Q656|59°57'N, 30°19'E|3996.0
60|Brussels|BE|Q239|50°50'48"N, 4°21'6"E|3942.0
61|Jerusalem|IL|Q1218|31°46'36.044"N, 35°14'2.962"E|3930.0
62|Budapest|HU|Q1781|47°29'54"N, 19°2'27"E|3822.8
63|Lisbon|PT|Q597|38°42'28.951"N, 9°8'20.458"W|3539.4
64|Dammam|SA|Q160320|26°26'0"N, 50°6'0"E|3498.9
65|Penang Island|MY|Q1150673|5°22'12"N, 100°15'36"E|3437.1
66|Heraklion|GR|Q160544|35°20'25"N, 25°8'4"E|3371.8
67|Kyoto|JP|Q34600|35°0'41.8"N, 135°46'5.2"E|3294.2
68|Zhuhai|CN|Q59095|22°16'27"N, 113°34'19"E|3259.7
69|Vancouver|CA|Q24639|49°15'39"N, 123°6'50"W|3212.1
70|Chiang Mai|TH|Q52028|18°47'20"N, 98°59'0"E|3196.0
71|Copenhagen|DK|Q1748|55°40'34"N, 12°34'8"E|3069.7
72|San Francisco|US|Q62|37°46'14"N, 122°26'34"W|2901.0
73|Melbourne|AU|Q3141|37°48'51"S, 144°57'47"E|2889.0
74|Kraków|PL|Q31487|50°3'41"N, 19°56'14"E|2850.0
75|Marrakech|MA|Q101625|31°37'46.09"N, 7°58'51.89"W|2838.1
76|Kolkata|IN|Q1348|22°34'3"N, 88°22'12"E|2826.5
77|Cebu City|PH|Q1467|10°17'35"N, 123°54'7"E|2805.1
78|Auckland|NZ|Q37100|36°50'57"S, 174°45'55"E|2798.9
79|Tel Aviv|IL|Q33935|32°4'48"N, 34°46'48"E|2777.0
80|Guilin|CN|Q189633|25°16'N, 110°17'E|2747.0
81|Honolulu|US|Q18094|21°18'29"N, 157°51'18"W|2737.3
82|Hurghada|EG|Q187284|27°15'28"N, 33°48'42"E|2735.7
83|Warsaw|PL|Q270|52°13'48"N, 21°0'40"E|2732.0
84|Muğla|TR|Q216912|37°13'N, 28°22'E|2723.8
85|Buenos Aires|AR|Q1486|34°35'59"S, 58°22'55"W|2685.7
86|Chiba|JP|Q170616|35°36'26.2"N, 140°6'22.9"E|2683.9
87|Frankfurt|DE|Q1794|50°6'38"N, 8°40'56"E|2636.0
88|Stockholm|SE|Q1754|59°19'46"N, 18°4'7"E|2604.6
89|Lima|PE|Q2868|12°3'36"S, 77°2'15"W|2535.4
90|Da Nang|VN|Q25282|16°4'10"N, 108°12'35"E|2505.0
91|Batam|ID|Q10103|1°7'48"N, 104°3'11"E|2492.6
92|Nice|FR|Q33959|43°42'7"N, 7°16'6"E|2466.8
93|Fukuoka|JP|Q26600|33°35'24.5"N, 130°24'6.2"E|2436.9
94|Abu Dhabi|AE|Q1519|24°27'4"N, 54°23'49"E|2402.8
95|Jeju|KR|Q42142|33°30'35"N, 126°31'19"E|2349.2
96|Porto|PT|Q36433|41°9'0"N, 8°36'39"W|2341.3
97|Rhodes|GR|Q188731|36°26'N, 28°13'E|2337.7
98|Rio de Janeiro|BR|Q8678|22°54'40"S, 43°12'20"W|2278.3
99|Krabi|TH|Q1000353|8°3'33"N, 98°55'8"E|2255.3
100|Bengaluru|IN|Q1355|12°58'44.8313"N, 77°35'28.6789"E|2239.2
-|Bogotá|CO|Q2841|4°36'34.96"N, 74°4'54.30"W|-
-|Recife|BR|Q48344|8°3'14"S, 34°52'51"W|-
-|Salvador da Bahia|BR|Q36947|12°58'59"S, 38°29'34"W|-
-|Lourdes|FR|Q3327|43°5'39"N, 0°2'49"W|-
-|Varanasi|IN|Q79980|25°19'8"N, 83°0'46"E|-
"""


def source(name, directory):
    repo, rev, path, digest = SOURCES[name]
    if directory:
        data = (directory / name).read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/{repo}/{rev}/{path}"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{name} hat einen anderen Stand")
    return data.decode("utf-8"), f"https://github.com/{repo}/blob/{rev}/{path}"


def tile(lat, lon):
    if not (-180 <= lon < 180 and abs(lat) < math.degrees(math.atan(math.sinh(math.pi)))):
        raise ValueError((lat, lon))
    return (math.floor((lon + 180) / 360 * 512),
            math.floor((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 512))


def neighbours(lat, lon):
    """Kürzeste Kugeldistanz zum jeweiligen Nachbarrechteck, auch an Ecken."""
    x, y = tile(lat, lon)
    phi, lam = map(math.radians, (lat, lon))

    def north(row):
        return math.atan(math.sinh(math.pi * (1 - 2 * row / 512)))

    for col in range(x - 1, x + 2):
        west = math.pi * (col / 256 - 1)
        east = math.pi * ((col + 1) / 256 - 1)
        dl = max(0, west - lam, lam - east)
        # Maximum des Skalarprodukts auf dem nächstgelegenen Meridian.
        best = math.atan2(math.sin(phi), math.cos(phi) * math.cos(dl))
        for row in range(max(0, y - 1), min(512, y + 2)):
            if (col, row) == (x, y):
                continue
            q = max(north(row + 1), min(best, north(row)))
            h = math.sin((q-phi)/2)**2 + math.cos(phi)*math.cos(q)*math.sin(dl/2)**2
            km = 2 * 6371 * math.asin(math.sqrt(h))
            if km < 5:
                yield (col % 512, row), km


def degrees(s):
    parts = re.findall(r"[\d.]+", s)
    return sum(float(v) / 60**i for i, v in enumerate(parts)) * (-1 if s[-1] in "SW" else 1)


def unpoint(row):
    def part(s):
        return degrees(s[:-3] + "°" + s[-3:])
    return tuple(map(part, row["Coordinates"].split()))


def targets(directory):
    loc, url = source("locodes.csv", directory)
    codes = {r["Country"]+r["Location"]: (r, f"{url}#L{i}") for i, r in
             enumerate(csv.DictReader(io.StringIO(loc)), 2)}
    for rank, name, country, qid, dms, count in csv.reader(CITIES.splitlines(), delimiter="|"):
        coords = tuple(map(degrees, dms.split(", ")))
        refs = ["https://www.wikidata.org/wiki/" + qid + "#P625"]
        kind = "Stadt" if rank != "65" else "Insel"
        if name in {"Mecca", "Lourdes", "Jerusalem", "Varanasi"}:
            kind = "Pilgerort"
            refs.append(PIL)
        if name in CONTROL:
            check, link = codes[CONTROL[name]]
            print(name, "Wikidata", tile(*coords), CONTROL[name], tile(*unpoint(check)))
            refs.append(link)
        value, unit, year = "", "", ""
        if count != "-":
            value = int(Decimal(count) * 1000)
            unit, year = "internationale Ankünfte", 2018
            refs.append(f"{EURO} (Rang {rank}, 2018)")
        elif name == "Bogotá":
            value, unit, year = 14650975, "Touristen gesamt (Erhebung)", 2025
            refs.append(BOG)
        elif name == "Salvador da Bahia":
            value, unit, year = 9700000, "Touristen gesamt (ca.)", 2025
            refs.append(SSA)
        yield name, country, kind, *coords, value, unit, year, " | ".join(refs)

    groups = [
        ("Sommerziel DE", DE, "ITIBI ITRMI HRPUY HRPOR DEHAM ESPMI ESAGP"),
        ("Skiort", SKI, "ATKIT ATSDN ATANT"),
        ("Rundreise North Coast 500", NC, "GBINV GBULL"),
        ("Kreuzfahrthafen", PORTS, "HRDBV HRSPU GRPIR GRCFU GRKAK GRJMK ITLIV ITCVV PTFNC "
         "BSNAS BQKRA CWWIL KYGEC HNRTB MXCZM MXPGO AGSJO PRSJU LCCAS SXPHI"),
    ]
    for kind, selection, choices in groups:
        for code in choices.split():
            r, link = codes[code]
            refs = f"{link} ({code}) | {selection}"
            value, unit, year = "", "", ""
            if code in CRUISE:
                value, port, proof = CRUISE[code]
                unit, year = f"Kreuzfahrtpassagiere ({port})", 2025
                refs += " | " + proof
            yield r["Name"], code[:2], kind, *unpoint(r), value, unit, year, refs

    parks, url = source("atlas.csv", directory)
    seen = set()
    for i, r in enumerate(csv.DictReader(io.StringIO(parks)), 2):
        if r["nps_status"] not in {"unit", "trail"}:
            continue
        seen.add(r["park_code"])
        v = r["visitors_2025"]
        yield (r["name"], "US", "NPS " + r["designation"], float(r["latitude"]),
               float(r["longitude"]), int(v) if v else "", "Erholungsbesuche" if v else "",
               2025 if v else "", f"{url}#L{i} ({r['park_code']})")
    if not seen.issuperset(SAME.values()):
        raise ValueError("Partner der UNESCO-Dubletten fehlen")
    xml, url = source("whc_en.xml", directory)
    for r in ET.fromstring(xml):
        key = r.findtext("id_number")
        if key in SAME or not r.findtext("latitude") or not r.findtext("longitude"):
            continue
        name = re.sub("<[^>]+>", "", r.findtext("site")).strip()
        area = r.findtext("iso_code").upper() or r.findtext("states")
        value, year, unit, link = EXTRA.get(key, ("", "", "", ""))
        refs = f"{url} (id_number {key})" + (" | " + link if link else "")
        yield (name, area, "UNESCO " + r.findtext("category"), float(r.findtext("latitude")),
               float(r.findtext("longitude")), value, unit, year, refs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daten", type=Path, help="lokal mit den drei Dateien aus SOURCES")
    parser.add_argument("--gegenden", type=Path, default=HERE / "gegenden.csv")
    parser.add_argument("--alle", type=Path, help="optionales Prüfprotokoll mit allen Nachbarn")
    parser.add_argument("--ausgabe", type=Path, default=HERE / "chatgpt-fehlende-ziele.csv")
    args = parser.parse_args()
    with args.gegenden.open(encoding="utf-8-sig", newline="") as src:
        grid = list(csv.DictReader(src))
    covered = {(int(r["x"]), int(r["y"])) for r in grid}
    if len(covered) != len(grid) or any(tile(float(r["mitte_lat"]), float(r["mitte_lon"]))
                                         != (int(r["x"]), int(r["y"])) for r in grid):
        raise ValueError("Doppelte Kacheln oder falsche Mittelpunkte")
    print("Gegenden", len(covered))
    rows, gaps, audit = list(targets(args.daten)), [], []
    if len(set(r[0] for r in rows)) != len(rows) or len({r[3:5] for r in rows}) != len(rows):
        raise ValueError("Doppelter Name oder identisches Koordinatenpaar")
    for name, land, kind, lat, lon, n, unit, year, refs in rows:
        xy = tile(lat, lon)
        near = list(neighbours(lat, lon))
        hits = [k for k, d in near if k in covered]
        detail = " | ".join(f"{x}/{y} {d:.3f} km {'ja' if (x,y) in covered else 'nein'}"
                            for (x, y), d in near)
        # 9 Dezimalen nur als Austauschformat, keine Aussage zur Ortsgenauigkeit.
        pair = tuple(f"{v:.9f}".rstrip("0").rstrip(".") for v in (lat, lon))
        if tile(*map(float, pair)) != xy:
            raise ValueError(f"Rundung verschiebt {name}")
        row = (name, land, kind, *pair, *xy, n, unit, year, refs)
        if xy not in covered:
            gaps.append(row)
        audit.append((*row, int(xy in covered), len(near), len(hits), detail))
        if name in CONTROL:
            print(name, xy, "gedeckt" if xy in covered else "fehlt", detail or "kein Randfall")
    fields = "name land art lat lon x y zahl einheit jahr quelle".split()
    if args.alle:
        with args.alle.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(fields + ["gedeckt", "nachbarn", "davon_gedeckt", "nachbarn_km_gedeckt"])
            writer.writerows(audit)
    gaps.sort(key=lambda r: (r[7] == "", -(r[7] or 0), r[0].casefold(), r[1]))
    with args.ausgabe.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["rang"] + fields)
        for i, row in enumerate(gaps, 1):
            writer.writerow([i if row[7] != "" else "", *row])
    print("Ziele, Lücken, fehlende Kacheln, mit Zahl", len(rows), len(gaps),
          len({r[5:7] for r in gaps}), sum(r[7] != "" for r in gaps))
    print("Randfälle, Nachbarkacheln geprüft, Lücken am Rand, davon mit gedecktem Nachbar",
          sum(r[-3] > 0 for r in audit), sum(r[-3] for r in audit),
          sum(not r[-4] and r[-3] > 0 for r in audit), sum(not r[-4] and r[-2] > 0 for r in audit))
    print("Je Lückenkachel", Counter(Counter(r[5:7] for r in gaps).values()))


if __name__ == "__main__":
    main()
