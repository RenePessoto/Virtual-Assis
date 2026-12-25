"""Generate the synthetic recordings of one set, from data/phrases.csv.

Usage: python synthesize.py tune|validation|fresh

"fresh" says the validation phrases with a third voice generator, for a second unseen
test.

No recording of a set shares a voice with another set. Every phrase is saved clean and
in one other condition, chosen in rotation: white noise, babble or echo.
"""

import re
import sys

import numpy as np

from common import (
    AUDIO,
    HERE,
    MODELS,
    RATE,
    load,
    mix,
    read_csv,
    reverberate,
    save,
    trim,
    write_csv,
)

# Piper voice, speaker. Speakers 0-599 (libritts_r) and 0-69 (vctk) are for training.
VOICES = {
    'tune': {
        'pt': [('pt_BR-cadu', 0), ('pt_BR-jeff', 0), ('pt_BR-faber', 0)]
        + [('pt_BR-edresson', 0)],
        'en': [('en_US-libritts_r', n) for n in (610, 640, 670, 700, 720, 740)]
        + [('en_GB-vctk', n) for n in (72, 85)],
    },
    'validation': {
        'pt': [('supertonic', n) for n in range(10)],
        'en': [('supertonic', n) for n in range(10)]
        + [('en_US-libritts_r', n) for n in (760, 800, 840, 880)]
        + [('en_GB-vctk', n) for n in (95, 105)],
    },
    'fresh': {  # Dora, Alex and Santa; four American and four British voices
        'pt': [('kokoro', n) for n in (42, 43, 44)],
        'en': [('kokoro', n) for n in (2, 9, 14, 16, 21, 22, 26, 27)],
    },
}
# Kokoro writes some pairs of sounds of espeak-ng with one symbol.
KOKORO_SYMBOLS = {'eɪ': 'A', 'aɪ': 'I', 'ɔɪ': 'Y', 'aʊ': 'W', 'oʊ': 'O', 'əʊ': 'Q'}
KOKORO_SYMBOLS |= {'tʃ': 'ʧ', 'dʒ': 'ʤ', 'ɚ': 'əɹ', 'ɝ': 'ɜɹ'}
CONDITIONS = ('white_10dB', 'babble_10dB', 'echo_15dB')


class Voices:
    def __init__(self) -> None:
        self._loaded = {}

    def say(self, name: str, speaker: int, text: str, lang: str) -> np.ndarray:
        """Return trimmed speech at 16 kHz."""
        import soxr

        if name == 'supertonic':
            samples, rate = self._supertonic(speaker, text, lang)
        elif name == 'kokoro':
            samples, rate = self._kokoro(speaker, text, lang)
        else:
            samples, rate = self._piper(name, speaker, text)
        return trim(soxr.resample(samples, rate, RATE)).astype(np.float32)

    def _piper(self, name, speaker, text):
        import onnxruntime
        from piper import PiperVoice, SynthesisConfig

        if name not in self._loaded:
            path = MODELS / 'piper' / f'{name}-medium.onnx'
            self._loaded[name] = PiperVoice.load(path)
            # One thread each, so that several processes can work side by side.
            options = onnxruntime.SessionOptions()
            options.intra_op_num_threads = options.inter_op_num_threads = 1
            self._loaded[name].session = onnxruntime.InferenceSession(
                str(path), options, providers=['CPUExecutionProvider']
            )
        voice = self._loaded[name]
        config = SynthesisConfig(speaker_id=speaker)
        chunks = list(voice.synthesize(text, config))
        joined = np.concatenate([chunk.audio_float_array for chunk in chunks])
        return joined, chunks[0].sample_rate

    def _supertonic(self, speaker, text, lang):
        import sherpa_onnx as so

        if 'supertonic' not in self._loaded:
            folder = next(MODELS.glob('*supertonic*'))
            model = so.OfflineTtsSupertonicModelConfig(
                duration_predictor=str(folder / 'duration_predictor.int8.onnx'),
                text_encoder=str(folder / 'text_encoder.int8.onnx'),
                vector_estimator=str(folder / 'vector_estimator.int8.onnx'),
                vocoder=str(folder / 'vocoder.int8.onnx'),
                tts_json=str(folder / 'tts.json'),
                unicode_indexer=str(folder / 'unicode_indexer.bin'),
                voice_style=str(folder / 'voice.bin'),
            )
            config = so.OfflineTtsConfig(
                model=so.OfflineTtsModelConfig(supertonic=model, num_threads=2)
            )
            self._loaded['supertonic'] = so.OfflineTts(config)
        options = so.GenerationConfig()
        options.sid = speaker
        options.num_steps = 8
        options.extra = {'lang': lang}
        audio = self._loaded['supertonic'].generate(text, options)
        return np.asarray(audio.samples, np.float32), audio.sample_rate

    def _kokoro(self, speaker, text, lang):
        """Run the model directly: Sherpa-ONNX skips Portuguese words with it."""
        import onnxruntime as ort
        from piper.phonemize_espeak import EspeakPhonemizer

        folder = next(MODELS.glob('kokoro*'))
        if 'kokoro' not in self._loaded:
            tokens = {}
            for line in (folder / 'tokens.txt').read_text(encoding='utf-8').split('\n'):
                if line:
                    symbol, number = line.rsplit(' ', 1)
                    tokens[symbol] = int(number)
            styles = np.fromfile(folder / 'voices.bin', np.float32)
            self._loaded['kokoro'] = (
                ort.InferenceSession(
                    str(folder / 'model.int8.onnx'), providers=['CPUExecutionProvider']
                ),
                tokens,
                styles.reshape(-1, 510, 256),
                EspeakPhonemizer(),
            )
        session, tokens, styles, phonemizer = self._loaded['kokoro']
        accent = {'pt': 'pt-br', 'en': 'en-gb-x-rp' if speaker >= 20 else 'en-us'}[lang]
        said = ''.join(''.join(part) for part in phonemizer.phonemize(accent, text))
        for old, new in KOKORO_SYMBOLS.items():
            said = said.replace(old, new)
        codes = [tokens[symbol] for symbol in said if symbol in tokens]
        names = [item.name for item in session.get_inputs()]
        inputs = {
            names[0]: np.array([[0, *codes, 0]], np.int64),
            names[1]: styles[speaker, len(codes)][None],
            names[2]: np.array([1.0], np.float32),
        }
        return session.run(None, inputs)[0].ravel(), 24000


