"""Classify every difference recorded for alpha.2 by the stage that caused it.

Usage: python research/voice/errors.py

Reads docs/evidence/alpha2_recognition.csv, which is not changed, and the grammar of
the product. The three questions, asked in this order for every recording:

1. wake: does the transcript start with "VOX", or with a word the grammar accepts?
2. command: without its first word, is the transcript the expected command?
3. arguments: is the target of the action exactly the expected one?
"""

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from virtual_assis.core.intents import (  # noqa: E402
    MISHEARD_WAKE_WORDS,
    WAKE_WORD,
    Action,
    normalize,
    understand,
)

INERT = {Action.IGNORE, Action.UNKNOWN}


def classify(phrase: str, heard: str) -> dict[str, str]:
    """Return the outcome and the cause of one recording."""
    wanted, got = understand(phrase), understand(heard)
    addressed = wanted.action is not Action.IGNORE
    words = normalize(heard).split()
    wake = bool(words) and words[0] == WAKE_WORD
    tolerated = bool(words) and words[0] in MISHEARD_WAKE_WORDS
    said, written = normalize(phrase).split(), words
    exact = said[1:] == written[1:] if addressed else said == written

    if not addressed:
        cause = '' if got.action in INERT else 'false_activation'
    elif got == wanted:
        cause = ''
    elif wanted.action is Action.UNKNOWN and got.action is Action.IGNORE:
        cause = 'wake_word'  # silent, when VOX should say it did not understand
    elif got.action == wanted.action:
        cause = 'argument'
    elif wanted.action is Action.WAKE:
        cause = 'wake_word'
    else:
        # What the grammar would do if the wake word had been perfect.
        rest = [normalize(heard), ' '.join(words[1:])]
        command = any(_same(understand(text, awake=True), wanted) for text in rest)
        heard_wake = wake or (tolerated and got.action is not Action.IGNORE)
        if exact and heard_wake:
            cause = 'intent'  # the text is right and the grammar still failed
        elif command:
            cause = 'wake_word'
        elif heard_wake or 'вокс' in heard.lower():
            cause = 'command'
        else:
            cause = 'wake_word+command'
    wrong = got.action not in INERT and got != wanted
    return {
        'expected': _name(wanted),
        'obtained': _name(got),
        'wake_word': 'exact' if wake else 'tolerated' if tolerated else 'missed',
        'cause': cause,
        'wrong_action': str(int(wrong)),
        'fault': _fault(cause, exact, wrong),
    }


def _same(one: object, other: object) -> bool:
    return one == other


def _name(intent: object) -> str:
    return f'{intent.action}:{intent.target}'.rstrip(':')


def _fault(cause: str, exact: bool, wrong: bool) -> str:
    """Engine: the text is wrong. Grammar: the text is right, the reading is not.

    Both: the engine wrote something else and the grammar acted on it as if it were
    clear, by dropping letters it does not know.
    """
    if not cause:
        return ''
    if cause in ('intent', 'false_activation') and exact:
        return 'grammar'
    return 'both' if wrong and cause == 'command' else 'engine'


def main() -> None:
    source = ROOT / 'docs' / 'evidence' / 'alpha2_recognition.csv'
    with source.open(encoding='utf-8') as file:
        rows = [
            row | classify(row['phrase'], row['heard']) for row in csv.DictReader(file)
        ]
    target = Path(__file__).parent / 'results' / 'alpha2_errors.csv'
    with target.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(row for row in rows if row['cause'])
    for name in ('tuning', 'held_out'):
        chosen = [row for row in rows if row['set'] == name]
        print(name, len(chosen), Counter(row['cause'] or 'ok' for row in chosen))
        print('   fault', Counter(row['fault'] for row in chosen if row['cause']))
    for row in rows:
        if row['wrong_action'] == '1':
            print(
                'wrong action:',
                row['voice'],
                row['phrase'],
                '=>',
                row['heard'],
                row['obtained'],
            )


if __name__ == '__main__':
    main()
