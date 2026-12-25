"""Wake word detectors with one common interface.

``detect(samples)`` returns the moments, in seconds, when "VOX" was detected.
"""

import numpy as np

from common import LOCAL, MODELS, RATE

PAUSE = 1.5  # seconds without a new detection after each one

# VOX as heard in English and in Portuguese, in the ARPAbet symbols of the model.
PHONES = {
    'en': 'V AA1 K S',
    'open': 'V AO1 K S',
    'pt': 'V AO1 K IY0 S',
    'sh': 'V AO1 K SH',
}


def spaced(moments: list[float]) -> list[float]:
    kept: list[float] = []
    for moment in moments:
        if not kept or moment - kept[-1] >= PAUSE:
            kept.append(moment)
    return kept


class SherpaKws:
    """Keyword spotting of Sherpa-ONNX: a small speech recognizer with open keywords."""

    def __init__(self, model: str, threshold: float, boost: float = 1.0) -> None:
        import sherpa_onnx

        folder = next(MODELS.glob(f'*kws*{model}*'))
        tokens = {
            line.split()[0] for line in (folder / 'tokens.txt').open(encoding='utf-8')
        }
        if model == 'zh-en':
            spellings = [p for p in PHONES.values() if set(p.split()) <= tokens]
            epoch = 'epoch-13-avg-2-chunk-16-left-64'
        else:
            import sentencepiece

            pieces = sentencepiece.SentencePieceProcessor(str(folder / 'bpe.model'))
            spellings = [
                ' '.join(pieces.encode(word, out_type=str))
                for word in ('VOX', 'VOCKS', 'VOKS', 'VAUX')
            ]
            epoch = 'epoch-12-avg-2-chunk-16-left-64'
        if not spellings:
            raise ValueError('VOX cannot be written with the symbols of this model')
        path = LOCAL / f'keywords_{model}.txt'
        path.write_text(
            ''.join(
                f'{line} :{boost} #{threshold} @VOX{n}\n'
                for n, line in enumerate(spellings)
            ),
            encoding='utf-8',
        )
        self.spotter = sherpa_onnx.KeywordSpotter(
            tokens=str(folder / 'tokens.txt'),
            encoder=str(folder / f'encoder-{epoch}.int8.onnx'),
            decoder=str(folder / f'decoder-{epoch}.onnx'),
            joiner=str(folder / f'joiner-{epoch}.int8.onnx'),
            keywords_file=str(path),
            num_threads=1,
        )

    def detect(self, samples: np.ndarray) -> list[float]:
        stream, moments, step = self.spotter.create_stream(), [], RATE // 10
        for start in range(0, len(samples), step):
            stream.accept_waveform(RATE, samples[start : start + step])
            while self.spotter.is_ready(stream):
                self.spotter.decode_stream(stream)
                if self.spotter.get_result(stream):
                    moments.append((start + step) / RATE)
                    self.spotter.reset_stream(stream)
        return spaced(moments)


class TrainedVox:
    """The classifier trained in this research over openWakeWord's embeddings."""

    _known: dict[int, np.ndarray] = {}  # shared, to sweep thresholds quickly

    def __init__(self, threshold: float = 0.5, model: str = 'vox_wake') -> None:
        from features import Embedder

        self.threshold = threshold
        self._embedder = Embedder()
        data = np.load(MODELS / f'{model}.npz')
        self._mean, self._scale = data['mean'], data['scale']
        self._nets = [
            [(data[f'w{n}_{i}'], data[f'b{n}_{i}']) for i in range(2)]
            for n in range(
                sum(key.startswith('w') and key.endswith('_0') for key in data)
            )
        ]

    def classify(self, x: np.ndarray) -> np.ndarray:
        """Average the opinion of the small networks."""
        x = (x - self._mean) / self._scale
        total = np.zeros(len(x))
        for (weight, bias), (last, offset) in self._nets:
            y = np.maximum(x @ weight + bias, 0) @ last + offset
            total += 1 / (1 + np.exp(-y[:, 0]))
        return total / len(self._nets)

    def scores(self, samples: np.ndarray) -> np.ndarray:
        """Return one score for each 80 ms, the first at the end of the first 80 ms."""
        from features import WINDOW, windows

        lead = int((0.775 + 0.08 * (WINDOW - 2)) * RATE)
        # A real microphone has been open before; repeat the background of the start.
        background = np.resize(samples[: int(0.4 * RATE)], lead)
        padded = np.concatenate([background, samples])
        return self.classify(windows(self._embedder(padded)))

    def detect(self, samples: np.ndarray) -> list[float]:
        key = hash(samples.tobytes())
        if key not in self._known:  # the same scores serve every threshold
            self._known[key] = self.scores(samples)
        found = np.flatnonzero(self._known[key] >= self.threshold)
        return spaced([(k + 1) * 0.08 for k in found])
