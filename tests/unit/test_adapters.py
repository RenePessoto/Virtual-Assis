"""Adapters translate devices, files and libraries into what the core expects."""

import io
import json
import logging
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
import speech_recognition as sr

from virtual_assis.adapters import parakeet_recognizer, pyttsx3_speaker
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.adapters.microphone import MicrophoneListener
from virtual_assis.adapters.parakeet_recognizer import (
    ModelMissingError,
    ParakeetRecognizer,
)
from virtual_assis.adapters.pyttsx3_speaker import Pyttsx3Speaker
from virtual_assis.adapters.text import TextListener, VoiceOffSpeaker
from virtual_assis.adapters.wav_files import WavListener
from virtual_assis.core.ports import (
    InputEndedError,
    MicrophoneUnavailableError,
    NothingHeardError,
    NotUnderstoodError,
    SpeechError,
)


def nothing():
    return None


# Microphone. No real device is used.


@pytest.fixture
def microphone(monkeypatch):
    """A fake microphone; set ``result`` to what recording returns or raises."""
    fake = SimpleNamespace(result=None, limits=[], calibrations=0, open=False)

    class Source(sr.AudioSource):
        def __init__(self):
            self.stream = object()

        def __enter__(self):
            fake.open = True
            return self

        def __exit__(self, *_):
            fake.open = False

    def calibrate(self, source, duration):
        fake.calibrations += 1

    def listen(self, source, timeout, phrase_time_limit):
        fake.limits.append((timeout, phrase_time_limit))
        if isinstance(fake.result, Exception):
            raise fake.result
        return fake.result

    monkeypatch.setattr(sr, 'Microphone', Source)
    monkeypatch.setattr(sr.Recognizer, 'adjust_for_ambient_noise', calibrate)
    monkeypatch.setattr(sr.Recognizer, 'listen', listen)
    return fake


def test_recording_has_time_limits_and_calibrates_once(microphone):
    microphone.result = sr.AudioData(bytes(32000), 16000, 2)
    listener = MicrophoneListener(lambda samples: 'VOX, hello')

    assert listener.listen(nothing) == ('VOX, hello',)
    listener.listen(nothing)

    assert microphone.limits == [(10, 10), (10, 10)]
    assert microphone.calibrations == 1


def test_microphone_is_closed_before_recognition(microphone):
    microphone.result = sr.AudioData(bytes(32000), 16000, 2)
    states = []

    def transcribe(samples):
        states.append(microphone.open)
        return 'VOX'

    MicrophoneListener(transcribe).listen(nothing)

    assert states == [False]


def test_silence_is_not_an_error_of_recognition(microphone):
    microphone.result = sr.WaitTimeoutError()

    with pytest.raises(NothingHeardError):
        MicrophoneListener(lambda samples: 'unused').listen(nothing)


def test_audio_without_words(microphone):
    microphone.result = sr.AudioData(bytes(32000), 16000, 2)

    with pytest.raises(NotUnderstoodError):
        MicrophoneListener(lambda samples: '').listen(nothing)


def test_missing_microphone(monkeypatch):
    def no_device():
        raise OSError('No Default Input Device Available')

    monkeypatch.setattr(sr, 'Microphone', no_device)

    with pytest.raises(MicrophoneUnavailableError):
        MicrophoneListener(lambda samples: '').listen(nothing)


def test_blocked_microphone(monkeypatch):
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
        MicrophoneListener(lambda samples: '').listen(nothing)


# Offline model. The real one is too large for these tests.


def test_model_opens_from_a_folder_with_accents(tmp_path, monkeypatch):
    folder = tmp_path / 'Área de Trabalho'
    folder.mkdir()
    for name in parakeet_recognizer.MODEL_FILES:
        (folder / name).touch()
    loaded = {}

    def load(**options):
        names = ('encoder', 'decoder', 'joiner', 'tokens', 'bpe_vocab')
        loaded.update({name: options[name] for name in names})
        loaded['all exist'] = all(Path(options[name]).is_file() for name in names)

    monkeypatch.setattr(
        parakeet_recognizer.sherpa_onnx.OfflineRecognizer, 'from_transducer', load
    )
    before = Path.cwd()

    ParakeetRecognizer(folder)

    # The library stops the whole program if the path itself has an accent.
    assert loaded.pop('all exist')
    assert all(path.isascii() for path in loaded.values())
    assert Path.cwd() == before