def babble(rng: np.random.Generator, files: list, seconds: float = 12) -> np.ndarray:
    """Mix five people talking at the same time."""
    total = np.zeros(int(seconds * RATE), np.float32)
    for index in rng.choice(len(files), 5, replace=False):
        voice = np.resize(load(files[index]), len(total))
        total += voice / (np.sqrt(np.mean(voice**2)) + 1e-9)
    return total


def pad(speech: np.ndarray) -> np.ndarray:
    level = 0.3 / np.abs(speech).max()
    return np.pad(speech * level, (int(0.5 * RATE), int(0.7 * RATE)))


def main(name: str) -> None:
    rng = np.random.default_rng({'tune': 1, 'validation': 2, 'fresh': 3}[name])
    # Real people: FLEURS dev for tuning, LibriSpeech and MLS test for validation.
    folders = {'tune': ('fleurs_*_dev',), 'validation': ('ls_test', 'mls_pt_test')}
    folders['fresh'] = folders['validation']
    files = [
        path
        for folder in folders[name]
        for root in sorted(AUDIO.glob(folder))
        for path in sorted(root.rglob('*'))
        if path.suffix in ('.wav', '.flac')
    ]
    crowds = [babble(rng, files) for _ in range(8)]
    voices, rows, turn = Voices(), [], 0
    phrases = [row for row in read_csv(HERE / 'data' / 'phrases.csv')]
    source = 'tune' if name == 'tune' else 'validation'
    for lang, speakers in VOICES[name].items():
        chosen = [row for row in phrases if (row['set'], row['lang']) == (source, lang)]
        for voice, speaker in speakers:
            for index, phrase in enumerate(chosen):
                clean = pad(voices.say(voice, speaker, phrase['text'], lang))
                other = CONDITIONS[turn % 3]
                turn += 1
                noise = rng.normal(size=len(clean)).astype(np.float32)
                if other == 'white_10dB':
                    changed = mix(clean, noise, 10)
                elif other == 'babble_10dB':
                    changed = mix(clean, crowds[turn % 8], 10)
                else:
                    changed = mix(reverberate(clean, 0.4, rng), noise, 15)
                for condition, samples in (('clean', clean), (other, changed)):
                    short = re.sub(r'\W', '', voice)
                    file = f'{lang}_{short}{speaker}_{index:02}_{condition}.wav'
                    save(AUDIO / name / file, samples)
                    rows.append(
                        {'file': file, 'voice': f'{voice}:{speaker}'}
                        | {'condition': condition}
                        | {key: phrase[key] for key in phrase if key != 'set'}
                    )
            print(voice, speaker, lang, len(rows), flush=True)
    write_csv(HERE / 'data' / f'{name}.csv', rows)


if __name__ == '__main__':
    main(sys.argv[1])
