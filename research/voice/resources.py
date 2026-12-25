"""Compare keeping, unloading and temporarily keeping the transcription model.

Usage: python resources.py

A  the model is always loaded
B  it is loaded after each activation and unloaded after the command
C  it is loaded after an activation and unloaded after a period without use

Each strategy runs in a new process with a simulated session: idle, a burst of commands,
a long pause and one more command. Audio comes from files; the microphone is not opened.
"""

import gc
import json
import subprocess
import sys
import time

import numpy as np
import psutil
from common import AUDIO, HERE, RATE, RESULTS, load, read_csv, write_csv

IDLE = 20  # seconds of listening measured before the first command
BURST = (0.0, 3.0, 3.0, 3.0)  # pause before each command, in seconds
PAUSE = 25
KEEP = 15  # strategy C: seconds without use before unloading


def memory() -> tuple[float, float]:
    info = psutil.Process().memory_info()
    return info.rss / 1e6, info.private / 1e6


def session(strategy: str) -> None:
    from detectors import TrainedVox
    from recognizers import ParakeetRetry

    settings = json.loads((HERE / 'data' / 'settings.json').read_text(encoding='utf-8'))
    wake = TrainedVox(settings['wake_threshold'])
    wake.detect(np.zeros(RATE, np.float32))
    engine, last, result = None, 0.0, {'strategy': strategy}
    result['start_mb'] = memory()[0]
    if strategy == 'A':
        started = time.perf_counter()
        engine = ParakeetRetry()
        result['load_s'] = time.perf_counter() - started
    process, noise = (
        psutil.Process(),
        np.random.default_rng(0).normal(size=RATE * 2) * 0.01,
    )

    def unload():
        nonlocal engine
        engine = None
        gc.collect()

    def listen(seconds: float) -> None:
        """Run the detector in real time over the last two seconds, as VOX would."""
        nonlocal engine
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            wake.detect(noise[-RATE // 2 :].astype(np.float32))
            if strategy == 'C' and engine and time.perf_counter() - last > KEEP:
                unload()
            time.sleep(0.42)

    before, clock = sum(process.cpu_times()[:2]), time.perf_counter()
    listen(IDLE)
    result['idle_cpu_percent'] = (
        (sum(process.cpu_times()[:2]) - before) / (time.perf_counter() - clock) * 100
    )
    result['idle_rss_mb'], result['idle_private_mb'] = memory()
    rows = [
        r
        for r in read_csv(HERE / 'data' / 'tune.csv')
        if r['condition'] == 'clean' and r['kind'] == 'command'
    ]
    clips = [load(AUDIO / 'tune' / rows[i]['file']) for i in (3, 20, 60, 90, 120)]
    for index, (wait, clip) in enumerate(zip((*BURST, PAUSE), clips, strict=True), 1):
        listen(wait)
        if index == 5:
            result['after_pause_rss_mb'], result['after_pause_private_mb'] = memory()
        moments = wake.detect(clip) or [1.0]
        started = time.perf_counter()
        if engine is None:
            engine = ParakeetRetry()
        engine(clip, moments[0])
        result[f'command{index}_s'] = time.perf_counter() - started
        last = time.perf_counter()
        if strategy == 'B':
            unload()
    result['peak_rss_mb'] = process.memory_info().peak_wset / 1e6
    result['final_rss_mb'] = memory()[0]
    print(
        json.dumps(
            {k: round(v, 3) if isinstance(v, float) else v for k, v in result.items()}
        )
    )


def main() -> None:
    rows = []
    for turn in range(3):
        for strategy in ('A', 'B', 'C'):
            output = subprocess.run(  # noqa: S603 - this same file
                [sys.executable, '-W', 'ignore', __file__, strategy],
                capture_output=True,
                text=True,
                check=True,
            )
            row = {'run': turn + 1, 'load_s': ''} | json.loads(
                output.stdout.splitlines()[-1]
            )
            print(row, flush=True)
            rows.append(row)
    names = sorted({key for row in rows for key in row}, key=list(rows[1]).index)
    write_csv(
        RESULTS / 'resources.csv',
        [{name: row.get(name, '') for name in names} for row in rows],
    )


if __name__ == '__main__':
    session(sys.argv[1]) if len(sys.argv) > 1 else main()
