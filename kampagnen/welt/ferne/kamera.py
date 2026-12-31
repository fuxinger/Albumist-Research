"""Kugelgeometrie für Bildausschnitt und eine kleine Dunst-LUT."""

import math
import numpy as np

from fernsicht import EARTH_M

WIDTH, HEIGHT = 1206, 2622
FIELD_DEG = 30


def ray_point(altitude, pitch_deg, x, y):
    pitch = math.radians(pitch_deg)
    focal = HEIGHT / (2 * math.tan(math.radians(FIELD_DEG / 2)))
    forward = np.array([0, math.sin(pitch), -math.cos(pitch)])
    up = np.array([0, math.cos(pitch), math.sin(pitch)])
    direction = forward + x / focal * np.array([1, 0, 0]) + y / focal * up
    direction /= np.linalg.norm(direction)
    camera = np.array([0, 0, EARTH_M + altitude])
    dot = float(direction @ camera)
    discriminant = dot * dot - altitude * (2 * EARTH_M + altitude)
    if dot >= 0 or discriminant < 0:
        return None
    return camera + (-dot - math.sqrt(discriminant)) * direction


def surface_distance(a, b):
    if a is None or b is None:
        return None
    # Normieren vor Kreuz- und Skalarprodukt.
    a, b = a / EARTH_M, b / EARTH_M
    return EARTH_M * math.atan2(np.linalg.norm(np.cross(a, b)), float(a @ b))


def metrics(altitude, pitch_deg):
    radius = EARTH_M + altitude
    tangent_deg = math.degrees(math.asin(EARTH_M / radius))
    focal = HEIGHT / (2 * math.tan(math.radians(FIELD_DEG / 2)))
    tangent_y = focal * math.tan(math.radians(tangent_deg - pitch_deg))
    bottom, top = -HEIGHT / 2, HEIGHT / 2
    if tangent_y <= bottom:
        raise ValueError("Die Blickrichtung zeigt vollständig über den Horizont")
    last = min(top, tangent_y)
    rows = (bottom + 0.5, 0, last - 1.5)
    scales = []
    for y in rows:
        horizontal = surface_distance(ray_point(altitude, pitch_deg, -0.5, y),
                                      ray_point(altitude, pitch_deg, 0.5, y))
        vertical = surface_distance(ray_point(altitude, pitch_deg, 0, y - 0.5),
                                    ray_point(altitude, pitch_deg, 0, y + 0.5))
        scales.append((horizontal, vertical))
    center_width = surface_distance(ray_point(altitude, pitch_deg, -WIDTH / 2, 0),
                                    ray_point(altitude, pitch_deg, WIDTH / 2, 0))
    view_length = surface_distance(ray_point(altitude, pitch_deg, 0, bottom),
                                   ray_point(altitude, pitch_deg, 0, min(top, tangent_y - 1e-6)))
    return (center_width, view_length, scales, tangent_y <= top,
            EARTH_M * math.acos(EARTH_M / radius), math.sqrt(altitude * (radius + EARTH_M)))


def rayleigh_column(altitude_m, radial_cosine, samples=96):
    """Unnormierte optische Säule in Metern bis Oberkante oder Boden.

    Gleichmäßig in der Atmosphäre abtasten, damit Kamerahöhe die
    Integrationsauflösung nicht verschlechtert. Radialcosinus: +1 oben.
    """
    radius = EARTH_M + np.asarray(altitude_m, dtype=float)
    cosine = np.asarray(radial_cosine, dtype=float)
    if np.any(radius < EARTH_M) or np.any(np.abs(cosine) > 1):
        raise ValueError("Höhe oder Richtung außerhalb der Geometrie")
    atmosphere = EARTH_M + 80_000
    along = radius * cosine
    impact2 = radius * radius * (1 - cosine * cosine)
    hit = (impact2 <= atmosphere**2) & ((along < 0) | (radius <= atmosphere))
    shell = np.sqrt(np.maximum(0, atmosphere**2 - impact2))
    enter = np.maximum(0, -along - shell)
    exit = np.maximum(enter, -along + shell)
    ground = (impact2 < EARTH_M**2) & (along < 0)
    ground_entry = -along - np.sqrt(np.maximum(0, EARTH_M**2 - impact2))
    exit = np.where(ground, np.maximum(enter, np.minimum(exit, ground_entry)), exit)
    length = np.where(hit, exit - enter, 0)
    t = enter[..., None] + length[..., None] * (np.arange(samples) + 0.5) / samples
    altitude = np.sqrt(np.maximum(0, impact2[..., None] + (along[..., None] + t)**2)) - EARTH_M
    return length * np.exp(-np.maximum(altitude, 0) / 8_000).mean(axis=-1)


if __name__ == "__main__":
    for height_km in (5000, 3000, 240, 160, 80):
        for degrees in (0, 10, 25, 33):
            w, span, pixels, horizon, distance, direct = metrics(height_km * 1000, degrees)
            scale = lambda m: "Himmel" if m is None else f"{m:.0f}"
            km = lambda m: "–" if m is None else f"{m / 1000:.0f}"
            pair = " / ".join(f"{scale(x)}×{scale(y)}" for x, y in pixels)
            print(f"| {height_km} | {degrees}° | {km(w)} × {km(span)} | {pair} | {km(distance)} / {km(direct)} | {'ja' if horizon else 'nein'} |")
