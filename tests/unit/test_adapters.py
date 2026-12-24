"""Adapters translate library errors and settings into what the core expects."""

import io
import json
import logging

import pytest
import speech_recognition as sr

from virtual_assis.adapters import devices
from virtual_assis.adapters.google_recognizer import GoogleRecognizer
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.core.ports import (
    MicrophoneUnavailableError,
    NotUnderstoodError,
    RecognitionUnavailableError,
)


@pytest.mark.parametrize(
    ('library_error', 'expected'),
    [
        (sr.UnknownValueError, NotUnderstoodError),
        (sr.RequestError, RecognitionUnavailableError),
    ],
)
def test_google_errors_become_core_errors(monkeypatch, library_error, expected):
    def fail(self, audio, language, endpoint):
        raise library_error

    monkeypatch.setattr(sr.Recognizer, 'recognize_google', fail, raising=False)

    with pytest.raises(expected):
        GoogleRecognizer().transcribe(audio=None)


def test_audio_is_sent_encrypted(monkeypatch):
    endpoints = []
    monkeypatch.setattr(
        sr.Recognizer,
        'recognize_google',
        lambda self, audio, language, endpoint: endpoints.append(endpoint),
        raising=False,
    )

    GoogleRecognizer().transcribe(audio=None)

    assert endpoints[0].startswith('https://')


def test_missing_microphone_becomes_a_core_error(monkeypatch):
    def no_device():
        raise OSError('No Default Input Device Available')

    monkeypatch.setattr(sr, 'Microphone', no_device)

    with pytest.raises(MicrophoneUnavailableError):
        GoogleRecognizer().listen(on_ready=lambda: None)


def test_blocked_microphone_becomes_a_core_error(monkeypatch):
    class Blocked(sr.AudioSource):
        """What the library does when Windows denies access: no stream, no error."""

        stream = None

        def __init__(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            self.stream.close()

    monkeypatch.setattr(sr, 'Microphone', Blocked)

    with pytest.raises(MicrophoneUnavailableError, match='privacy settings'):
        GoogleRecognizer().listen(on_ready=lambda: None)


def test_check_reports_each_part_and_the_failures(monkeypatch):
    def broken():
        raise OSError('missing')

    monkeypatch.setattr(
        devices, 'CHECKS', (('Microphone', broken), ('Voices', lambda: 'one'))
    )
    shown = []

    assert devices.check_devices(shown.append) is False
    assert shown == ['Microphone: FAILED (OSError: missing)', 'Voices: ok (one)']


def test_logs_are_one_json_object_per_line(package_logger):
    stream = io.StringIO()
    configure_logging('INFO', stream)

    package_logger.info('command.executed', extra={'command': 'time'})
    package_logger.debug('hidden')

    (line,) = stream.getvalue().splitlines()
    entry = json.loads(line)
    assert entry.pop('timestamp').endswith('+00:00')
    assert entry == {
        'level': 'INFO',
        'event': 'command.executed',
        'command': 'time',
    }


def test_unknown_log_level_falls_back_to_warning(package_logger):
    configure_logging('LOUD', io.StringIO())

    assert package_logger.level == logging.WARNING
