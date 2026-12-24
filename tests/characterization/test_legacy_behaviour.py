"""The assistant must behave as the original prototype did, scenario by scenario."""

import datetime
import json
import random
from pathlib import Path
from types import SimpleNamespace

import pytest
import speech_recognition as sr

from virtual_assis import assistant, commands, phrases, speech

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


class EndOfScriptError(Exception):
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
                try:
                    return next(queue)
                except StopIteration:
                    raise EndOfScriptError from None

            def recognize_google(self, audio, language):
                assert language == 'en-US'
                assert self.pause_threshold == 1.0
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

        monkeypatch.setenv('ASSIS_USER_NAME', 'Test User')
        monkeypatch.setattr(speech.sr, 'Microphone', Microphone)
        monkeypatch.setattr(speech.sr, 'Recognizer', Recognizer)
        monkeypatch.setattr(speech.pyttsx3, 'init', Engine)
        monkeypatch.setattr(phrases, 'datetime', Clock)
        for opener in ('open', 'open_new_tab'):
            monkeypatch.setattr(
                commands.webbrowser, opener, lambda url: events.append(['browse', url])
            )
        random.seed(7)
        try:
            assistant.main()
        except EndOfScriptError:
            return events, 'running'
        except SystemExit:
            return events, 'exited'
        raise AssertionError('the assistant returned without being told to stop')

    return play


@pytest.mark.parametrize('name', LEGACY)
def test_matches_prototype(name, devices, capsys):
    events, end = devices(LEGACY[name]['phrases'], LEGACY[name]['hour'])

    assert (events, capsys.readouterr().out, end) == expected(name)
