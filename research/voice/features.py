"""Streaming speech features from two models distributed with openWakeWord.

Only the melspectrogram and the Google speech embedding are used. The pretrained wake
word models and the published negative features are CC BY-NC-SA and are not used. See
LICENSES.md about the status of these two files.
"""

import numpy as np
import onnxruntime as ort

from common import MODELS

FRAME = 1280  # 80 ms: one new embedding
WINDOW = 8  # embeddings seen by the classifier, about 1.3 s of audio


def _session(name: str) -> ort.InferenceSession:
    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    path = str(MODELS / 'oww' / f'{name}.onnx')
    return ort.InferenceSession(path, options, providers=['CPUExecutionProvider'])


class Embedder:
    def __init__(self) -> None:
        self._mel, self._embed = _session('melspectrogram'), _session('embedding_model')

    def mel(self, samples: np.ndarray) -> np.ndarray:
        """Return 32-band frames, one for each 10 ms. Expects 16-bit scale."""
        data = (samples * 32767).astype(np.float32)[None]
        return (
            self._mel.run(None, {self._mel.get_inputs()[0].name: data})[0].squeeze(
                (0, 1)
            )
            / 10
            + 2
        )

    def embed(self, windows: np.ndarray) -> np.ndarray:
        """Turn (n, 76, 32) windows into (n, 96) embeddings."""
        name = self._embed.get_inputs()[0].name
        parts = [
            self._embed.run(None, {name: windows[i : i + 256, :, :, None]})[0]
            for i in range(0, len(windows), 256)
        ]
        return np.concatenate(parts).reshape(-1, 96)

    def __call__(self, samples: np.ndarray) -> np.ndarray:
        """Return one embedding for each 80 ms; the k-th ends at 0.775 + 0.08 k s."""
        frames = self.mel(samples)
        starts = range(0, len(frames) - 76 + 1, 8)
        return self.embed(np.stack([frames[s : s + 76] for s in starts]))


def windows(embeddings: np.ndarray) -> np.ndarray:
    """Return every sequence of WINDOW embeddings, flattened."""
    view = np.lib.stride_tricks.sliding_window_view(embeddings, WINDOW, axis=0)
    return view.transpose(0, 2, 1).reshape(len(view), -1)
