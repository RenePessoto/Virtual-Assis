"""The core works with any adapter and needs no audio library."""

import logging
import subprocess
import sys
from datetime import datetime

import pytest

from virtual_assis.core.assistant import Assistant
from virtual_assis.core.ports import NotUnderstoodError, RecognitionUnavailableError


class ScriptedRecognizer:
    """Return each phrase in turn; raise the ones that are errors."""

    def __init__(self, *script):
        self.script = list(script)

    def listen(self, on_ready):
        on_ready()
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class RecordingSpeaker:
    def __init__(self):
        self.said = []

    def speak(self, text):
        self.said.append(text)


@pytest.fixture
def run():
    """Run the assistant over a script and return what it said, opened and showed."""

    def _run(*script):
        recognizer, speaker = ScriptedRecognizer(*script), RecordingSpeaker()
        opened, shown = [], []
        Assistant(
            recognizer=recognizer,
            speaker=speaker,
            open_url=opened.append,
            show=shown.append,
            now=lambda: datetime(2023, 2, 13, 9, 30, 5),
            choose=lambda options: options[0],
            user_name='Ana',
        ).run()
        assert recognizer.script == [], 'stopped before the end of the script'
        return speaker.said, opened, shown

    return _run


def test_returns_when_told_to_stop(run):
    said, opened, shown = run('Stop')

    assert (said, opened) == ([], [])
    assert shown == ['Say something...', 'Ana said: Stop']


def test_says_goodbye_on_exit(run):
    said, _, _ = run('exit')

    assert said == ['OK dok']


def test_tells_the_injected_time(run):
    said, _, _ = run('what time is it', 'Stop')

    assert said == ['Today is: Monday, 13 February 2023 exactly at 09:30:05']


def test_welcomes_with_the_injected_choices(run):
    said, _, _ = run('assis', 'Stop')

    assert said == [
        "\nGOOD MORNING!!!!!\nHi  Sir, Hope you're having a great week!\n",
    ]


def test_opens_known_site(run):
    said, opened, _ = run('open google', 'Stop')

    assert said == ['Opening Google for you.']
    assert opened == ['https://www.google.com']


def test_search_terms_cannot_change_the_address(run):
    _, opened, _ = run('open cats&tbm=isch#x', 'Stop')

    assert opened == ['https://www.google.com/search?q=cats%26tbm%3Disch%23x']


@pytest.mark.parametrize(
    ('error', 'message'),
    [
        (NotUnderstoodError(), "Don't get it!Say again, please"),
        (RecognitionUnavailableError(), 'could not request results'),
    ],
)
def test_keeps_listening_after_a_recognition_error(run, error, message):
    _, opened, shown = run(error, 'open google', 'Stop')

    assert message in shown
    assert opened == ['https://www.google.com']


def test_logs_commands_but_never_what_was_said(run, caplog):
    caplog.set_level(logging.DEBUG)

    run('open my secret project', NotUnderstoodError(), 'exit')

    events = [record.getMessage() for record in caplog.records]
    assert events == [
        'assistant.started',
        'command.executed',
        'recognition.failed',
        'command.executed',
        'assistant.stopped',
    ]
    assert [r.command for r in caplog.records if hasattr(r, 'command')] == [
        'search',
        'exit',
    ]
    everything = ' '.join(str(vars(record)) for record in caplog.records)
    assert 'secret' not in everything
    assert 'Ana' not in everything


def test_core_does_not_import_adapters_or_audio_libraries():
    code = (
        'import sys, virtual_assis.core.assistant;'
        'print([m for m in sys.modules if m.startswith'
        "(('speech_recognition', 'pyttsx3', 'webbrowser', 'virtual_assis.adapters'))])"
    )

    result = subprocess.run(  # noqa: S603 - fixed command
        [sys.executable, '-c', code], capture_output=True, text=True, check=True
    )

    assert result.stdout.strip() == '[]'
