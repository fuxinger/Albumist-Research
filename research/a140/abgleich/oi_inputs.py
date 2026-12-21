"""Identify local A140 CSVs by content. Never report filenames or image IDs."""
import argparse
import hashlib
import json
from pathlib import Path

# research/a140/count_album_labels.py at 8f4e6f737484d0041e947d98b51c519ff9417d57
PINS = {
 'oidv7-class-descriptions.csv':'84a4373a0efb7fd6d93fe19b0e7ceb6c1b855c233d13b9b78a9a33655c9fdce3',
 'oidv7-val-annotations-human-imagelabels.csv':'92ddbdfceb3626e044df5e89100b24f6c22a79c1888a4bddd00a6f231d86d56a',
 'validation-annotations-bbox.csv':'d8bbd59410af14835d7733165a7bb8a3f0213981b22dd5077b0b9f7878991ff2',
 'oidv7-test-annotations-human-imagelabels.csv':'917d3ca8c0a2e09d652fb3148e9264df6117bfcaccf425a60a29b23269487953',
 'test-annotations-bbox.csv':'fe22e579b9453875601576859d14ef3304058165de139c66b725e599202bd7b1'
}

CLASS = 'oidv7-class-descriptions.csv'
SPLITS = {
    'validation': {CLASS, 'validation-annotations-bbox.csv', 'oidv7-val-annotations-human-imagelabels.csv'},
    'test': {CLASS, 'test-annotations-bbox.csv', 'oidv7-test-annotations-human-imagelabels.csv'},
}


def identify(paths):
    by_digest = {v: k for k, v in PINS.items()}
    files, positions = {}, {}
    unknown = duplicates = 0
    seen = set()
    for position, path in enumerate(paths, 1):
        if path.is_symlink() or not path.is_file():
            raise ValueError('expected a regular file')
        stat = path.stat()
        key = (stat.st_dev, stat.st_ino)
        if key in seen:
            continue
        seen.add(key)
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        name = by_digest.get(digest)
        if name is None:
            unknown += 1
        elif name in files:
            duplicates += 1
        else:
            files[name] = path
            positions[name] = position
    return files, dict(input_positions=positions, matched=sorted(files), missing=sorted(PINS.keys() - files.keys()),
                       unknown=unknown, duplicates=duplicates,
                       inputs_complete={k: v <= files.keys() for k, v in SPLITS.items()},
                       qualified_groups=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', nargs='+', type=Path)
    args = parser.parse_args()
    _, result = identify(args.csv)
    print(json.dumps(result, indent=2))
    return int(bool(result['missing']))


if __name__ == '__main__':
    raise SystemExit(main())
