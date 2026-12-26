"""Download the public models and speech sets used here, with their hashes checked.

Usage: python fetch.py          download, check and extract what is missing
       python fetch.py --check  only check the files already downloaded

Everything goes to .local/, which Git ignores. This is the only script here that uses
the network, and it only downloads.
"""

import csv
import hashlib
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

from common import HERE, LOCAL


def digest(path: Path) -> str:
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def extract(archive: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    if archive.suffix == '.zip':
        with zipfile.ZipFile(archive) as file:
            file.extractall(target)  # noqa: S202 - known hash
    else:
        with tarfile.open(archive) as file:
            file.extractall(target, filter='data')


def main(only_check: bool) -> None:
    failed = 0
    with (HERE / 'data' / 'sources.csv').open(encoding='utf-8') as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        path = LOCAL / row['file']
        part = path.with_name('part_' + path.name)
        new = not path.exists()
        if new:
            if only_check:
                print('missing', row['file'])
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(row['url'], part)  # noqa: S310 - https list
        good = digest(part if new else path) == row['sha256']
        failed += not good
        if good and new:
            if row['extract_to']:
                extract(part, LOCAL / row['extract_to'])
            part.replace(path)  # last: if interrupted, the next run starts it again
        print('ok' if good else 'WRONG HASH', row['file'], flush=True)
    if failed:
        sys.exit(f'{failed} files differ from the ones used in the experiment')


if __name__ == '__main__':
    main('--check' in sys.argv)
