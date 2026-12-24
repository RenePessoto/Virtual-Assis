"""Starting, stopping and failing in a way the user can understand."""

import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
from packaging.version import Version

import virtual_assis
from virtual_assis import app
from virtual_assis.core.ports import MicrophoneUnavailableError

ROOT = Path(__file__).parents[2]


@pytest.fixture
def start(monkeypatch, capsys):
    """Run main() with arguments and a fake microphone listener."""

    def _start(listen, *arguments):
        class Listener:
            def __init__(self, transcribe):
                pass

            def listen(self, on_ready):
                return listen()

        monkeypatch.setattr(app, 'MicrophoneListener', Listener)
        monkeypatch.setattr(app, 'load_recognizer', lambda: lambda samples: '')
        code = app.main([*arguments])
        return code, capsys.readouterr()

    return _start


def failing(error):
    def listen():
        raise error

    return listen


def test_says_that_recognition_is_local(start):
    code, output = start(lambda: ('VOX, exit',), '--no-voice')

    assert code == 0
    assert 'No audio leaves this computer' in output.out
    assert 'Nenhum áudio sai deste computador' in output.out


def test_missing_microphone_is_explained(start):
    code, output = start(failing(MicrophoneUnavailableError('no device')))

    assert code == 1
    assert 'No microphone is available' in output.out
    assert 'Traceback' not in output.err


def test_missing_model_is_explained(monkeypatch, capsys):
    monkeypatch.setattr(app, 'model_folder', lambda: ROOT / 'does-not-exist')

    assert app.main([]) == 1
    output = capsys.readouterr()
    assert 'speech model' in output.out
    assert 'Traceback' not in output.err


def test_failure_without_a_keyboard_ends_without_a_traceback(start, monkeypatch):
    def no_keyboard(prompt):
        raise EOFError

    monkeypatch.setattr(app.sys, 'frozen', True, raising=False)
    monkeypatch.setattr(app.sys, 'stdin', SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr('builtins.input', no_keyboard)

    code, output = start(failing(MicrophoneUnavailableError('no device')))

    assert code == 1
    assert 'No microphone is available' in output.out


def test_ctrl_c_stops_without_a_traceback(start):
    code, output = start(failing(KeyboardInterrupt()))

    assert code == 0
    assert 'Traceback' not in output.err


def test_unexpected_error_keeps_its_details(start):
    code, output = start(failing(ValueError('broken')))

    assert code == 1
    assert 'VOX stopped because of an unexpected error.' in output.out
    assert 'ValueError: broken' in output.err


def test_text_mode_needs_no_microphone_or_model(monkeypatch, capsys):
    lines = iter(['VOX, what day is today?', 'VOX, exit'])
    monkeypatch.setattr('builtins.input', lambda prompt: next(lines))
    monkeypatch.setattr(app, 'load_recognizer', lambda: pytest.fail('loaded'))
    monkeypatch.setattr(app, 'MicrophoneListener', lambda _: pytest.fail('opened'))

    assert app.main(['--text', '--no-voice']) == 0
    assert 'VOX: Goodbye!' in capsys.readouterr().out


def test_check_does_not_listen(monkeypatch):
    monkeypatch.setattr(app, 'check_devices', lambda show, folder: True)
    monkeypatch.setattr(app, 'MicrophoneListener', lambda _: pytest.fail('opened'))

    assert app.main(['--check']) == 0


def test_voice_test_speaks_both_languages(monkeypatch, capsys):
    said = []

    class Speaker:
        def speak(self, text, language):
            said.append(language)

    monkeypatch.setattr(app, 'Pyttsx3Speaker', Speaker)

    assert app.main(['--test-voice']) == 0
    assert said == ['pt', 'en']


def test_shown_and_packaged_versions_match():
    project = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
    executable = ROOT / 'distribution' / 'version_info.txt'

    shown = virtual_assis.__version__
    assert Version(shown) == Version(project['project']['version'])
    assert executable.read_text(encoding='utf-8').count(shown) == 2
