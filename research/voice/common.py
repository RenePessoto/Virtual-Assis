"""Paths, audio, noise and statistics shared by the experiments."""

import csv
import math
import sys
import wave
from collections.abc import Iterable
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = HERE / '.local'  # audio and models; never in Git
MODELS = LOCAL / 'models'
AUDIO = LOCAL / 'audio'
RESULTS = HERE / 'results'
RATE = 16000
sys.path.insert(0, str(ROOT / 'src'))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8') as file:
        return list(csv.DictReader(file))


def write_csv(path: Path, rows: Iterable[dict]) -> None:
    rows = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def load(path: Path) -> np.ndarray:
    """Read any audio file as mono, 16 kHz, from -1 to 1."""
    import soundfile
    import soxr

    samples, rate = soundfile.read(path, dtype='float32', always_2d=True)
    return soxr.resample(samples.mean(axis=1), rate, RATE).astype(np.float32)


def save(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), 'wb') as file:
        file.setparams((1, 2, RATE, 0, 'NONE', ''))
        file.writeframes(data.tobytes())


def trim(samples: np.ndarray, level: float = 0.01) -> np.ndarray:
    """Remove silence from both ends."""
    loud = np.flatnonzero(np.abs(samples) > level * np.abs(samples).max())
    return samples[loud[0] : loud[-1] + 1] if len(loud) else samples


def rms(samples: np.ndarray) -> float:
    return float(np.sqrt(np.mean(samples**2)) + 1e-9)


def mix(speech: np.ndarray, noise: np.ndarray, snr: float) -> np.ndarray:
    """Add noise at a signal-to-noise ratio in dB, measured on the spoken part."""
    if len(noise) < len(speech):
        noise = np.tile(noise, math.ceil(len(speech) / len(noise)))
    noise = noise[: len(speech)]
    gain = rms(trim(speech)) / rms(noise) / 10 ** (snr / 20)
    return (speech + noise * gain).astype(np.float32)


def reverberate(speech: np.ndarray, seconds: float, rng: np.random.Generator):
    """Simulate a room with an exponentially decaying random echo."""
    from scipy.signal import fftconvolve

    size = int(seconds * RATE)
    echo = rng.normal(size=size) * np.exp(-6.9 * np.arange(size) / size) * 0.08
    echo[0] = 1
    wet = fftconvolve(speech, echo)[: len(speech)]
    return (wet * rms(speech) / rms(wet)).astype(np.float32)


def wilson(successes: int, total: int) -> tuple[float, float]:
    """95% confidence interval of a proportion."""
    if not total:
        return 0.0, 1.0
    z, p = 1.96, successes / total
    centre = p + z * z / (2 * total)
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (centre - margin) / scale), min(1.0, (centre + margin) / scale)


def rate_limit(events: int, hours: float) -> float:
    """95% upper limit of a rate per hour, for a Poisson count."""
    from scipy.stats import chi2

    return float(chi2.ppf(0.95, 2 * (events + 1)) / 2 / hours)
