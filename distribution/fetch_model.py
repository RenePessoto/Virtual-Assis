"""Download the speech model into models/ and verify every file.

Usage: poetry run python distribution/fetch_model.py

This is the only step that uses the network; VOX itself never downloads anything.
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'models' / 'parakeet-tdt-0.6b-v3-int8'
SOURCE = (
    'https://huggingface.co/csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8'
    '/resolve/1b9656b62082e659d631466eedad15e7fa75b2e0'
)
SHA256 = {
    'encoder.int8.onnx': (
        '75746d7d8c3c386eb12e4a853f97bc821c577f2635aba078777ed3466c5dfd2f'
    ),
    'decoder.int8.onnx': (
        '0222a86147299d4dee90edf95b6d13827edb42ad8b7c9cf0b2582f030937c0b5'
    ),
    'joiner.int8.onnx': (
        'cbd02f3696e9944970111fb439d9c3fd365a80374565f13f2b9c7007d253fc98'
    ),
    'tokens.txt': 'd58544679ea4bc6ac563d1f545eb7d474bd6cfa467f0a6e2c1dc1c7d37e3c35d',
    'bpe.vocab': '41d5e71b3591642eff088151efd7acd4e750124cc0054c8ba9fa3245187a4804',
}


def verify(folder: Path) -> list[str]:
    """Return the names of the files that are missing or different."""
    return [
        name
        for name, expected in SHA256.items()
        if not (folder / name).is_file() or _digest(folder / name) != expected
    ]


def _digest(path: Path) -> str:
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name in verify(FOLDER):
        print(f'Downloading {name}...')
        partial = FOLDER / f'{name}.partial'
        urllib.request.urlretrieve(f'{SOURCE}/{name}', partial)  # noqa: S310 - fixed
        if _digest(partial) != SHA256[name]:
            partial.unlink()
            sys.exit(f'{name}: the hash is not the expected one; file discarded.')
        partial.replace(FOLDER / name)
    print(f'{FOLDER}: verified')


if __name__ == '__main__':
    main()
