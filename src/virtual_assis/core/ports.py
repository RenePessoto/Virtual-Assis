"""What the core needs from the outside world."""

from collections.abc import Callable
from typing import Protocol


class NotUnderstoodError(Exception):
    """The phrase was heard but not understood."""


class RecognitionUnavailableError(Exception):
    """The recognizer could not be reached."""


class SpeechRecognizer(Protocol):
    def listen(self, on_ready: Callable[[], None]) -> str:
        """Return the next phrase, calling ``on_ready`` when the user may speak.

        Raises ``NotUnderstoodError`` or ``RecognitionUnavailableError``.
        """


class Speaker(Protocol):
    def speak(self, text: str) -> None:
        """Say the text and return when finished."""
