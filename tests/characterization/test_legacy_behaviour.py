"""The assistant must behave as the original prototype did, scenario by scenario."""

import datetime
import json
import random
from pathlib import Path
from types import SimpleNamespace

import pytest
import speech_recognition as sr

from virtual_assis import app
from virtual_assis.adapters import google_recognizer, pyttsx3_speaker

LEGACY = json.loads(
    (Path(__file__).parent / 'legacy_traces.json').read_text(encoding='utf-8')
)

# Deliberate differences; each one is justified in docs/ENGINEERING_FOUNDATION.md.
SEARCH = 'https://www.google.com/search?q='
CHANGED_URLS = {
    f'{SEARCH} python tutorials': f'{SEARCH}python+tutorials',
    f'{SEARCH} cats & dogs #1': f'{SEARCH}cats+%26+dogs+%231',
}
CHANGED_OUTPUT = {
    'says_error': ('\nError\n', '\nSuccessfully recognized user command: Error\n'),
    'says_none': (
        'said: None\n',
        'said: None\nSuccessfully recognized user command: None\n',
    ),
}


class EndOfScriptError(BaseException):
    """No phrases left: the assistant would keep listening."""


def expected(name):
    trace = LEGACY[name]
    events = [[kind, CHANGED_URLS.get(value, value)] for kind, value in trace['events']]
    stdout = trace['stdout'].replace(*CHANGED_OUTPUT.get(name, ('', '')))
    return events, stdout, trace['end']


@pytest.fixture
def devices(monkeypatch):
    """Fake microphone, voice, browser and clock; return a phrase player."""

    def play(script, hour):
        events, queue = [], iter(script)

        class Microphone:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return None

        class Recognizer:
            def adjust_for_ambient_noise(self, source, duration):
                assert duration == 1

            def listen(self, source):
                assert self.pause_threshold == 1.0
                try:
                    return next(queue)
                except StopIteration:
                    raise EndOfScriptError from None

            def recognize_google(self, audio, language, endpoint):
                assert language == 'en-US'
                if audio == '!unknown':
                    raise sr.UnknownValueError
                if audio == '!request':
                    raise sr.RequestError
                return audio

        class Engine:
            def getProperty(self, name):  # noqa: N802 - pyttsx3 API
                voices = [SimpleNamespace(id='v0'), SimpleNamespace(id='v1')]
                return {'voices': voices, 'rate': 200}[name]

            def setProperty(self, name, value):  # noqa: N802 - pyttsx3 API
                assert (name, value) in {('voice', 'v0'), ('rate', 180)}

            def say(self, text):
                events.append(['say', text])

            def runAndWait(self):  # noqa: N802 - pyttsx3 API
                return None

        class Clock(datetime.datetime):
            @classmethod
            def now(cls):
                return cls(2023, 2, 13, hour, 30, 5)

        monkeypatch.setattr(app.sys, 'argv', ['VOX.exe'])
        monkeypatch.setenv('ASSIS_USER_NAME', 'Test User')
        monkeypatch.setattr(google_recognizer.sr, 'Microphone', Microphone)
        monkeypatch.setattr(google_recognizer.sr, 'Recognizer', Recognizer)
        monkeypatch.setattr(pyttsx3_speaker.pyttsx3, 'init', Engine)
        monkeypatch.setattr(app, 'datetime', Clock)
        monkeypatch.setattr(
            app.webbrowser,
            'open_new_tab',
            lambda url: events.append(['browse', url]),
        )
        random.seed(7)
        try:
            assert app.main() == 0
        except EndOfScriptError:
            return events, 'running'
        return events, 'exited'

    return play


@pytest.mark.parametrize('name', LEGACY)
def test_matches_prototype(name, devices, capsys):
    events, end = devices(LEGACY[name]['phrases'], LEGACY[name]['hour'])

    # The introduction, with the privacy notice, did not exist in the prototype.
    stdout = capsys.readouterr().out
    assert stdout.startswith(f'{app.INTRODUCTION}\n')
    stdout = stdout.removeprefix(f'{app.INTRODUCTION}\n')
    assert (events, stdout, end) == expected(name)
