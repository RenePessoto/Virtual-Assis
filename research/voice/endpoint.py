"""Measure how phrases are delimited, and what that does to the recognition.

Usage: python endpoint.py tune|fresh <method>...
       python endpoint.py noise <method>...

Methods: volume, silero-300, silero-500, silero-800; add "+hybrid" to use that
pipeline instead of the recognizer of alpha.2.

Each recording gets two seconds of its own background before and two and a half after,
as in a microphone already open. What is cut out goes to the recognizer of alpha.2.
"""

import sys
import time

import numpy as np

from commands import Alpha2, Hybrid, judge
from common import AUDIO, HERE, RATE, RESULTS, load, read_csv, write_csv
from false_actions import noises
from vad import Silero, Volume

LEAD, TAIL = 2.0, 2.5
METHODS = {
    'volume': Volume,
    **{f'silero-{ms}': lambda s=ms / 1000: Silero(s) for ms in (300, 500, 800)},
}


def stream(samples: np.ndarray, seed: int) -> np.ndarray:
    """Add background before and after; a silent one gets the hiss of a microphone."""
    background = samples[: int(0.4 * RATE)]
    whole = np.concatenate(
        [
            np.resize(background, int(LEAD * RATE)),
            samples,
            np.resize(background, int(TAIL * RATE)),
        ]
    )
    hiss = np.random.default_rng(seed).normal(size=len(whole)) * 0.001
    return (whole + hiss).astype(np.float32)


def recordings(data: str, names: list[str]) -> None:
    rows = read_csv(HERE / 'data' / f'{data}.csv')
    for name in names:
        kind, _, other = name.partition('+')
        method, detail = METHODS[kind](), []
        engine = Hybrid() if other else Alpha2()
        for number, row in enumerate(rows):
            samples = load(AUDIO / data / row['file'])
            sound = stream(samples, number)
            said = (LEAD + 0.5, LEAD + len(samples) / RATE - 0.7)
            started = time.perf_counter()
            found = method.stretches(sound)
            spent = time.perf_counter() - started
            # The stretch with most of the phrase is the one that counts.
            shared = [min(e, said[1]) - max(s, said[0]) for s, e in found]
            best = int(np.argmax(shared)) if shared and max(shared) > 0 else None
            result = {'obtained': 'ignore', 'argument': ''}
            times = {'cut_start': '', 'cut_end': '', 'wait': ''}
            verdict = {'right': int(row['action'] == 'ignore'), 'wrong_action': 0}
            if best is not None:
                start, end = found[best]
                piece = sound[int(start * RATE) : int(end * RATE)]
                intent, _ = engine(piece)
                result = {'obtained': str(intent.action), 'argument': intent.target}
                verdict = {
                    key: judge(row, intent)[key] for key in ('right', 'wrong_action')
                }
                times = {
                    'cut_start': f'{max(0, start - said[0]):.2f}',
                    'cut_end': f'{max(0, said[1] - end):.2f}',
                    'wait': f'{end - said[1]:.2f}',
                }
            detail.append(
                {'method': name}
                | row
                | {'stretches': len(found), 'found': int(best is not None)}
                | times
                | result
                | verdict
                | {'work': f'{spent / (len(sound) / RATE):.4f}'}
            )
        write_csv(RESULTS / 'endpoint' / f'{data}_{name}.csv', detail)
        report(name, detail)


def report(name: str, detail: list[dict]) -> None:
    said = [d for d in detail if d['kind'] in ('wake', 'command', 'argument')]
    found = [d for d in said if d['found']]
    waits = [float(d['wait']) for d in found]
    cut = sum(float(d['cut_start']) > 0.1 or float(d['cut_end']) > 0.1 for d in found)
    print(
        f'{name:11} found {len(found)}/{len(said)}, cut {cut},',
        f'split {sum(d["stretches"] > 1 for d in said)},',
        f'wait median {np.median(waits):.2f} p95 {np.percentile(waits, 95):.2f} s,',
        f'right {sum(d["right"] for d in said)},',
        f'wrong {sum(d["wrong_action"] for d in detail)},',
        f'work {np.mean([float(d["work"]) for d in detail]):.2%}',
        flush=True,
    )
    for condition in sorted({d['condition'] for d in said}):
        some = [d for d in said if d['condition'] == condition]
        waits = [float(d['wait']) for d in some if d['found']]
        right = sum(d['right'] for d in some)
        middle = np.median(waits) if waits else float('nan')
        print(f'    {condition:12} right {right}/{len(some)}, wait {middle:.2f} s')


def noise(names: list[str]) -> None:
    """Count the stretches that would wake up the recognizer with nobody speaking."""
    rows = []
    for sound, pieces in noises():
        whole = np.concatenate(pieces)
        for name in names:
            found = METHODS[name]().stretches(whole)
            rows.append(
                {'method': name, 'sound': sound, 'minutes': len(whole) // RATE // 60}
                | {'stretches': len(found)}
                | {'seconds_sent': f'{sum(e - s for s, e in found):.0f}'}
            )
            print(rows[-1], flush=True)
    write_csv(RESULTS / 'endpoint' / 'noise.csv', rows)


if __name__ == '__main__':
    if sys.argv[1] == 'noise':
        noise(sys.argv[2:])
    else:
        recordings(sys.argv[1], sys.argv[2:])
