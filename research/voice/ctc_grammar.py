"""Closed commands scored directly on the sound, by a multilingual CTC model.

Omnilingual ASR 300M (Meta, Apache-2.0) gives the chance of each letter at each moment.
From it, the exact probability of any sentence can be computed. Three groups compete:

* "vox" + each command, in the spellings the model uses for that sound;
* rivals: the same commands without "vox" or after a similar word;
* the free reading: the most likely letters, with no grammar.

The command is the best one whatever comes before it. ``loss`` tells how much worse it
is than the free reading, and ``lead`` how much better "vox" is than its rivals.
"""

from dataclasses import dataclass

import numpy as np
from common import MODELS
from recognizers import CLOSED
from virtual_assis.core.intents import Action, Intent, understand

WAKE_WORDS = ('vox', 'voks', 'vocs', 'vaks', 'vax')
RIVAL_WORDS = ('', 'fox', 'box', 'voz', 'volte', 'vote', 'vou', 'voice', 'fax')
BLANK = 0
NOTHING = Intent(Action.WAKE)


@dataclass(frozen=True)
class Reading:
    free: str  # most likely letters
    intent: Intent
    text: str
    loss: float  # free score minus the best sentence, per letter
    lead: float  # best sentence with "vox" minus the best with a rival
    margin: float  # best intent minus the best different intent


class CtcGrammar:
    def __init__(self, threads: int = 4) -> None:
        import onnxruntime as ort

        folder = next(MODELS.glob('*omnilingual*'))
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        self._session = ort.InferenceSession(
            str(folder / 'model.int8.onnx'), options, providers=['CPUExecutionProvider']
        )
        self._letters, index = {}, {}
        for line in (folder / 'tokens.txt').read_text(encoding='utf-8').split('\n'):
            if line:
                letter, number = line.rsplit(' ', 1)
                index[letter] = int(number)
                self._letters[int(number)] = letter
        self._phrases = [
            (f'{word} {phrase}'.strip(), intent, word in WAKE_WORDS)
            for word in (*WAKE_WORDS, *RIVAL_WORDS)
            for phrase, intent in (
                ('', NOTHING),
                *(
                    (p, understand(p, awake=True))
                    for both in CLOSED.values()
                    for p in both
                ),
            )
            if word or phrase
        ]
        self._ours = np.array([ours for *_, ours in self._phrases])
        codes = [[index[letter] for letter in text] for text, *_ in self._phrases]
        self._used = np.unique([BLANK, *(c for code in codes for c in code)])
        place = {int(code): i for i, code in enumerate(self._used)}
        size = max(map(len, codes))
        self._lengths = np.array([len(code) for code in codes])
        self._labels = np.zeros((len(codes), 2 * size + 1), int)
        for row, code in enumerate(codes):
            self._labels[row, 1 : 2 * len(code) : 2] = [place[c] for c in code]
        labels = self._labels
        # A letter may skip the blank before it, unless it repeats the previous one.
        self._skip = np.zeros(labels.shape, bool)
        self._skip[:, 3::2] = labels[:, 3::2] != labels[:, 1:-2:2]

    def logits(self, samples: np.ndarray) -> np.ndarray:
        x = (samples - samples.mean()) / (samples.std() + 1e-7)
        raw = self._session.run(None, {'x': x[None].astype(np.float32)})[0][0]
        raw = raw - raw.max(axis=1, keepdims=True)
        return raw - np.log(np.exp(raw).sum(axis=1, keepdims=True))

    def closed(self, chances: np.ndarray) -> np.ndarray:
        """Return the log probability of every phrase (CTC forward algorithm)."""
        chances = chances[:, self._used]
        rows, width = self._labels.shape
        alpha = np.full((rows, width), -np.inf)
        alpha[:, 0] = chances[0, 0]
        alpha[:, 1] = chances[0][self._labels[:, 1]]
        lost = np.full((rows, 1), -np.inf)
        for frame in chances[1:]:
            one = np.concatenate([lost, alpha[:, :-1]], axis=1)
            two = np.concatenate([lost, lost, alpha[:, :-2]], axis=1)
            two = np.where(self._skip, two, -np.inf)
            alpha = np.logaddexp(np.logaddexp(alpha, one), two) + frame[self._labels]
        last = 2 * self._lengths
        index = np.arange(rows)
        return np.logaddexp(alpha[index, last], alpha[index, last - 1])

    def read(self, samples: np.ndarray) -> Reading:
        chances = self.logits(samples)
        path = chances.argmax(axis=1)
        kept = [
            c for i, c in enumerate(path) if c != BLANK and (i == 0 or c != path[i - 1])
        ]
        free = float(chances.max(axis=1).sum())
        scores = self.closed(chances)
        best = int(scores.argmax())
        text, intent, _ = self._phrases[best]
        other = np.array(
            [
                (i.action, i.target) != (intent.action, intent.target)
                for _, i, _ in self._phrases
            ]
        )
        return Reading(
            free=''.join(self._letters[c] for c in kept),
            intent=intent,
            text=text,
            loss=(free - float(scores[best])) / len(text),
            lead=float(scores[self._ours].max() - scores[~self._ours].max()),
            margin=float(scores[best] - scores[other].max()),
        )
