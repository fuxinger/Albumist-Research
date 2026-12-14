#!/usr/bin/env python3
"""Local, read-only preflight of existing Albumist synthetic UI log artifacts.

No network, no CI trigger, no ZIP extraction, no film decryption. Produces a
manifest only; optional JPEG output is local and must not be committed.
The caller verifies test-data permission and run/commit metadata first.
"""
import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re
import zipfile

LOGS = ("build-log.txt", "screen-images-de.txt", "ui-tests-out.txt")
MARKER = re.compile(rb"\bPREVIEW_JPEG ([A-Za-z0-9][A-Za-z0-9_-]{0,159}) (\d{1,4})/(\d{1,4}) ([A-Za-z0-9+/=]+)\s*$")
MAX_LOG = 64 * 1024 * 1024
MAX_IMAGE = 8 * 1024 * 1024


def parse(data):
    groups, malformed = {}, 0
    for line in data.splitlines():
        if b"PREVIEW_JPEG " not in line:
            continue
        m = MARKER.search(line)
        if not m:
            malformed += 1
            continue
        name, number, total, chunk = m.groups()
        name, number, total = name.decode(), int(number), int(total)
        group = groups.setdefault(name, {"total": total, "chunks": {}, "error": None})
        if not 1 <= number <= total <= 1024 or total != group["total"] or number in group["chunks"]:
            group["error"] = "ambiguous or invalid chunks"
        else:
            group["chunks"][number] = chunk
    rows, images = [], {}
    for name, g in sorted(groups.items()):
        row = {"name": name, "expected_chunks": g["total"], "received_chunks": len(g["chunks"])}
        error = g["error"]
        if not error and len(g["chunks"]) != g["total"]:
            error = "missing chunks"
        if not error and sum(map(len, g["chunks"].values())) > MAX_IMAGE * 4 // 3 + 4:
            error = "image exceeds size bound"
        if not error:
            try:
                image = base64.b64decode(b"".join(g["chunks"][i] for i in range(1, g["total"] + 1)), validate=True)
                if len(image) > MAX_IMAGE or not image.startswith(b"\xff\xd8") or not image.endswith(b"\xff\xd9"):
                    error = "invalid JPEG envelope"
                else:
                    row.update(bytes=len(image), sha256=hashlib.sha256(image).hexdigest())
                    images[name] = image
            except (binascii.Error, ValueError):
                error = "invalid base64"
        row.update(status="rejected" if error else "envelope-ok", error=error)
        rows.append(row)
    return rows, images, malformed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--run", required=True, type=int)
    p.add_argument("--artifact", required=True, type=int)
    p.add_argument("--head", required=True)
    p.add_argument("--synthetic-confirmed", action="store_true", required=True)
    p.add_argument("--output", type=Path, required=True, help="New local directory; never a repo or public location")
    p.add_argument("--local-jpegs", action="store_true")
    a = p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", a.head) or min(a.run, a.artifact) <= 0:
        p.error("exact commit SHA and positive run/artifact IDs required")
    if a.archive.stat().st_size > 256 * 1024 * 1024:
        p.error("archive exceeds size bound")
    a.output.mkdir(parents=True, exist_ok=False)
    manifest = {"run": a.run, "artifact": a.artifact, "head_asserted_by_caller": a.head,
                "archive_sha256": hashlib.sha256(a.archive.read_bytes()).hexdigest(), "logs": []}
    with zipfile.ZipFile(a.archive) as z:
        for name in LOGS:
            matches = [i for i in z.infolist() if i.filename == name]
            if not matches:
                continue
            if len(matches) != 1 or matches[0].file_size > MAX_LOG:
                raise ValueError(f"ambiguous or oversized log: {name}")
            data = z.read(matches[0])
            rows, images, malformed = parse(data)
            manifest["logs"].append({"log": name, "sha256": hashlib.sha256(data).hexdigest(),
                                     "malformed_markers": malformed, "images": rows})
            if a.local_jpegs:
                folder = a.output / name.removesuffix(".txt")
                folder.mkdir()
                for key, image in images.items():
                    (folder / (key + ".jpg")).write_bytes(image)
    if not manifest["logs"]:
        raise ValueError("no recognized test logs")
    (a.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for log in manifest["logs"]:
        ok = sum(r["status"] == "envelope-ok" for r in log["images"])
        print(f'{log["log"]}: {ok}/{len(log["images"])} JPEG envelopes; malformed markers: {log["malformed_markers"]}')
    # Rejected/absent evidence is never a successful complete preflight.
    return int(any(not log["images"] or log["malformed_markers"] or any(r["status"] != "envelope-ok" for r in log["images"]) for log in manifest["logs"]))


if __name__ == "__main__":
    raise SystemExit(main())
