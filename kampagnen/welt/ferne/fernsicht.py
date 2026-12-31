"""Offline-Paket aus globalen, nordorientierten WGS84-Rastern bauen."""

import argparse
from dataclasses import dataclass
from io import BytesIO
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

EARTH_M = 6_371_000.0
MAX_LEG_M = 310_000
WORLD_LIMIT = 15_000_000
TRIP_LIMIT = 5_000_000


def globe(latlon):
    lat, lon = np.deg2rad(latlon)
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def coordinates(unit):
    lat = np.rad2deg(np.arctan2(unit[..., 2], np.hypot(unit[..., 0], unit[..., 1])))
    lon = np.rad2deg(np.arctan2(unit[..., 1], unit[..., 0]))
    return lat, lon


@dataclass(frozen=True)
class Window:
    center: np.ndarray
    along: np.ndarray
    across: np.ndarray
    half_length_m: float
    half_width_m: float
    distance_m: float

    def grid(self, width, height, start, stop):
        x = ((np.arange(width) + 0.5) * 2 / width - 1) * self.half_length_m
        y = (1 - (np.arange(start, stop) + 0.5) * 2 / height) * self.half_width_m
        theta = np.hypot(x[None, :], y[:, None]) / EARTH_M
        tangent = x[None, :, None] * self.along + y[:, None, None] * self.across
        points = np.cos(theta)[..., None] * self.center + np.sinc(theta / np.pi)[..., None] * tangent / EARTH_M
        return coordinates(points)


def trip_window(start, end):
    """Azimutal äquidistant am Streckenmittelpunkt, x zum Ziel."""
    first, last = globe(start), globe(end)
    angle = math.atan2(np.linalg.norm(np.cross(first, last)), np.dot(first, last))
    distance = angle * EARTH_M
    if distance >= MAX_LEG_M:
        return None
    center = first + last
    center /= np.linalg.norm(center)
    along = last - first
    if distance < 1e-5:
        lon = math.radians(start[1])
        along = np.array([-math.sin(lon), math.cos(lon), 0])
    else:
        along /= np.linalg.norm(along)
    return Window(center, along, np.cross(center, along), distance / 2 + 300_000, 170_000, distance)


def global_grid(width, height, start, stop):
    lat = 90 - (np.arange(start, stop)[:, None] + 0.5) * 180 / height
    lon = (np.arange(width)[None, :] + 0.5) * 360 / width - 180
    return lat, lon


def sample(source, lat, lon):
    """Bilinear an Pixelzentren. NaN ist eine Lücke, keine Meereshöhe."""
    height, width = source.shape[:2]
    x = (np.remainder(lon + 180, 360) * width / 360) - 0.5
    y = np.clip((90 - lat) * height / 180 - 0.5, 0, height - 1)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    dx, dy = x - i, y - j
    if source.ndim == 3:
        dx, dy = dx[..., None], dy[..., None]
    top = source[j, i % width]
    top_right = source[j, (i + 1) % width]
    bottom = source[np.minimum(j + 1, height - 1), i % width]
    bottom_right = source[np.minimum(j + 1, height - 1), (i + 1) % width]
    result = np.zeros_like(top, dtype=np.float32)
    for data, weight in ((top, (1 - dx) * (1 - dy)), (top_right, dx * (1 - dy)),
                         (bottom, (1 - dx) * dy), (bottom_right, dx * dy)):
        result += np.where(weight == 0, 0, data * weight)
    return result


def to_linear(rgb):
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def to_srgb(rgb):
    rgb = np.clip(rgb, 0, 1)
    return np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)


def colour_match(far, near, valid):
    """Robuster RGB-Abgleich aus demselben, unverschatteten Landstreifen."""
    mask = np.asarray(valid, dtype=bool) & np.isfinite(far).all(axis=-1) & np.isfinite(near).all(axis=-1)
    if mask.sum() < 32:
        raise ValueError("Zu wenig vergleichbare Landpixel für den Farbabgleich")
    f10, f50, f90 = np.percentile(to_linear(far[mask]), [10, 50, 90], axis=0)
    n10, n50, n90 = np.percentile(to_linear(near[mask]), [10, 50, 90], axis=0)
    span = f90 - f10
    gain = np.clip(np.divide(n90 - n10, span, out=np.ones_like(span), where=span > 0.02), 0.7, 1.4)
    return gain, np.clip(n50 - gain * f50, -0.15, 0.15)


def blend(far, near, near_weight, gain, bias):
    t = np.clip(near_weight, 0, 1)[..., None]
    t = t * t * (3 - 2 * t)
    matched = np.clip(to_linear(far) * gain + bias, 0, 1)
    return to_srgb(matched * (1 - t) + to_linear(near) * t)


def seam_jump(image, column, valid=None):
    """95. Perzentil des zusätzlichen linearen RGB-Sprungs am Übergang."""
    if not 2 <= column <= image.shape[1] - 2:
        raise ValueError("Am Rand fehlen Nachbarpixel für den Vergleich")
    delta = np.max(np.abs(np.diff(to_linear(image), axis=1)), axis=-1)
    jump = np.maximum(0, delta[:, column - 1] - np.maximum(delta[:, column - 2], delta[:, column]))
    if valid is not None:
        jump = jump[np.asarray(valid, dtype=bool).reshape(jump.shape)]
    if not jump.size:
        raise ValueError("Keine geeigneten Vergleichspixel")
    return float(np.percentile(jump, 95))


