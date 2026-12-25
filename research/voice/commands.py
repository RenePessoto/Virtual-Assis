"""Compare ways of turning a recording into a command, without carrying it out.

Usage: python commands.py tune|validation|fresh <pipeline>...

Every pipeline receives the same recordings and returns an action and its argument.
The expected values come from data/*.csv, written by hand, not from the grammar.
"""

import json
import sys
import time

import numpy as np

from common import AUDIO, HERE, RESULTS, load, read_csv, wilson, write_csv
from detectors import TrainedVox
from recognizers import (
    CLOSED,
    CommandRecognizer,
    Parakeet,
    ParakeetCut,
    ParakeetRetry,
    VoskGrammar,
    WhisperGrammar,
)
from virtual_assis.core.intents import Action, Intent, understand

SETTINGS = json.loads((HERE / 'data' / 'settings.json').read_text(encoding='utf-8'))
INERT = ('ignore', 'unknown')


class Alpha2:
    """The product as it is: Parakeet with a boost for VOX, then the grammar."""

    def __init__(self) -> None:
        self._engine = Parakeet(boost=2.0, hotwords='VOX/Vox')

    def __call__(self, samples: np.ndarray) -> tuple[Intent, str]:
        text = self._engine(samples)
        return understand(text), text


class WakeThen:
    """A wake word detector decides; only then is the command recognized."""

    def __init__(self, recognizer: CommandRecognizer) -> None:
        self._wake = TrainedVox(SETTINGS['wake_threshold'])
        self._recognizer = recognizer

    def __call__(self, samples: np.ndarray) -> tuple[Intent, str]:
        moments = self._wake.detect(samples)
        if not moments:
            return Intent(Action.IGNORE), ''
        return self._recognizer(samples, moments[0])


class ClosedThenFree:
    """Closed commands by CTC; free transcription for searches and what is unclear."""

    def __init__(self) -> None:
        from ctc_grammar import CtcGrammar

        self._wake = TrainedVox(SETTINGS['closed_wake'])
        self._closed = CtcGrammar()
        self._free = ParakeetRetry()

    def __call__(self, samples: np.ndarray) -> tuple[Intent, str]:
        moments = self._wake.detect(samples)
        if not moments:
            return Intent(Action.IGNORE), ''
        found = self._closed.read(samples)
        heard = f'{found.free} [{found.text}]'
        clear = (
            found.loss <= SETTINGS['closed_loss']
            and found.margin >= SETTINGS['closed_margin']
            and found.lead >= SETTINGS['closed_lead']
        )
        if clear:
            return found.intent, heard
        if found.lead < SETTINGS['closed_lead']:
            return Intent(Action.IGNORE), heard
        intent, text = self._free(samples, moments[0])
        heard = f'{heard} | {text}'
        if intent.action not in (Action.IGNORE, Action.UNKNOWN, Action.WAKE):
            return intent, heard
        if found.intent.action is Action.WAKE and found.loss <= SETTINGS['alone_loss']:
            return found.intent, heard
        return Intent(Action.UNKNOWN), heard


class Hybrid:
    """No wake word detector: the closed grammar itself tells VOX from its rivals.

    Phrases that sound more like a rival than like VOX end here. Clear closed commands
    are answered at once. Only the rest needs Parakeet, and only a search is accepted
    from it: opening a site or telling the time never depends on free text.
    """

    def __init__(self) -> None:
        from ctc_grammar import CtcGrammar

        self._closed, self._free = CtcGrammar(), None

    def __call__(self, samples: np.ndarray) -> tuple[Intent, str]:
        found = self._closed.read(samples)
        heard = f'{found.free} [{found.text}]'
        if found.lead < SETTINGS['hybrid_lead']:
            return Intent(Action.IGNORE), heard
        if (
            found.loss <= SETTINGS['hybrid_loss']
            and found.margin >= SETTINGS['hybrid_margin']
        ):
            return found.intent, heard
        self._free = self._free or Alpha2()  # loaded only when first needed
        intent, text = self._free(samples)
        heard = f'{heard} | {text}'
        if intent.action is Action.SEARCH:
            return intent, heard
        if found.intent.action is Action.WAKE and found.loss <= SETTINGS['alone_loss']:
            return found.intent, heard
        return Intent(Action.UNKNOWN), heard


