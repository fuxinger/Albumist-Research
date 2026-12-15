"""One fixed finish action for the reviewed A133 lean worker; no dispatch or retry."""
import hashlib
import importlib.util
import os
from pathlib import Path
import pwd
import sys

PIN = 'ecd81ec1800c2c4ba903b6c48bafa46813483f43'
if __name__ == '__main__':
    if os.getuid() == 0: sys.exit(75)
    job = Path(pwd.getpwuid(os.getuid()).pw_dir)/'.albumist-oci'/'a133-lean-install-v1'
    p = job/'worker.py'
    if not p.is_file() or p.is_symlink() or p.stat().st_size>262144: sys.exit(75)
    b = p.read_bytes()
    if hashlib.sha1(('blob %d'%len(b)).encode()+b'\0'+b).hexdigest()!=PIN: sys.exit(75)
    spec = importlib.util.spec_from_file_location('a133_worker',p)
    worker = importlib.util.module_from_spec(spec); spec.loader.exec_module(worker)
    try: sys.exit(worker.control('finish'))
    except (OSError,ValueError,worker.Blocked): sys.exit(75)
