"""Build VOX.exe and its SHA-256 manifest into dist/.

Usage: poetry run python distribution/build.py
"""

import hashlib
import sys
from pathlib import Path

import PyInstaller.__main__

from virtual_assis import __version__

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    target = ROOT / 'dist' / f'VOX-{__version__}-win-x64'
    if target.exists():
        sys.exit(f'{target} already exists; move it away before building again.')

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
