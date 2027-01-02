"""CC BY 4.0, City of Melbourne, 2020 Building Footprints. Python 3."""
import csv
import io
import json
from collections import Counter, defaultdict
from urllib.request import urlopen

URL = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/2020-building-footprints/exports/csv?select=footprint_type,structure_id,roof_type,tier,structure_extrusion"


def count(data):
    ids = defaultdict(set)
    kinds, roofs = Counter(), Counter()
    missing = 0
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"):
        kinds[row["footprint_type"]] += 1
        if row["footprint_type"] != "Structure":
            continue
        roof = row["roof_type"]
        roofs[roof] += 1
        key = row["structure_id"].strip()
        if not key:
            missing += 1
            continue
        ids[key].add(roof)
    single = Counter(next(iter(labels)) for labels in ids.values() if len(labels)==1)
    return dict(bytes=len(data), rows=sum(kinds.values()), footprint_types=kinds,
                structure_rows=roofs, rows_without_id=missing, distinct_ids=len(ids),
                ids_with_one_roof_type=single, ids_with_multiple_types=len(ids)-sum(single.values()))


if __name__ == "__main__":
    with urlopen(URL, timeout=30) as stream:
        raw = stream.read(3000001)
    if len(raw) > 3000000:
        raise ValueError("CSV größer als erwartet")
    print(json.dumps(count(raw), indent=2, sort_keys=True))


def mesh():
    import struct
    import zlib
    import zipfile
    from urllib.request import Request

    url = "https://gis-3dmodelcapture-2020.s3.ap-southeast-2.amazonaws.com/photomesh/OBJ/C4-17.zip"
    end = 319868762

    def get(start, size):
        if not (0 <= start < end and 0 < size <= 524288):
            raise ValueError("Bereich")
        expected = f"{start}-{start+size-1}"
        with urlopen(Request(url, headers={"Range": "bytes="+expected}), timeout=30) as r:
            if r.status != 206 or r.headers["Content-Range"] != f"bytes {expected}/{end}":
                raise ValueError("Bereich nicht bestätigt")
            return r.read(size)

    tail = get(end-524288, 524288)
    with zipfile.ZipFile(io.BytesIO(tail)) as z:
        info = z.getinfo("C4-17/C4-17.obj")
        prefix = get(end-len(tail)+info.header_offset, 262144)
        if prefix[:4] != b"PK\x03\x04" or info.compress_type != zipfile.ZIP_DEFLATED:
            raise ValueError("Unerwartetes Archivformat")
        offset = 30 + sum(struct.unpack_from("<HH", prefix, 26))
        raw = zlib.decompressobj(-15).decompress(prefix[offset:], 4000000)
        points = [list(map(float, s.split()[1:])) for s in raw.splitlines()[:-1] if s.startswith(b"v ")]
        return dict(entries=len(z.infolist()), sample_bytes=len(tail)+len(prefix),
                    obj_bytes=info.file_size, vertices=len(points),
                    xyz_min=list(map(min, zip(*points))), xyz_max=list(map(max, zip(*points))))


if __name__ == "__main__":
    print(json.dumps(mesh(), indent=2))
