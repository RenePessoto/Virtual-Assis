"""Audio shared by the listeners."""

from collections.abc import Callable

import numpy as np
import speech_recognition as sr

from virtual_assis.core.ports import NotUnderstoodError

SAMPLE_RATE = 16000

# Receives mono samples at SAMPLE_RATE, from -1 to 1, and returns the words in them.
Transcribe = Callable[[np.ndarray], str]


def recognize(audio: sr.AudioData, transcribe: Transcribe) -> tuple[str, ...]:
    data = audio.get_raw_data(convert_rate=SAMPLE_RATE, convert_width=2)
    text = transcribe(np.frombuffer(data, np.int16).astype(np.float32) / 32768)
    if not text:
        raise NotUnderstoodError
    return (text,)
