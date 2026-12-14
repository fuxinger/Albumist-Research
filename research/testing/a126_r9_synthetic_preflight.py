#!/usr/bin/env python3
"""R9 local synthetic film-filter preflight, report-only; no photos, no external jobs."""
import re
import subprocess

W, H, FPS = 160, 90, 10

def synthetic():
    frames = []
    for i in range(80):
        if 20 <= i < 35:
            frame = bytes([0]) * (W * H)
        else:
            k = 35 if 35 <= i < 55 else i
            frame = bytes(45 + ((x*3 + y*5 + k*17) % 180)
                          for y in range(H) for x in range(W))
        frames.append(frame)
    return b"".join(frames)

def main():
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-f", "rawvideo", "-pix_fmt", "gray",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-vf", "blackdetect=d=0.5:pix_th=0.1:pic_th=0.98,freezedetect=n=-50dB:d=1",
           "-f", "null", "-"]
    result = subprocess.run(cmd, input=synthetic(), capture_output=True, timeout=20, check=True)
    log = result.stderr.decode()
    black = [tuple(map(float, m)) for m in re.findall(
        r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", log)]
    starts = list(map(float, re.findall(r"lavfi\.freezedetect\.freeze_start: ([\d.]+)", log)))
    ends = list(map(float, re.findall(r"lavfi\.freezedetect\.freeze_end: ([\d.]+)", log)))
    freeze = list(zip(starts, ends))
    assert black == [(2.0, 3.5, 1.5)], black
    assert len(starts) == len(ends) and freeze == [(2.0, 3.5), (3.5, 5.5)], freeze
    # Black and freeze overlap; do not count as two independent defects.
    # A deliberate still image is not a defect without the expected scene/transition contract.
    print("black:", black, "freeze candidates:", freeze)
    print("PASS synthetic preflight; report only, not a product quality or film gate.")

if __name__ == "__main__":
    main()
