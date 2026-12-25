"""Exploration: is a detector that has heard the user much better?

Usage: python enroll.py

For each voice, a detector is trained again with 30 sayings of VOX by that voice
added to the examples. The phrases used to measure are other recordings, with noise. The
voices are synthetic, which say VOX almost always alike: this is an optimistic limit, and
says whether recording real voices is worth it, not how good the result will be.
"""

import numpy as np

from common import (
    AUDIO,
    HERE,
    RATE,
    RESULTS,
    load,
    mix,
    read_csv,
    reverberate,
    write_csv,
)
from detectors import TrainedVox, spaced
from features import WINDOW, Embedder
from synthesize import Voices
from train_wake import CONTEXT, parts
from wake import LATEST, addressed, files

SPEAKERS = (0, 3, 6, 9)  # Supertonic: never heard by the detector of the research
SAYINGS = 30


def examples(speaker: int, lang: str, voices: Voices, embedder: Embedder) -> list:
    """Return windows that end just after VOX, in several sound conditions."""
    rng = np.random.default_rng(speaker)
    commands = [
        row['text']
        for row in read_csv(HERE / 'data' / 'phrases.csv')
        if row['set'] == 'tune' and row['lang'] == lang and row['kind'] == 'command'
    ]
    size, found = int((CONTEXT + 0.05) * RATE), []
    for index in range(SAYINGS):
        spoken = voices.say(
            'supertonic', speaker, commands[index % len(commands)], lang
        )
        for _ in range(6):
            line = np.concatenate(
                [np.zeros(size, np.float32), spoken, np.zeros(RATE, np.float32)]
            )
            if rng.random() < 0.4:
                line = reverberate(line, float(rng.uniform(0.15, 0.6)), rng)
            noise = rng.normal(size=len(line)).astype(np.float32)
            line = mix(line, noise, float(rng.uniform(8, 35)))
            line *= float(rng.uniform(0.1, 0.9)) / np.abs(line).max()
            for moment in (0.5, 0.62, 0.74):
                stop = size + int(moment * RATE)
                found.append(embedder(line[stop - size : stop])[-WINDOW:].ravel())
    return found


def train(mine: np.ndarray):
    from sklearn.neural_network import MLPClassifier
    from sklearn.preprocessing import StandardScaler

    rng = np.random.default_rng(3)
    speech = parts('speech')
    every = np.lib.stride_tricks.sliding_window_view(speech, WINDOW, axis=0)

    def take(indices):
        return every[indices].transpose(0, 2, 1).reshape(-1, WINDOW * 96)

    positive = parts('positive')
    if len(mine):
        positive = np.concatenate([positive, np.repeat(mine, 12000 // len(mine), 0)])
    base = np.concatenate([positive, parts('neighbors')])
    chosen, hard = rng.choice(len(every), 60000, replace=False), np.empty(0, int)
    for _ in range(2):
        x = np.concatenate([base, take(chosen), np.repeat(take(hard), 3, 0)])
        y = (np.arange(len(x)) < len(positive)).astype(float)
        scaler = StandardScaler().fit(x)
        net = MLPClassifier((64,), alpha=0.03, early_stopping=True, random_state=0)
        net.set_params(n_iter_no_change=5).fit(scaler.transform(x), y)
        scores = np.concatenate(
            [
                net.predict_proba(scaler.transform(take(np.arange(i, j))))[:, 1]
                for i in range(0, len(every), 20000)
                for j in [min(i + 20000, len(every))]
            ]
        )
        hard = np.flatnonzero(scores > 0.03)
    return lambda x: net.predict_proba(scaler.transform(x))[:, 1]


def main() -> None:
    voices, listener, rows = Voices(), TrainedVox(), []
    embedder = listener._embedder
    speech = [load(p) for d in ('pt_br', 'en_us') for p in files(f'fleurs_{d}_dev')]
    hours = sum(map(len, speech)) / RATE / 3600
    validation = [
        row
        for row in read_csv(HERE / 'data' / 'validation.csv')
        if row['voice'] in {f'supertonic:{n}' for n in SPEAKERS}
    ]
    sounds = {
        row['file']: load(AUDIO / 'validation' / row['file']) for row in validation
    }
    for speaker in (None, *SPEAKERS):
        mine = []
        if speaker is not None:
            for lang in ('pt', 'en'):
                mine += examples(speaker, lang, voices, embedder)
        listener.classify = train(np.array(mine, np.float32))
        scores = {
            row['file']: listener.scores(sounds[row['file']])
            for row in validation
            if speaker is None or row['voice'] == f'supertonic:{speaker}'
        }
        talk = [listener.scores(sound) for sound in speech]

        def times(score, threshold):
            return spaced([(k + 1) * 0.08 for k in np.flatnonzero(score >= threshold)])

        for threshold in (0.5, 0.9, 0.98):
            false = sum(len(times(score, threshold)) for score in talk)
            for target in SPEAKERS if speaker is None else (speaker,):
                for lang in ('pt', 'en'):
                    some = [
                        row
                        for row in validation
                        if row['voice'] == f'supertonic:{target}'
                        and row['lang'] == lang
                    ]
                    hits = [
                        any(
                            0.5 <= moment <= LATEST
                            for moment in times(scores[row['file']], threshold)
                        )
                        for row in some
                        if addressed(row)
                    ]
                    similar = [
                        bool(times(scores[row['file']], threshold))
                        for row in some
                        if row['kind'] == 'similar'
                    ]
                    rows.append(
                        {
                            'heard_the_user': int(speaker is not None),
                            'voice': target,
                            'lang': lang,
                            'threshold': threshold,
                            'activated': sum(hits),
                            'total': len(hits),
                            'similar': sum(similar),
                            'similar_total': len(similar),
                            'false_per_hour': f'{false / hours:.2f}',
                        }
                    )
        write_csv(RESULTS / 'enroll.csv', rows)
        print(speaker, 'ok', flush=True)
    for heard in (0, 1):
        for threshold in (0.5, 0.9, 0.98):
            some = [
                r
                for r in rows
                if (r['heard_the_user'], r['threshold']) == (heard, threshold)
            ]
            print(
                heard,
                threshold,
                {
                    lang: sum(r['activated'] for r in some if r['lang'] == lang)
                    / sum(r['total'] for r in some if r['lang'] == lang)
                    for lang in ('pt', 'en')
                },
                'similar',
                sum(r['similar'] for r in some) / sum(r['similar_total'] for r in some),
                'false/h',
                np.mean([float(r['false_per_hour']) for r in some]),
            )


if __name__ == '__main__':
    main()
