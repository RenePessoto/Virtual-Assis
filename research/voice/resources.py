"""Compare ways of keeping recognition models in memory, and their cost.

Usage: python resources.py [detectors] [recognizers] [strategies]

0  as in alpha.2: the model is always loaded and only the volume is watched
A  the transcription model is always loaded
B  it is loaded after each activation and unloaded after the command
C  it is loaded after an activation and unloaded after a period without use

Each strategy runs in a new process with a simulated session: idle, four commands in a
row, a long pause and one more command. The detector hears faint noise in real time, in
steps of 80 ms. Audio comes from files; the microphone is not opened.
"""

import gc
import json
import subprocess
import sys
import time

import numpy as np
import psutil

from common import AUDIO, HERE, RATE, RESULTS, load, read_csv, write_csv

SETTLE = 15  # loading leaves a few seconds of processor work behind; not counted
IDLE = 30  # seconds of listening before the first command
BURST = (0.0, 3.0, 3.0, 3.0)  # pause before each command, in seconds
PAUSE = 25
KEEP = 15  # strategy C: seconds without use before unloading
STEP = 1280  # 80 ms
SETTINGS = json.loads((HERE / 'data' / 'settings.json').read_text(encoding='utf-8'))


class StreamingVox:
    """The trained detector computing only what is new in each step of 80 ms."""

    def __init__(self) -> None:
        from detectors import TrainedVox
        from features import WINDOW

        self._model = TrainedVox(SETTINGS['wake_threshold'])
        self._embedder = self._model._embedder
        self._sound = np.zeros(STEP + 480, np.float32)
        self._frames = np.zeros((76, 32), np.float32)
        self._recent = np.zeros((WINDOW, 96), np.float32)

    def hear(self, samples: np.ndarray) -> float:
        self._sound = np.concatenate([self._sound, samples])[-(STEP + 480) :]
        new = self._embedder.mel(self._sound)[-8:]
        self._frames = np.concatenate([self._frames, new])[-76:]
        found = self._embedder.embed(self._frames[None])
        self._recent = np.concatenate([self._recent, found])[1:]
        return float(self._model.classify(self._recent.reshape(1, -1))[0])


class Volume:
    """What alpha.2 does while nobody speaks: watch the volume."""

    def hear(self, samples: np.ndarray) -> float:
        return float(np.sqrt(np.mean(samples**2)))


class StreamingKws:
    def __init__(self) -> None:
        from detectors import SherpaKws

        self._spotter = SherpaKws('zh-en', 0.05).spotter
        self._stream = self._spotter.create_stream()

    def hear(self, samples: np.ndarray) -> float:
        self._stream.accept_waveform(RATE, samples)
        while self._spotter.is_ready(self._stream):
            self._spotter.decode_stream(self._stream)
        return 0.0


def engine(name: str):
    if name == 'parakeet':
        from recognizers import ParakeetRetry

        return ParakeetRetry()
    if name == 'vosk':
        from recognizers import VoskGrammar

        return VoskGrammar()
    if name == 'ctc':
        from ctc_grammar import CtcGrammar

        found = CtcGrammar()
        return lambda samples, _: found.read(samples)
    from recognizers import WhisperGrammar

    return WhisperGrammar(SETTINGS['whisper_margin'])


