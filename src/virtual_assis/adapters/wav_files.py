"""Phrases recorded in WAV files, to try VOX without a microphone."""

from collections.abc import Callable, Iterable
from pathlib import Path

import speech_recognition as sr

from virtual_assis.adapters.audio import Transcribe, recognize
from virtual_assis.core.ports import InputEndedError


class WavListener:
    def __init__(self, paths: Iterable[Path], transcribe: Transcribe) -> None:
        self._paths = iter(paths)
        self._transcribe = transcribe

    def listen(self, on_ready: Callable[[], None]) -> tuple[str, ...]:
        path = next(self._paths, None)
        if path is None:
            raise InputEndedError
        on_ready()
        with sr.AudioFile(str(path)) as source:
            audio = sr.Recognizer().record(source)
        return recognize(audio, self._transcribe)
