"""The dialogue: what VOX does, says and reports for each phrase."""

import logging
import subprocess
import sys
from datetime import datetime

from virtual_assis.core.assistant import Assistant
from virtual_assis.core.ports import (
    InputEndedError,
    NothingHeardError,
    NotUnderstoodError,
    SpeechError,
)


class ScriptedListener:
    """Return each item in turn, raising the errors, and then end the input."""

    def __init__(self, script, timeline):
        self.script, self.timeline = list(script), timeline

    def listen(self, on_ready):
        if not self.script:
            raise InputEndedError
        self.timeline.append('listen')
        on_ready()
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item if isinstance(item, tuple) else (item,)


class RecordingSpeaker:
    def __init__(self, timeline, error=None):
        self.said, self.timeline, self.error = [], timeline, error

    def speak(self, text, language):
        self.timeline.append('speak')
        if self.error:
            raise self.error
        self.said.append((language, text))


class Session:
    """Everything observable after running a script."""

    def __init__(self, *script, opens=True, speech_error=None):
        self.timeline, self.opened, self.shown = [], [], []
        listener = ScriptedListener(script, self.timeline)
        speaker = RecordingSpeaker(self.timeline, speech_error)

        def open_url(url):
            self.opened.append(url)
            return opens

        Assistant(
            listener=listener,
            speaker=speaker,
            open_url=open_url,
            show=self.shown.append,
            now=lambda: datetime(2026, 12, 24, 14, 5),
        ).run()
        self.said, self.unheard = speaker.said, listener.script
        self.screen = '\n'.join(self.shown)


def test_answers_in_the_language_of_the_command():
    session = Session('VOX, que horas são?', 'VOX, what time is it?')

    assert session.said == [
        ('pt', 'São 14 horas e 5 minutos.'),
        ('en', "It's 2:05 PM."),
    ]


def test_tells_the_date():
    session = Session('VOX, que dia é hoje?', 'VOX, what day is today?')

    assert session.said == [
        ('pt', 'Hoje é quinta-feira, 24 de dezembro de 2026.'),
        ('en', 'Today is Thursday, December 24, 2026.'),
    ]


def test_opens_a_site_and_then_says_so():
    session = Session('VOX, abra a Wikipédia')

    assert session.opened == ['https://pt.wikipedia.org/']
    assert session.said == [('pt', 'Abri a Wikipédia.')]


def test_search_terms_cannot_change_the_address():
    session = Session('VOX, search for cats&tbm=isch#x')

    assert session.opened == ['https://www.google.com/search?q=cats+tbm+isch+x']


def test_never_reports_success_when_the_browser_does_not_open():
    session = Session('VOX, open Google', opens=False)

    assert session.said == [('en', "I couldn't open Google.")]
    assert 'open_site: failed' in session.screen
    assert 'open_site: done' not in session.screen


def test_ignored_phrase_does_nothing_and_does_not_claim_success():
    session = Session('open Google')

    assert (session.said, session.opened) == ([], [])
    assert 'done' not in session.screen
    assert 'VOX' in session.screen  # explains what it is waiting for


def test_answers_when_the_command_is_not_understood():
    session = Session('VOX, conte uma piada')

    assert session.said == [('pt', 'Desculpe, não entendi o comando.')]
    assert 'done' not in session.screen


def test_wake_word_alone_opens_the_way_for_one_command():
    session = Session('VOX', 'que horas são?', 'que horas são?')

    assert session.said == [
        ('pt', 'Sim?'),
        ('pt', 'São 14 horas e 5 minutos.'),
    ]


def test_waking_ends_after_silence():
    session = Session('VOX', NothingHeardError(), 'que horas são?')

    assert session.said == [('pt', 'Sim?')]


def test_unclear_audio_is_answered_only_after_waking():
    assert Session(NotUnderstoodError()).said == []
    assert Session('VOX', NotUnderstoodError()).said[-1] == (
        'pt',
        'Desculpe, não entendi o comando.',
    )


def test_uses_the_alternative_that_is_a_command():
    session = Session(('VOX, you are the same', 'VOX, que horas são?'))

    assert session.said == [('pt', 'São 14 horas e 5 minutos.')]


def test_exit_says_goodbye_and_stops_listening():
    session = Session('VOX, encerrar', 'VOX, abra o Google')

    assert session.said == [('pt', 'Até logo!')]
    assert session.unheard == ['VOX, abra o Google']


def test_greets():
    session = Session('VOX, bom dia', 'VOX, hello')

    assert session.said == [('pt', 'Boa tarde!'), ('en', 'Good afternoon!')]


def test_does_not_listen_while_speaking():
    session = Session('VOX, que horas são?', 'VOX, olá')

    assert session.timeline == ['listen', 'speak', 'listen', 'speak']


def test_voice_failure_is_reported_and_the_answer_stays_on_the_screen():
    session = Session('VOX, que horas são?', speech_error=SpeechError('no voice'))

    assert 'São 14 horas e 5 minutos.' in session.screen
    assert 'no voice' in session.screen


def events(caplog):
    known = ('action', 'reason')
    return [
        (r.getMessage(), *(vars(r)[name] for name in known if name in vars(r)))
        for r in caplog.records
    ]


def test_events_separate_transcription_intent_action_and_answer(caplog):
    caplog.set_level(logging.DEBUG)

    Session('VOX, abra o Google')

    assert events(caplog) == [
        ('assistant.started',),
        ('speech.transcribed',),
        ('intent.recognized', 'open_site'),
        ('action.executed', 'open_site'),
        ('response.spoken',),
        ('assistant.stopped',),
    ]


def test_events_do_not_report_an_action_that_did_not_happen(caplog):
    caplog.set_level(logging.DEBUG)

    Session('hello there', 'VOX, conte uma piada', NotUnderstoodError())

    names = [event[0] for event in events(caplog)]
    assert 'action.executed' not in names
    assert ('intent.recognized', 'ignore') in events(caplog)
    assert ('intent.recognized', 'unknown') in events(caplog)
    assert ('speech.failed', 'no_words') in events(caplog)


def test_events_report_failures(caplog):
    caplog.set_level(logging.DEBUG)

    Session('VOX, open Google', opens=False, speech_error=SpeechError('x'))

    assert ('action.failed', 'open_site') in events(caplog)
    assert ('response.failed', 'SpeechError') in events(caplog)


def test_logs_never_contain_what_was_said(caplog):
    caplog.set_level(logging.DEBUG)

    Session('VOX, search for my secret project', 'my secret')

    assert 'secret' not in ' '.join(str(vars(record)) for record in caplog.records)


def test_core_does_not_import_adapters_or_audio_libraries():
    code = (
        'import sys, virtual_assis.core.assistant;'
        "bad = ('speech_recognition', 'pyttsx3', 'webbrowser', 'faster_whisper',"
        " 'sherpa_onnx', 'numpy', 'virtual_assis.adapters');"
        'print([m for m in sys.modules if m.startswith(bad)])'
    )

    result = subprocess.run(  # noqa: S603 - fixed command
        [sys.executable, '-c', code], capture_output=True, text=True, check=True
    )

    assert result.stdout.strip() == '[]'
