"""Check the native parts the assistant needs, without recording or speaking."""

from collections.abc import Callable

import pyttsx3
import speech_recognition as sr


def _microphone() -> str:
    audio = sr.Microphone.get_pyaudio().PyAudio()
    try:
        return str(audio.get_default_input_device_info()['name'])
    finally:
        audio.terminate()


def _voices() -> str:
    voices = pyttsx3.init().getProperty('voices')
    return f'{len(voices)} installed, using {voices[0].name}'


def _audio_encoder() -> str:
    silence = sr.AudioData(bytes(32000), sample_rate=16000, sample_width=2)
    return f'{len(silence.get_flac_data())} bytes'


CHECKS = (
    ('Microphone', _microphone),
    ('Voices', _voices),
    ('Audio encoder', _audio_encoder),
)


def check_devices(show: Callable[[str], None]) -> bool:
    """Show the state of each part; return True when all of them work."""
    healthy = True
    for name, check in CHECKS:
        try:
            show(f'{name}: ok ({check()})')
        except Exception as error:
            healthy = False
            show(f'{name}: FAILED ({type(error).__name__}: {error})')
    return healthy
