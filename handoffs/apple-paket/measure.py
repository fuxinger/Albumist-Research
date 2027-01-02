"""One Linux child per measurement. ru_maxrss in KiB includes Swift runtime."""
import resource, subprocess, sys
from pathlib import Path

program, source, root, mode = sys.argv[1:]
subprocess.run([program, source, root, mode], check=True)
peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024
print("package", next((Path(source)/"Apple").glob("*/*.bin")).stat().st_size,
      "shelf", sum(x.stat().st_size for x in Path(root).rglob("*") if x.is_file()),
      "max RSS", peak, flush=True)
if peak > 50_000_000:
    sys.exit("RSS above 50 MB")