def clips(count: int) -> list[np.ndarray]:
    rows = [
        row
        for row in read_csv(HERE / 'data' / 'tune.csv')
        if row['condition'] == 'clean' and row['kind'] == 'command'
    ]
    return [
        load(AUDIO / 'tune' / rows[i * len(rows) // count]['file'])
        for i in range(count)
    ]


def cpu() -> float:
    return sum(psutil.Process().cpu_times()[:2])


def rss() -> float:
    return psutil.Process().memory_info().rss / 1e6


def peak() -> float:
    return psutil.Process().memory_info().peak_wset / 1e6


def detector(name: str) -> dict:
    """Memory and processor of a detector alone, listening in real time."""
    base = rss()
    started = time.perf_counter()
    listener = StreamingVox() if name == 'trained' else StreamingKws()
    result = {'load_s': time.perf_counter() - started}
    noise = np.random.default_rng(0).normal(size=STEP).astype(np.float32) * 0.01
    listener.hear(noise)
    time.sleep(SETTLE)
    before, clock, spent = cpu(), time.perf_counter(), []
    while time.perf_counter() - clock < IDLE:
        started = time.perf_counter()
        listener.hear(noise)
        spent.append(time.perf_counter() - started)
        time.sleep(max(0, STEP / RATE - spent[-1]))
    elapsed = time.perf_counter() - clock
    return result | {
        'cpu_percent_of_one_core': (cpu() - before) / elapsed * 100,
        'step_ms': float(np.median(spent)) * 1000,
        'step_p95_ms': float(np.percentile(spent, 95)) * 1000,
        'added_rss_mb': rss() - base,
        'process_rss_mb': rss(),
    }


def recognizer(name: str) -> dict:
    base, started = rss(), time.perf_counter()
    model = engine(name)
    result = {'load_s': time.perf_counter() - started, 'added_rss_mb': rss() - base}
    sounds, spent, before = clips(5 if name == 'whisper' else 24), [], cpu()
    for sound in sounds:
        started = time.perf_counter()
        model(sound, 1.0)
        spent.append(time.perf_counter() - started)
    return result | {
        'median_s': float(np.median(spent)),
        'p95_s': float(np.percentile(spent, 95)),
        'cpu_s_per_command': (cpu() - before) / len(sounds),
        'peak_rss_mb': peak(),
    }


def session(strategy: str) -> dict:
    listener = Volume() if strategy == '0' else StreamingVox()
    model, last, result = None, 0.0, {}
    if strategy in '0A':
        started = time.perf_counter()
        model = engine('parakeet')
        result['load_s'] = time.perf_counter() - started
    noise = np.random.default_rng(0).normal(size=STEP).astype(np.float32) * 0.01

    def listen(seconds: float) -> None:
        nonlocal model
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            started = time.perf_counter()
            listener.hear(noise)
            if strategy == 'C' and model and started - last > KEEP:
                model = None
                gc.collect()
            time.sleep(max(0, STEP / RATE - (time.perf_counter() - started)))

    listen(SETTLE)
    before, clock = cpu(), time.perf_counter()
    listen(IDLE)
    result['idle_cpu_percent'] = (cpu() - before) / (time.perf_counter() - clock) * 100
    result['idle_rss_mb'] = rss()
    for index, (wait, sound) in enumerate(zip((*BURST, PAUSE), clips(5), strict=True)):
        listen(wait)
        if index == 4:
            result['rss_after_pause_mb'] = rss()
        started = time.perf_counter()
        if model is None:
            model = engine('parakeet')
        model(sound, 1.0)
        result[f'command{index + 1}_s'] = time.perf_counter() - started
        last = time.perf_counter()
        if strategy == 'B':
            model = None
            gc.collect()
    return result | {'peak_rss_mb': peak()}


PLANS = {
    'detectors': (detector, ('trained', 'kws')),
    'recognizers': (recognizer, ('parakeet', 'ctc', 'vosk', 'whisper')),
    'strategies': (session, ('0', 'A', 'B', 'C')),
}


def main(kinds: list[str]) -> None:
    for kind in kinds or PLANS:
        rows = []
        for run in range(1, 4):
            for name in PLANS[kind][1]:
                output = subprocess.run(  # noqa: S603 - this same file
                    [sys.executable, '-W', 'ignore', __file__, kind, name],
                    stdout=subprocess.PIPE,
                    text=True,
                    check=True,
                )
                values = json.loads(output.stdout.splitlines()[-1])
                rows.append({'run': run, 'name': name} | values)
                print(kind, rows[-1], flush=True)
        columns = list(dict.fromkeys(key for row in rows for key in row))
        write_csv(
            RESULTS / f'resources_{kind}.csv',
            [{column: row.get(column, '') for column in columns} for row in rows],
        )


if __name__ == '__main__':
    kind, *name = sys.argv[1:] or ['']
    if name and name[0] in PLANS[kind][1]:
        found = PLANS[kind][0](name[0])
        print(json.dumps({key: round(value, 3) for key, value in found.items()}))
    else:
        main(sys.argv[1:])
