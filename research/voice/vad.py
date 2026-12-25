"""Finding where a phrase starts and ends.

Volume   what alpha.2 does today: the library SpeechRecognition compares the volume with
         a threshold set during the first second.
Silero   Silero VAD 6.3 (MIT), a 1.2 MB model that tells speech from other sounds.

Both receive the sound as a stream and return the stretches they would send to the
recognizer. Nothing here can open a microphone.
"""

import numpy as np

from common import MODELS, RATE

CHUNK = 512  # 32 ms, the step of Silero VAD
CONTEXT = 64
LONGEST = 10  # seconds; the limit of alpha.2


class Silero:
    def __init__(self, silence: float = 0.5, threshold: float = 0.5) -> None:
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        path = str(MODELS / 'silero' / 'silero_vad_16k_op15.onnx')
        self._session = ort.InferenceSession(
            path, options, providers=['CPUExecutionProvider']
        )
        self._silence, self._threshold = silence, threshold
        self.reset()

    def reset(self) -> None:
        self._state = np.zeros((2, 1, 128), np.float32)
        self._context = np.zeros(CONTEXT, np.float32)

    def hear(self, chunk: np.ndarray) -> float:
        """Return the chance of speech in the next 32 ms."""
        data = np.concatenate([self._context, chunk])[None].astype(np.float32)
        inputs = {'input': data, 'state': self._state, 'sr': np.array(RATE)}
        chance, self._state = self._session.run(None, inputs)
        self._context = data[0, -CONTEXT:]
        return float(chance[0, 0])

    def stretches(self, samples: np.ndarray) -> list[tuple[float, float]]:
        self.reset()
        chances = [
            self.hear(samples[i : i + CHUNK])
            for i in range(0, len(samples) - CHUNK + 1, CHUNK)
        ]
        return join(chances, self._threshold, self._silence)


def join(
    chances: list[float], threshold: float, silence: float
) -> list[tuple[float, float]]:
    """Turn chances of speech into (start, moment of the decision to stop)."""
    step, found, start, quiet = CHUNK / RATE, [], None, 0.0
    for index, chance in enumerate(chances):
        now = (index + 1) * step
        if start is None:
            if chance >= threshold:
                # A little before, so that the first sound is not lost.
                start, quiet = max(0.0, now - step - 0.3), 0.0
            continue
        quiet = 0.0 if chance >= threshold - 0.15 else quiet + step
        if quiet >= silence or now - start >= LONGEST:
            found.append((start, now))
            start = None
    if start is not None:
        found.append((start, len(chances) * step))
    return found


class Volume:
    """The code path of alpha.2, reading from memory instead of the microphone."""

    def stretches(self, samples: np.ndarray) -> list[tuple[float, float]]:
        import speech_recognition as sr

        class Memory(sr.AudioSource):
            SAMPLE_RATE, SAMPLE_WIDTH, CHUNK = RATE, 2, 1024

            def __init__(self) -> None:
                self.stream, self.place = self, 0

            def read(self, size: int) -> bytes:
                piece = samples[self.place : self.place + size]
                self.place += len(piece)
                return (np.clip(piece, -1, 1) * 32767).astype('<i2').tobytes()

        recorder, source, found = sr.Recognizer(), Memory(), []
        recorder.adjust_for_ambient_noise(source, duration=1)
        while source.place < len(samples):
            try:
                audio = recorder.listen(source, timeout=10, phrase_time_limit=LONGEST)
            except (sr.WaitTimeoutError, EOFError):
                continue
            end = source.place / RATE
            seconds = len(audio.frame_data) / 2 / RATE
            if source.place >= len(samples) and quiet(audio, recorder):
                break  # what was left when the stream ended, not a phrase
            # The library drops part of the final pause; the decision came at "end".
            found.append((locate(samples, audio.frame_data, end - seconds), end))
        return found


def quiet(audio, recorder) -> bool:
    data = np.frombuffer(audio.frame_data, '<i2').astype(float)
    pieces = [data[i : i + 1024] for i in range(0, len(data), 1024)]
    levels = [np.sqrt(np.mean(piece**2)) for piece in pieces]
    return max(levels, default=0) <= recorder.energy_threshold


def locate(samples: np.ndarray, data: bytes, guess: float) -> float:
    """Find where the recorded bytes start in the stream."""
    piece = np.frombuffer(data, '<i2')[:2000]
    whole = (np.clip(samples, -1, 1) * 32767).astype('<i2')
    for start in range(int(guess * RATE) // 1024 * 1024, -1, -1024):
        if np.array_equal(whole[start : start + len(piece)], piece):
            return start / RATE
    return guess