def test_missing_model_files_are_named(tmp_path):
    with pytest.raises(ModelMissingError, match='bpe.vocab'):
        ParakeetRecognizer(tmp_path)


# Text and files, used to try VOX without a microphone.


def test_typed_text(monkeypatch):
    lines = iter(['VOX, hello', '   '])

    def read(prompt):
        try:
            return next(lines)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr('builtins.input', read)
    listener = TextListener()

    assert listener.listen(nothing) == ('VOX, hello',)
    with pytest.raises(NothingHeardError):
        listener.listen(nothing)
    with pytest.raises(InputEndedError):
        listener.listen(nothing)


def test_wav_files_are_played_in_order(tmp_path):
    path = tmp_path / 'fala.wav'
    with wave.open(str(path), 'wb') as file:
        file.setparams((1, 2, 16000, 0, 'NONE', ''))
        file.writeframes(bytes(3200))
    received = []

    def transcribe(samples):
        received.append((len(samples), str(samples.dtype)))
        return 'VOX'

    listener = WavListener([path], transcribe)

    assert listener.listen(nothing) == ('VOX',)
    assert received == [(1600, 'float32')]
    with pytest.raises(InputEndedError):
        listener.listen(nothing)


# Voice.


@pytest.fixture
def engine(monkeypatch):
    """A fake pyttsx3 engine with the voices of a Brazilian Windows."""
    fake = SimpleNamespace(
        voices=[
            SimpleNamespace(id='maria', name='Maria', languages=['pt-BR']),
            SimpleNamespace(id='helena', name='Helena', languages=['es-ES']),
            SimpleNamespace(id='zira', name='Zira', languages=['en-US']),
        ],
        used=[],
        said=[],
    )
    fake.getProperty = lambda name: fake.voices
    fake.setProperty = lambda name, value: fake.used.append((name, value))
    fake.say = fake.said.append
    fake.runAndWait = nothing
    monkeypatch.setattr(pyttsx3_speaker.pyttsx3, 'init', lambda: fake)
    return fake


@pytest.mark.parametrize(('language', 'voice'), [('pt', 'maria'), ('en', 'zira')])
def test_voice_matches_the_language(engine, language, voice):
    Pyttsx3Speaker().speak('text', language)

    assert ('voice', voice) in engine.used
    assert engine.said == ['text']


def test_no_voice_for_the_language_is_a_failure(engine):
    engine.voices = engine.voices[1:]

    with pytest.raises(SpeechError, match='pt'):
        Pyttsx3Speaker().speak('texto', 'pt')
    assert engine.said == []


def test_engine_error_becomes_a_speech_error(monkeypatch):
    def broken():
        raise OSError('no audio device')

    monkeypatch.setattr(pyttsx3_speaker.pyttsx3, 'init', broken)

    with pytest.raises(SpeechError, match='no audio device'):
        Pyttsx3Speaker().speak('text', 'en')


def test_voice_off_is_never_reported_as_spoken():
    with pytest.raises(SpeechError):
        VoiceOffSpeaker().speak('text', 'en')


# Logs.


def test_logs_are_one_json_object_per_line(package_logger):
    stream = io.StringIO()
    configure_logging('INFO', stream)

    package_logger.info('action.executed', extra={'action': 'tell_time'})
    package_logger.debug('hidden')

    (line,) = stream.getvalue().splitlines()
    entry = json.loads(line)
    assert entry.pop('timestamp').endswith('+00:00')
    assert entry == {
        'level': 'INFO',
        'event': 'action.executed',
        'action': 'tell_time',
    }


def test_unknown_log_level_falls_back_to_warning(package_logger):
    configure_logging('LOUD', io.StringIO())

    assert package_logger.level == logging.WARNING
