# PyInstaller recipe for VOX.exe (Windows x64, one folder). Run through build.py.

a = Analysis(['../src/virtual_assis/__main__.py'], pathex=['../src'])
# Encoders for other systems and an unused offline model shipped by SpeechRecognition.
unused = ('flac-linux', 'flac-mac', 'pocketsphinx-data')
a.datas = [item for item in a.datas if not any(name in item[0] for name in unused)]
a.binaries = [item for item in a.binaries if not any(name in item[0] for name in unused)]

exe = EXE(
    PYZ(a.pure),
    a.scripts,
    exclude_binaries=True,
    name='VOX',
    console=True,
    upx=False,
    version='version_info.txt',
)
COLLECT(exe, a.binaries, a.datas, upx=False, name='VOX')
