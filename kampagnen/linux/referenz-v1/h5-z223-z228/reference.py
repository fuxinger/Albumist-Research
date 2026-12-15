"""Targeted Z223/Z228 oracle; same CLI/result contract as A137, no Swift source.

This wrapper uses the common v1 validator/comparator with independent H5 expectations.
"""
import argparse
import json
from pathlib import Path
import sys

# -I is used by vergleich.py; use the checked-in adjacent modules only.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from h5_z223_z228 import result
from reference import load, compare, MAX_BYTES




def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('fixture',type=Path);p.add_argument('--observed',type=Path);args=p.parse_args()
    def read(path):
        if not path.is_file() or path.is_symlink() or path.stat().st_size>MAX_BYTES:raise ValueError('invalid fixture file')
        return path.read_bytes()
    try:
        raw=read(args.fixture);e=result(load(raw),raw)
        out=compare(raw,read(args.observed),expected=e) if args.observed else e
        print(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as exc:
        print(json.dumps(dict(status='INVALID_OR_UNRESOLVED_INPUT',error=type(exc).__name__)),file=sys.stderr);return 2
    return 1 if out.get('status')=='FINDING' else 0

if __name__=='__main__':sys.exit(main())
