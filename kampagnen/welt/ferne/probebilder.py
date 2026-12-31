"""Drei öffentliche Kamerabeispiele aus einem erzeugten Fernsicht-Paket."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from fernsicht import EARTH_M, blend, coordinates, globe, sample, to_linear, to_srgb
from kamera import FIELD_DEG, rayleigh_column

EXAMPLES = (
    ("alpen-160km", 160, 0, (46.65, 10.00), True),
    ("mittelmeer-3000km", 3000, 0, (37.5, 16.0), False),
    ("pazifik-5000km", 5000, 25, (25.0, 179.0), False),
)


def image_pixels(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def window_layer(rgb, points, meta, layer):
    center, along, across = (np.array(meta[key]) for key in ("center_xyz", "x_axis_xyz", "y_axis_xyz"))
    cosine = points @ center
    theta = np.arccos(np.clip(cosine, -1, 1))
    scale = EARTH_M / np.maximum(np.sinc(theta / np.pi), 1e-8)
    x, y = scale * (points @ along), scale * (points @ across)
    xmin, ymin, xmax, ymax = meta["bounds_m"]
    u, v = (x - xmin) / (xmax - xmin), (y - ymin) / (ymax - ymin)
    sampled = sample(layer, np.clip(v, 0, 1) * 180 - 90,
                     np.clip(u, 1e-9, 1 - 1e-9) * 360 - 180)
    distance_to_edge = np.minimum.reduce((u, v, 1 - u, 1 - v))
    return blend(rgb, sampled / 255, distance_to_edge / 0.15, 1, 0)


def render(earth, window, height_km, pitch_deg, location, use_window):
    width, height = 402, 874
    focal = height / (2 * np.tan(np.deg2rad(FIELD_DEG / 2)))
    right = (np.arange(width)[None, :] + 0.5 - width / 2) / focal
    pitch = np.deg2rad(pitch_deg)
    normal = globe(location)
    lon = np.deg2rad(location[1])
    east = np.array([-np.sin(lon), np.cos(lon), 0])
    north = np.cross(normal, east)
    forward = np.sin(pitch) * north - np.cos(pitch) * normal
    above = np.cos(pitch) * north + np.sin(pitch) * normal
    altitude = height_km * 1000
    radius = EARTH_M + altitude
    out = np.empty((height, width, 3), dtype=np.uint8)
    for top in range(0, height, 32):
        bottom = min(top + 32, height)
        up = (height / 2 - np.arange(top, bottom)[:, None] - 0.5) / focal
        rays = forward + right[..., None] * east + up[..., None] * above
        rays /= np.linalg.norm(rays, axis=-1, keepdims=True)
        direction = rays @ normal
        discriminant = (radius * direction)**2 - altitude * (radius + EARTH_M)
        ground = (direction < 0) & (discriminant >= 0)
        distance = -radius * direction - np.sqrt(np.maximum(discriminant, 0))
        points = (radius * normal + distance[..., None] * rays) / EARTH_M
        colour = sample(earth, *coordinates(points)) / 255
        if use_window:
            colour = window_layer(colour, points, *window)
        rgb = np.where(ground[..., None], to_linear(colour), [0.002, 0.004, 0.009])
        column = rayleigh_column(altitude, direction, samples=48)
        beta = 1.15e-5 * (550 / np.array([650, 550, 450]))**4
        transmit = np.exp(-column[..., None] * beta)
        shaded = to_srgb(rgb * transmit + (1 - transmit) * [0.20, 0.35, 0.60])
        out[top:bottom] = np.rint(shaded * 255).astype(np.uint8)
    return Image.fromarray(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.pack / "manifest.json").read_text(encoding="utf-8"))
    earth = image_pixels(args.pack / manifest["world"]["colour"])
    leg = next(item for item in manifest["legs"] if item["mode"] == "cruise")
    window = leg, image_pixels(args.pack / leg["colour"])
    args.output.mkdir(parents=True, exist_ok=True)
    for name, height, pitch, location, use_window in EXAMPLES:
        image = render(earth, window, height, pitch, location, use_window)
        image.save(args.output / (name + ".jpg"), quality=86, optimize=True)


if __name__ == "__main__":
    main()
