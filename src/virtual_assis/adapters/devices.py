"""Check the parts VOX needs, without recording or speaking."""

from collections.abc import Callable
from pathlib import Path

import numpy as np
import pyttsx3
import speech_recognition as sr

from virtual_assis.adapters.parakeet_recognizer import SAMPLE_RATE, ParakeetRecognizer
from virtual_assis.adapters.pyttsx3_speaker import ACCENTS, find_voice
from virtual_assis.core.intents import Language


def check_devices(show: Callable[[str], None], model_folder: Path) -> bool:
    """Show the state of each part; return True when all of them work."""
    checks: dict[str, Callable[[], str]] = {
        'Microphone': _microphone,
        **{f'Voice ({language})': _voice_check(language) for language in ACCENTS},
        'Speech model': lambda: _model(model_folder),
    }
    healthy = True
    for name, check in checks.items():
        try:
            show(f'{name}: ok ({check()})')
        except Exception as error:
            healthy = False
            show(f'{name}: FAILED ({type(error).__name__}: {error})')
    return healthy


def _microphone() -> str:
    """Read only the name of the device; it is not opened."""
    audio = sr.Microphone.get_pyaudio().PyAudio()
    try:
        return str(audio.get_default_input_device_info()['name'])
    finally:
        audio.terminate()


def _voice_check(language: Language) -> Callable[[], str]:
    def check() -> str:
        voice = find_voice(pyttsx3.init().getProperty('voices'), language)
        if voice is None:
            raise LookupError('no voice installed for this language')
        return str(voice.name)

    return check


def _model(folder: Path) -> str:
    heard = ParakeetRecognizer(folder)(np.zeros(SAMPLE_RATE, np.float32))
    if heard:
        raise ValueError('words were recognized in silence')
    return 'offline'
