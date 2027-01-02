"""Vergleich OAM VN-07-2024 und DSM-VN-2024 in Mexiko. Benötigt luftprobe.py."""
import numpy as np
from luftprobe import probe

base = "https://oin-hotosm-temp.s3.us-east-1.amazonaws.com/"
rgb = base + "66b57a1a7f12df0001cdd078/0/66b57a1a7f12df0001cdd079.tif"
dsm = base + "66b6b7297f12df0001cdd0b3/0/66b6b7297f12df0001cdd0b4.tif"


def profile(a, b):
    # Querschnitte quer zur westlichen hellen Überdachung.
    for y, start in [(64,144), (256,128), (384,112)]:
        print("y", y)
        for x in (start-48,start,start+48,start+96,start+192):
            region = np.s_[y-16:y+16,x:x+16]
            print(x, round(float(np.median(b[region])),3), np.median(a[region], axis=(0,1)))


if __name__ == "__main__":
    profile(probe(rgb, 13, 15)[1], probe(dsm, 13, 15)[1])