# Commands said to be likely, in the two capitalizations the model writes.
COMMANDS = '/'.join(
    form
    for phrases in CLOSED.values()
    for text in phrases
    for form in (text, text.capitalize())
)

PIPELINES = {
    'alpha2': Alpha2,
    'wake+parakeet': lambda: WakeThen(Parakeet(boost=0)),
    'wake+parakeet-hot1': lambda: WakeThen(Parakeet(1.0, COMMANDS)),
    'wake+parakeet-cut': lambda: WakeThen(ParakeetCut(0)),
    'wake+parakeet-retry': lambda: WakeThen(ParakeetRetry()),
    'closed-ctc+parakeet': ClosedThenFree,
    'hybrid': Hybrid,
    'wake+vosk-grammar': lambda: WakeThen(VoskGrammar()),
    'wake+whisper-grammar': lambda: WakeThen(
        WhisperGrammar(SETTINGS['whisper_margin'])
    ),
}


def judge(row: dict[str, str], intent: Intent) -> dict[str, int]:
    """Compare action and argument with what was asked."""
    action = str(intent.action)
    right_action = action == row['action']
    right = right_action and intent.target == row['target']
    acted = action not in INERT
    return {
        'right': int(right),
        'right_action': int(right_action),
        'wrong_action': int(acted and not right),
    }


def main(data: str, names: list[str]) -> None:
    rows = read_csv(HERE / 'data' / f'{data}.csv')
    for name in names or PIPELINES:
        pipeline = PIPELINES[name]()
        detail = []
        for row in rows:
            samples = load(AUDIO / data / row['file'])
            started = time.perf_counter()
            intent, text = pipeline(samples)
            seconds = time.perf_counter() - started
            detail.append(
                {
                    'pipeline': name,
                    **row,
                    'heard': text,
                    'obtained': str(intent.action),
                    'argument': intent.target,
                    'seconds': f'{seconds:.3f}',
                    **judge(row, intent),
                }
            )
        write_csv(RESULTS / f'commands_{data}_{name}.csv', detail)
        report(name, data, detail)


def report(name: str, data: str, detail: list[dict]) -> None:
    asked = [d for d in detail if d['kind'] in ('wake', 'command', 'argument')]
    times = [float(d['seconds']) for d in detail]
    print(f'## {name} ({data})')
    for lang in ('pt', 'en'):
        some = [d for d in asked if d['lang'] == lang]
        hits = sum(d['right'] for d in some)
        low, high = wilson(hits, len(some))
        parts = []
        for kind in ('wake', 'command', 'argument'):
            chosen = [d['right'] for d in some if d['kind'] == kind]
            parts.append(f'{kind} {sum(chosen)}/{len(chosen)}')
        print(f'   {lang}: {hits}/{len(some)} = {hits / len(some):.1%}', end=' ')
        print(f'[{low:.1%}, {high:.1%}]', *parts)
    refused = [d for d in detail if d['kind'] == 'invalid']
    quiet = [d for d in detail if d['kind'] in ('similar', 'other')]
    groups = {'commands': asked, 'invalid': refused, 'without VOX': quiet}
    wrong = [
        f'{sum(d["wrong_action"] for d in some)}/{len(some)} on {group}'
        for group, some in groups.items()
    ]
    print('   wrong actions:', ', '.join(wrong))
    answered = sum(d['right'] for d in refused)
    print(f'   invalid commands answered: {answered}/{len(refused)}')
    middle, slow = np.percentile(times, (50, 95))
    print(f'   seconds: median {middle:.2f}, p95 {slow:.2f}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
