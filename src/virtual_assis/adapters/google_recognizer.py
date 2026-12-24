"""Speech recognition with the microphone and Google's online service."""

from collections.abc import Callable

import speech_recognition as sr

from virtual_assis.core.ports import (
    MicrophoneUnavailableError,
    NotUnderstoodError,
    RecognitionUnavailableError,
)

# The library default is plain HTTP, which would expose the audio on the network.
ENDPOINT = 'https://www.google.com/speech-api/v2/recognize'


class GoogleRecognizer:
    """Record phrases and send the audio to Google for recognition."""

    def __init__(self, language: str = 'en-US') -> None:
        self._language = language

    def listen(self, on_ready: Callable[[], None]) -> str:
        recognizer = sr.Recognizer()
        recognizer.pause_threshold = 1.0
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                on_ready()
                audio = recognizer.listen(source)
        except OSError as error:
            raise MicrophoneUnavailableError(error) from error
        except (AssertionError, AttributeError) as error:
            # The library hides the reason when the device exists but does not open.
            raise MicrophoneUnavailableError(
                'it could not be opened. Check the connection and the privacy settings.'
            ) from error
        return self.transcribe(audio)

    def transcribe(self, audio: sr.AudioData) -> str:
        try:
            return sr.Recognizer().recognize_google(
                audio, language=self._language, endpoint=ENDPOINT
            )
        except sr.UnknownValueError as error:
            raise NotUnderstoodError from error
        except sr.RequestError as error:
            raise RecognitionUnavailableError from error
