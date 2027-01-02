"""Convert reviewed ZIP_STORED worlds to one flat file per Apple pack + trusted bundle."""
import hashlib, json, re, shutil, stat, sys, zipfile
from pathlib import Path

MAGIC = b"OWPACK01"
PLACES = ["florenz", "san-gimignano", "siena", "zermatt", "kotor"]


def require(ok):
    if not ok:
        raise ValueError("invalid archive, identifier, label or layout")


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def ident(s):
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,62}", s))
    return s


def add_world(source, out, digest):
    with zipfile.ZipFile(source) as z:
        items = [i for i in z.infolist() if not i.is_dir()]
        require(1 <= len(items) <= 2000 and sum(i.file_size for i in items) <= 250_000_000)
        prefix = items[0].filename.split("/")[0] + "/"
        if not all(i.filename.startswith(prefix) for i in items):
            prefix = ""
        seen, files = set(), []
        for i in sorted(items, key=lambda x: x.filename):
            require(i.compress_type == zipfile.ZIP_STORED and not i.flag_bits & 1
                    and i.orig_filename == i.filename and not stat.S_ISLNK(i.external_attr >> 16))
            parts = i.filename.split("/")
            require(all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._ -]{0,199}", p) for p in parts))
            name = i.filename[len(prefix):]
            key = name.lower()
            require(len(name) <= 512 and key.split("/")[0] not in ("verzeichnis.json", "_common.bin")
                    and key not in seen and not any(k.startswith(key+"/") or key.startswith(k+"/") for k in seen))
            seen.add(key)
            if name == "paket.json":
                require(i.file_size <= 262144)
                label = json.loads(z.read(i))
                require(type(label) is dict and type(label.get("nummer")) is int and label["nummer"] >= 1)
            if name == "index.html":
                require(i.file_size > 0)
            h = hashlib.sha256()
            with z.open(i) as f:  # CRC checked by zipfile through EOF
                while chunk := f.read(262144):
                    out.write(chunk)
                    h.update(chunk)
                    digest.update(chunk)
            files.append(dict(name=name, size=i.file_size, sha=h.hexdigest()))
        require({"index.html", "paket.json"} <= {i["name"] for i in files})
        return files


def pack(groups, base, dest):
    require(0 < len(groups) <= 200)
    bundle = dest / "Bundle"
    bundle.mkdir(parents=True)
    shutil.copyfile(base / "common.bin", bundle / "common.bin")
    common = (bundle / "common.bin").read_bytes()
    require(0 < len(common) <= 11_000_000)
    catalog = dict(version=1, common=hashlib.sha256(common).hexdigest(), packs=[])
    total, seen = 0, set()
    for pid, places in sorted(groups.items()):
        require(1 <= len(places) <= 26)
        directory = dest / "Apple" / ident(pid)
        directory.mkdir(parents=True)
        digest, worlds = hashlib.sha256(MAGIC), []
        with (directory / (pid + ".bin")).open("wb") as out:
            out.write(MAGIC)
            for place in sorted(places):
                require(ident(place) not in seen)
                seen.add(place)
                offset = out.tell()
                files = add_world(base / (place + ".zip"), out, digest)
                (bundle / (place + ".json")).write_bytes(encode(files))
                worlds.append(dict(id=place, offset=offset, size=out.tell()-offset))
            size = out.tell()
        catalog["packs"].append(dict(id=pid, size=size, sha=digest.hexdigest(), worlds=worlds))
        total += size
    require(total <= 200_000_000_000)
    (bundle / "_catalog.json").write_bytes(encode(catalog))


def sample(base, count, size):
    base.mkdir(parents=True)
    (base / "common.bin").write_bytes(b"C" * (11_000_000 if size > 1_000_000 else 100))
    places = PLACES + [f"probe-{i}" for i in range(5, count)]
    for place in places:
        label = encode(dict(nummer=8, ort=place, quellen=["synthetisch"]))
        html = ("<!doctype html><title>Probe</title><p>"+place+"</p>").encode()
        with zipfile.ZipFile(base / (place+".zip"), "w") as z:
            z.writestr(zipfile.ZipInfo("welt/index.html"), html)
            z.writestr(zipfile.ZipInfo("welt/paket.json"), label)
            with z.open(zipfile.ZipInfo("welt/data/test.bin"), "w") as f:
                # Not compressible to a tiny artificial download.
                for i in range(0, size-len(html)-len(label), 262144):
                    f.write(hashlib.shake_256(f"{place}/{i}".encode()).digest(
                        min(262144, size-len(html)-len(label)-i)))
    return {"gruppe-a": places} if count > 5 or size > 10000 else {
        "gruppe-a": places[:3], "gruppe-b": places[3:]}


if __name__ == "__main__":
    mode, src, dst = sys.argv[1:]
    base = Path(src)
    if mode in ("mini", "probe", "gross"):
        groups = sample(base, 26 if mode == "gross" else 5, 8000 if mode == "mini" else 39_000_000)
        (base / "gruppen.json").write_bytes(encode(groups))
    else:
        require(mode == "pack")
        groups = json.loads((base / "gruppen.json").read_bytes())
    pack(groups, base, Path(dst))
