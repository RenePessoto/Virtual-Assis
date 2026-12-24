"""Offline speech recognition with Sherpa-ONNX and the Parakeet TDT v3 model."""

import contextlib
from pathlib import Path

import numpy as np
import sherpa_onnx

SAMPLE_RATE = 16000
MODEL_FILES = (
    'encoder.int8.onnx',
    'decoder.int8.onnx',
    'joiner.int8.onnx',
    'tokens.txt',
    'bpe.vocab',
)
# Makes "VOX" more likely in doubtful audio. From 5 up, the model starts to repeat the
# word, and at 8 it hears it in silence: see docs/VOICE_EVALUATION.md.
WAKE_WORD_BOOST = 2.0


class ModelMissingError(Exception):
    """The files of the speech model are not in the expected folder."""


class ParakeetRecognizer:
    """Keep the model in memory and turn audio into text. Uses no network."""

    def __init__(self, folder: Path) -> None:
        missing = [name for name in MODEL_FILES if not (folder / name).is_file()]
        if missing:
            raise ModelMissingError(f'{folder}: {", ".join(missing)}')
        encoder, decoder, joiner, tokens, vocabulary = MODEL_FILES
        # Sherpa-ONNX cannot open the vocabulary, and ends the program, when its path
        # has accents. Names relative to the folder avoid the problem.
        with contextlib.chdir(folder):
            self._recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=encoder,
                decoder=decoder,
                joiner=joiner,
                tokens=tokens,
                bpe_vocab=vocabulary,
                modeling_unit='bpe',
                model_type='nemo_transducer',
                decoding_method='modified_beam_search',
                hotwords_score=WAKE_WORD_BOOST,
                num_threads=4,
            )

    def __call__(self, samples: np.ndarray) -> str:
        """Return the words in the audio: mono, 16 kHz, from -1 to 1."""
        stream = self._recognizer.create_stream(hotwords='VOX/Vox')
        stream.accept_waveform(SAMPLE_RATE, samples)
        self._recognizer.decode_stream(stream)
        return str(stream.result.text).strip()
