"""Starting, stopping and failing in a way the user can understand."""

import tomllib
from pathlib import Path

import pytest
from packaging.version import Version

import virtual_assis
from virtual_assis import app
from virtual_assis.core.ports import MicrophoneUnavailableError


@pytest.fixture
def start(monkeypatch, capsys):
    """Run main() with a recognizer that raises; return the exit code and output."""

    def _start(error):
        class Recognizer:
            def listen(self, on_ready):
                raise error

        monkeypatch.setattr(app, 'GoogleRecognizer', Recognizer)
        monkeypatch.setattr(app.sys, 'argv', ['VOX.exe'])
        return app.main(), capsys.readouterr()

    return _start


def test_privacy_notice_comes_before_the_microphone(monkeypatch, capsys):
    class Recognizer:
        def listen(self, on_ready):
            shown = capsys.readouterr().out
            assert 'sent to Google' in shown
            assert 'enviado ao Google' in shown
            return 'Stop'

    monkeypatch.setattr(app, 'GoogleRecognizer', Recognizer)
    monkeypatch.setattr(app.sys, 'argv', ['VOX.exe'])

    assert app.main() == 0


def test_missing_microphone_is_explained(start):
    code, output = start(MicrophoneUnavailableError('no device'))

    assert code == 1
    assert 'No microphone is available' in output.out
    assert 'Traceback' not in output.err


def test_ctrl_c_stops_without_a_traceback(start):
    code, output = start(KeyboardInterrupt())

    assert code == 0
    assert 'Traceback' not in output.err


def test_unexpected_error_keeps_its_details(start):
    code, output = start(ValueError('broken'))

    assert code == 1
    assert 'VOX stopped because of an unexpected error.' in output.out
    assert 'ValueError: broken' in output.err


def test_check_does_not_start_listening(monkeypatch):
    monkeypatch.setattr(app.sys, 'argv', ['VOX.exe', '--check'])
    monkeypatch.setattr(app, 'check_devices', lambda show: True)
    monkeypatch.setattr(app, 'GoogleRecognizer', lambda: pytest.fail('listened'))

    assert app.main() == 0


def test_shown_and_packaged_versions_match():
    project = Path(__file__).parents[2] / 'pyproject.toml'
    packaged = tomllib.loads(project.read_text(encoding='utf-8'))['project']['version']

    assert Version(virtual_assis.__version__) == Version(packaged)
    executable = project.parent / 'distribution' / 'version_info.txt'
    assert executable.read_text(encoding='utf-8').count(virtual_assis.__version__) == 2
