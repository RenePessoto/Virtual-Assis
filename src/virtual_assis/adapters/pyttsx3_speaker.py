"""Speech with the voices installed in the operating system. Works offline."""

from typing import Any

import pyttsx3

from virtual_assis.core.intents import Language
from virtual_assis.core.ports import SpeechError

# Preferred accents first; any other accent of the language is accepted.
ACCENTS: dict[Language, str] = {'pt': 'pt-BR', 'en': 'en-US'}


class Pyttsx3Speaker:
    def speak(self, text: str, language: Language) -> None:
        try:
            engine = pyttsx3.init()
            voice = find_voice(engine.getProperty('voices'), language)
            if voice is None:
                raise SpeechError(f'no "{language}" voice is installed in Windows')
            engine.setProperty('voice', voice.id)
            engine.say(text)
            engine.runAndWait()
        except SpeechError:
            raise
        except Exception as error:  # the library raises errors of many kinds
            raise SpeechError(f'{type(error).__name__}: {error}') from error


def find_voice(voices: list[Any], language: Language) -> Any | None:
    """Return the most suitable voice for the language, or None."""
    speaking = [
        (accent.lower() != ACCENTS[language].lower(), position)
        for position, voice in enumerate(voices)
        for accent in voice.languages
        if accent.lower().split('-')[0] == language
    ]
    return voices[min(speaking)[1]] if speaking else None
