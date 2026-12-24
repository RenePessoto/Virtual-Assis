"""Phrases spoken into the microphone."""

from collections.abc import Callable

import speech_recognition as sr

from virtual_assis.adapters.audio import Transcribe, recognize
from virtual_assis.core.ports import MicrophoneUnavailableError, NothingHeardError

WAIT_SECONDS = 10
PHRASE_SECONDS = 10


class MicrophoneListener:
    """Record one phrase at a time. The microphone is open only while recording."""

    def __init__(self, transcribe: Transcribe) -> None:
        self._transcribe = transcribe
        self._recorder = sr.Recognizer()
        self._calibrated = False

    def listen(self, on_ready: Callable[[], None]) -> tuple[str, ...]:
        try:
            with sr.Microphone() as source:
                if not self._calibrated:
                    self._recorder.adjust_for_ambient_noise(source, duration=1)
                    self._calibrated = True
                on_ready()
                audio = self._recorder.listen(
                    source, timeout=WAIT_SECONDS, phrase_time_limit=PHRASE_SECONDS
                )
        except sr.WaitTimeoutError as error:
            raise NothingHeardError from error
        except OSError as error:
            raise MicrophoneUnavailableError(error) from error
        except (AssertionError, AttributeError) as error:
            # The library hides the reason when the device exists but does not open.
            raise MicrophoneUnavailableError(
                'it could not be opened. Check the connection and the privacy settings.'
            ) from error
        return recognize(audio, self._transcribe)
