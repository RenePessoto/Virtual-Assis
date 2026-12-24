"""Typed phrases and silent answers, to try VOX without audio."""

from collections.abc import Callable

from virtual_assis.core.intents import Language
from virtual_assis.core.ports import InputEndedError, NothingHeardError, SpeechError


class TextListener:
    def listen(self, on_ready: Callable[[], None]) -> tuple[str, ...]:
        on_ready()
        try:
            text = input('> ').strip()
        except EOFError as error:
            raise InputEndedError from error
        if not text:
            raise NothingHeardError
        return (text,)


class VoiceOffError(SpeechError):
    """The voice was turned off by the user."""


class VoiceOffSpeaker:
    def speak(self, text: str, language: Language) -> None:
        raise VoiceOffError('turned off with --no-voice')
