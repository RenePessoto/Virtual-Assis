"""Count actions caused by hours of real people talking to someone else.

Usage: python false_actions.py tune|validation|noise <pipeline or detector>...

"noise" uses silence, white noise, a 60 Hz hum and clicks made here, with nobody
speaking.

Every sentence is treated as one phrase caught by the microphone. Nobody says VOX, so
any result other than "ignore" is wrong. Nothing is carried out.
"""

import sys
from collections.abc import Iterator

import numpy as np

from commands import PIPELINES
from common import RATE, RESULTS, load, rate_limit, write_csv
from virtual_assis.core.intents import Action, Intent
from wake import DETECTORS, files

SETS = {
    'tune': {'fleurs_pt_br_dev': None, 'fleurs_en_us_dev': None},
    'validation': {
        'fleurs_pt_br_test': None,
        'fleurs_en_us_test': None,
        'mls_pt_test': 200,
        'ls_test': 400,
    },
}


def noises() -> Iterator[tuple[str, list[np.ndarray]]]:
    """Ten minutes of each sound, in stretches of five seconds, at several volumes."""
    rng, size = np.random.default_rng(11), 5 * RATE
    time = np.arange(size) / RATE
    hum = sum(np.sin(2 * np.pi * 60 * n * time) / n for n in (1, 2, 3, 5))
    makers = {
        'silence': lambda: np.zeros(size),
        'white_noise': lambda: rng.normal(size=size),
        'hum': lambda: hum + rng.normal(size=size) * 0.05,
        'clicks': lambda: (rng.random(size) < 0.0005) * rng.normal(size=size) * 20,
    }
    volumes = (0.003, 0.01, 0.03, 0.1)
    for name, make in makers.items():
        yield (
            name,
            [
                np.clip(make() * volumes[i % 4], -1, 1).astype(np.float32)
                for i in range(120)
            ],
        )


def sounds(data: str) -> Iterator[tuple[str, Iterator[tuple[str, np.ndarray]]]]:
    if data == 'noise':
        for name, made in noises():
            yield name, ((str(i), sound) for i, sound in enumerate(made))
    else:
        for folder, limit in SETS[data].items():
            yield folder, ((path.name, load(path)) for path in files(folder, limit))


def as_pipeline(name: str):
    if name in PIPELINES:
        return PIPELINES[name]()
    detector = DETECTORS[name]()

    def listen(samples: np.ndarray) -> tuple[Intent, str]:
        heard = bool(detector.detect(samples))
        return Intent(Action.WAKE if heard else Action.IGNORE), ''

    return listen


def main(data: str, names: list[str]) -> None:
    for name in names:
        pipeline, rows, summary = as_pipeline(name), [], []
        for folder, some in sounds(data):
            count, answers, seconds = 0, 0, 0.0
            for file, samples in some:
                seconds += len(samples) / RATE
                intent, heard = pipeline(samples)
                action = str(intent.action)
                if action == 'ignore':
                    continue
                answers += 1
                count += action not in ('unknown', 'wake')
                rows.append(
                    {
                        'pipeline': name,
                        'source': folder,
                        'file': file,
                        'obtained': action,
                        'argument': intent.target,
                        'heard': heard,
                    }
                )
            hours = seconds / 3600
            summary.append(
                {
                    'pipeline': name,
                    'source': folder,
                    'hours': f'{hours:.2f}',
                    'actions': count,
                    'spoken_answers': answers,
                    'actions_per_hour_limit95': f'{rate_limit(count, hours):.2f}',
                }
            )
            print(summary[-1], flush=True)
        write_csv(RESULTS / 'false_actions' / f'{data}_{name}.csv', summary)
        if rows:
            write_csv(RESULTS / 'false_actions' / f'{data}_{name}_detail.csv', rows)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
