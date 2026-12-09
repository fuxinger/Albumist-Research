"""Fail-closed offline byte/metadata gate; no inference or rights determination.
Run: python admit.py IMAGE_DIRECTORY [--candidates PATH]
No image content or metadata values are emitted. No network, no writes.
"""
import argparse, hashlib, io, json, pathlib, re, warnings
from PIL import Image, ImageOps

MAX_BYTES = 16 * 1024 * 1024
MAX_PIXELS = 40_000_000

def inspect_bytes(data, expected_sha):
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
        raise ValueError("invalid hash pin")
    if not 0 < len(data) <= MAX_BYTES:
        raise ValueError("byte limit")
    if hashlib.sha256(data).hexdigest() != expected_sha:
        raise ValueError("hash mismatch")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(data)) as im:
            if im.format != "JPEG" or getattr(im, "n_frames", 1) != 1:
                raise ValueError("not single JPEG")
            if im.width * im.height > MAX_PIXELS:
                raise ValueError("pixel limit")
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            exif = im.getexif()
            orientation = exif.get(274, 1)
            if orientation not in range(1, 9):
                raise ValueError("invalid EXIF orientation")
            upright = ImageOps.exif_transpose(im).convert("RGB")
            return {"sha256": expected_sha, "bytes": len(data),
                    "stored_wh": list(im.size), "upright_wh": list(upright.size),
                    "orientation": orientation,
                    "metadata_present": bool(exif or im.info.get("xmp") or im.info.get("iptc") or im.info.get("comment") or im.info.get("icc_profile")),
                    "rgb_sha256": hashlib.sha256(upright.tobytes()).hexdigest(),
                    "status": "byte_verified_review_pending"}

def inspect_path(root, stem, expected_sha):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", stem):
        raise ValueError("invalid stem")
    path = root / (stem + ".jpg")
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing or nonregular image")
    with path.open("rb") as file:
        data = file.read(MAX_BYTES + 1)
    return inspect_bytes(data, expected_sha)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=pathlib.Path)
    parser.add_argument("--candidates", type=pathlib.Path, default=pathlib.Path(__file__).with_name("fruit-candidates.json"))
    args = parser.parse_args()
    candidates = json.loads(args.candidates.read_text(encoding="utf-8"))["fixtures"]
    out = []
    for f in candidates:
        try:
            out.append({"stem": f["stem"], **inspect_path(args.images, f["stem"], f["expectedImageSHA256"])})
        except (ValueError, OSError, SyntaxError, Image.DecompressionBombWarning, Image.DecompressionBombError):
            out.append({"stem": f["stem"], "status": "rejected"})
    print(json.dumps(out, indent=2))
    return int(any(x["status"] == "rejected" for x in out))

if __name__ == "__main__":
    raise SystemExit(main())
