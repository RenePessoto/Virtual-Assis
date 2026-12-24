"""Speech recognition with the microphone and Google's online service."""

from collections.abc import Callable

import speech_recognition as sr

from virtual_assis.core.ports import NotUnderstoodError, RecognitionUnavailableError


class GoogleRecognizer:
    """Record phrases and send the audio to Google for recognition."""

    def __init__(self, language: str = 'en-US') -> None:
        self._language = language

    def listen(self, on_ready: Callable[[], None]) -> str:
        recognizer = sr.Recognizer()
        recognizer.pause_threshold = 1.0
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            on_ready()
            audio = recognizer.listen(source)
        return self.transcribe(audio)

    def transcribe(self, audio: sr.AudioData) -> str:
        try:
            return sr.Recognizer().recognize_google(audio, language=self._language)
        except sr.UnknownValueError as error:
            raise NotUnderstoodError from error
        except sr.RequestError as error:
            raise RecognitionUnavailableError from error
