"""Check an extracted Thermite V5 package using its local SHA-256 inventory.
This detects damage or local changes. It does not authenticate the publisher.
Requires Python 3.9+ and uses no network or device access.
"""
import hashlib
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
manifest = root / 'SHA256SUMS.txt'


def verify():
    seen = set()
    problems = 0
    for row in manifest.read_text(encoding='utf-8').splitlines():
        digest, name = row.split('  ', 1)
        item = (root / name).resolve()
        if (item in seen or item == manifest or root not in item.parents
                or not name or len(digest) != 64
                or any(c not in '0123456789abcdef' for c in digest)):
            raise ValueError('Malformed inventory row')
        seen.add(item)
        if not item.is_file():
            print('MISSING ', name)
            problems += 1
            continue
        h = hashlib.sha256()
        with item.open('rb') as src:
            for block in iter(lambda: src.read(1024 * 1024), b''):
                h.update(block)
        if h.hexdigest() != digest:
            print('CHANGED ', name)
            problems += 1
    if not seen:
        raise ValueError('No files in inventory')
    print(f'{len(seen)} files checked. {problems} missing or changed.')
    print('Extra files such as local build products are ignored.')
    return 1 if problems else 0


if __name__ == '__main__':
    try:
        sys.exit(verify())
    except (ValueError, OSError) as exc:
        print(f'Could not verify package. {exc}', file=sys.stderr)
        sys.exit(2)
