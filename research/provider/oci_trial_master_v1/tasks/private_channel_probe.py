"""Read-only proof of private pinned task execution; no resource changes."""
import os
from pathlib import Path
import sys
import oci
import dulwich
assert os.getuid()!=0
assert (Path.home()/".albumist-oci"/"telemetry.py").is_file()
assert oci.__version__=="2.194.0"
print("PRIVATE_CHANNEL_PROBE_OK")
