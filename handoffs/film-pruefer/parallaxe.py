"""Eigenständige Gegenprobe mit zwei Tiefenebenen. Die Testbilder entstehen nur im RAM."""

import cv2 as cv
import numpy as np


def bewegung(anzahl=180):
    rng = np.random.default_rng(54002)
    h, w = 720, 332

    def lage():
        y = rng.integers(30, 200, (h, w + 6 * anzahl, 3), dtype="B")
        y = cv.GaussianBlur(y, (7, 7), 1.2)
        for i in range(260):
            x = int(rng.integers(0, y.shape[1]))
            j = int(rng.integers(0, h))
            cv.rectangle(y, (x, j), (x + 40, j + 32), (49, 72, 108), -1)
            cv.line(y, (x, j), (x + 40, j), (155, 160, 169), 2)
        return y

    fern, nah = lage(), lage()
    for i in range(anzahl):
        a = fern[:, i : i + w].copy()
        grenze = 405
        a[grenze:] = nah[grenze:, 5 * i : 5 * i + w]
        a[:128] = (221, 195, 160)
        yield a


def zaun():
    for i, x in enumerate(bewegung()):
        for n in range(6):
            j = (n * 103 - 8 * i) % 618 - 62
            cv.rectangle(x, (j, 170 + (n % 3) * 70), (j + 28, 719), (33, 39, 45), -1)
            cv.line(x, (j + 2, 170 + (n % 3) * 70), (j + 2, 719), (190, 193, 201), 2)
        yield x


if __name__ == "__main__":
    from film_pruefen import analyse
    from collections import Counter

    for folge in (bewegung, zaun):
        ergebnis = analyse(folge(), np.arange(180) / 60, 60)
        print(
            folge.__name__,
            Counter(e["messung"] for e in ergebnis["funde"]),
            ergebnis["maxima"]["detail"],
        )