def colour_image(source, grid, width, height):
    out = np.empty((height, width, 3), dtype=np.uint8)
    for start in range(0, height, 64):
        stop = min(height, start + 64)
        out[start:stop] = np.rint(np.clip(sample(source, *grid(width, height, start, stop)), 0, 255))
    return Image.fromarray(out)


def elevation_image(source, grid, width, height):
    out = np.zeros((height, width), dtype=np.uint16)
    for start in range(0, height, 64):
        stop = min(height, start + 64)
        metres = sample(source, *grid(width, height, start, stop))
        finite = np.isfinite(metres)
        if np.any(np.abs(metres[finite]) > 32767):
            raise ValueError("Höhe liegt außerhalb des PNG-Bereichs")
        out[start:stop][finite] = np.rint(metres[finite]).astype(np.int32) + 32768
    return Image.fromarray(out)


def encoded(image, format_name, **options):
    data = BytesIO()
    image.save(data, format=format_name, **options)
    return data.getvalue()


def tile(name, color, height, grid, width, rows, quality, info):
    image = encoded(colour_image(color, grid, width, rows), "JPEG", quality=quality, optimize=True)
    height_w, height_h = width // 4, rows // 4
    elevation = encoded(elevation_image(height, grid, height_w, height_h), "PNG", optimize=True)
    files = {f"{name}.jpg": image, f"{name}-height.png": elevation}
    meta = dict(info, colour=f"{name}.jpg", height=f"{name}-height.png",
                colour_pixels=[width, rows], height_pixels=[height_w, height_h],
                bytes={k: len(v) for k, v in files.items()})
    return meta, files


def validate_places(places):
    pos = np.asarray(places, dtype=float)
    if pos.ndim != 2 or pos.shape[1] != 2 or not len(pos) or not np.isfinite(pos).all():
        raise ValueError("Erwartet: Liste endlicher [Breite, Länge]-Paare")
    if np.any(np.abs(pos[:, 0]) > 90) or np.any(np.abs(pos[:, 1]) > 180):
        raise ValueError("Ungültige Koordinaten")
    return pos


def build(places, color, height, output):
    pos = validate_places(places)
    if color.ndim != 3 or color.shape[-1] != 3 or color.dtype != np.uint8 or height.ndim != 2:
        raise ValueError("RGB uint8 und ein zweidimensionales Höhenraster in Metern erwartet")
    if any(w != 2 * h or h < 2 for h, w in (color.shape[:2], height.shape)):
        raise ValueError("Quellen müssen die ganze Erde in equirektangularen 2:1-Rastern abdecken")
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    legs = [trip_window(a, b) for a, b in zip(pos[:-1], pos[1:])]
    manifest = dict(version=1, earth_m=EARTH_M, height_encoding={"missing": 0, "offset_m": 32768},
                    pixel_centers=True, row_order="north-to-south or positive-to-negative local y")
    with TemporaryDirectory(prefix=".fernsicht-", dir=output.parent) as work:
        stage = Path(work) / "pack"
        stage.mkdir()
        world, earth = tile("earth", color, height, global_grid, 4096, 2048, 84,
                            {"projection": "equirectangular", "bbox_lonlat": [-180, -90, 180, 90]})
        if sum(map(len, earth.values())) > WORLD_LIMIT:
            raise ValueError("Weltpaket überschreitet 15 MB")
        manifest["world"] = world
        for path, data in earth.items():
            (stage / path).write_bytes(data)
        for width, quality in ((1024, 85), (768, 82), (512, 78), (256, 74), (128, 69)):
            for path in stage.glob("leg-*"):
                path.unlink()
            used = 0
            windows = []
            for i, window in enumerate(legs):
                if window is None:
                    windows.append({"leg": i, "mode": "jump"})
                    continue
                info = dict(leg=i, mode="cruise", projection="azimuthal-equidistant", distance_m=window.distance_m,
                            center_xyz=window.center.tolist(), x_axis_xyz=window.along.tolist(),
                            y_axis_xyz=window.across.tolist(), bounds_m=[-window.half_length_m, -window.half_width_m,
                                                                         window.half_length_m, window.half_width_m])
                meta, files = tile(f"leg-{i:03}", color, height, window.grid, width, width // 2, quality, info)
                used += sum(map(len, files.values()))
                if used > TRIP_LIMIT:
                    break
                windows.append(meta)
                for path, data in files.items():
                    (stage / path).write_bytes(data)
            manifest.update(legs=windows, trip_bytes=used, world_bytes=sum(map(len, earth.values())))
            index = (json.dumps(manifest, indent=2, allow_nan=False) + "\n").encode()
            if len(windows) == len(legs) and used + len(index) <= TRIP_LIMIT:
                break
        else:
            raise ValueError("Reise passt selbst mit der kleinsten Auflösung nicht in 5 MB")
        (stage / "manifest.json").write_bytes(index)
        if output.exists():
            raise FileExistsError(output)
        stage.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--places", required=True, type=Path, help="JSON [[lat, lon], ...]")
    parser.add_argument("--color", required=True, type=Path, help="Globales 2:1-RGB-Bild, Norden oben")
    parser.add_argument("--height", required=True, type=Path, help="Globales 2:1-NPY, signed Meter, NaN für Lücken")
    parser.add_argument("--output", required=True, type=Path, help="Neues Verzeichnis")
    args = parser.parse_args()
    with Image.open(args.color) as image:
        color = np.asarray(image.convert("RGB"))
    elevation = np.load(args.height, mmap_mode="r", allow_pickle=False)
    build(json.loads(args.places.read_text(encoding="utf-8")), color, elevation, args.output)


if __name__ == "__main__":
    main()
