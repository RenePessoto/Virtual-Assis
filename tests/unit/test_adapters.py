"""Adapters translate library errors and settings into what the core expects."""

import io
import json
import logging

import pytest
import speech_recognition as sr

from virtual_assis.adapters.google_recognizer import GoogleRecognizer
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.core.ports import NotUnderstoodError, RecognitionUnavailableError


@pytest.mark.parametrize(
    ('library_error', 'expected'),
    [
        (sr.UnknownValueError, NotUnderstoodError),
        (sr.RequestError, RecognitionUnavailableError),
    ],
)
def test_google_errors_become_core_errors(monkeypatch, library_error, expected):
    def fail(self, audio, language):
        raise library_error

    monkeypatch.setattr(sr.Recognizer, 'recognize_google', fail, raising=False)

    with pytest.raises(expected):
        GoogleRecognizer().transcribe(audio=None)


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
