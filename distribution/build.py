"""Build VOX.exe and its SHA-256 manifest into dist/.

Usage: poetry run python distribution/build.py

The speech model must have been downloaded with fetch_model.py.
"""

import hashlib
import shutil
import sys
from pathlib import Path

import PyInstaller.__main__
from fetch_model import FOLDER, SHA256, verify

from virtual_assis import __version__

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    target = ROOT / 'dist' / f'VOX-{__version__}-win-x64'
    if target.exists():
        sys.exit(f'{target} already exists; move it away before building again.')
    if wrong := verify(FOLDER):
        sys.exit(f'Run fetch_model.py first. Missing or different: {wrong}')

    PyInstaller.__main__.run(
        [
            str(ROOT / 'distribution' / 'VOX.spec'),
            '--noconfirm',
            f'--distpath={ROOT / "build" / "dist"}',
            f'--workpath={ROOT / "build" / "work"}',
        ]
    )
    target.parent.mkdir(exist_ok=True)
    (ROOT / 'build' / 'dist' / 'VOX').rename(target)
    shutil.copy2(ROOT / 'distribution' / 'NOTICE.txt', target)
    shutil.copy2(ROOT / 'docs' / 'MANUAL_TEST.md', target)
    model = target / 'models' / FOLDER.name
    model.mkdir(parents=True)
    for name in SHA256:
        shutil.copy2(FOLDER / name, model)

    files = sorted(path for path in target.rglob('*') if path.is_file())
    lines = [
        f'{hashlib.sha256(path.read_bytes()).hexdigest()}  '
        f'{path.relative_to(target.parent).as_posix()}\n'
        for path in files
    ]
    manifest = target.parent / f'{target.name}.sha256'
    manifest.write_text(''.join(lines), encoding='utf-8', newline='\n')
    print(f'{target / "VOX.exe"}\n{manifest} ({len(files)} files)')


if __name__ == '__main__':
    main()
