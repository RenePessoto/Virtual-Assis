"""What the core needs from the outside world."""

from collections.abc import Callable
from typing import Protocol

from virtual_assis.core.intents import Language


class NothingHeardError(Exception):
    """Nobody spoke within the time limit."""


class NotUnderstoodError(Exception):
    """There was sound, but no words were recognized in it."""


class MicrophoneUnavailableError(Exception):
    """There is no microphone, or it could not be opened."""


class InputEndedError(Exception):
    """The source of phrases, such as a file, has no more of them."""


class SpeechError(Exception):
    """The answer could not be spoken."""


class Listener(Protocol):
    def listen(self, on_ready: Callable[[], None]) -> tuple[str, ...]:
        """Return the possible texts of the next phrase, the most likely first.

        Calls ``on_ready`` when the user may speak. Raises ``NothingHeardError``,
        ``NotUnderstoodError``, ``MicrophoneUnavailableError`` or ``InputEndedError``.
        """


class Speaker(Protocol):
    def speak(self, text: str, language: Language) -> None:
        """Say the text in the language and return when finished.

        Raises ``SpeechError``.
        """
