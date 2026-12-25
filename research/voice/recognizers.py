"""Recognizers of the command that follows an activation."""

import json
import re
from typing import Protocol

import numpy as np
from common import MODELS, RATE
from virtual_assis.core.intents import Action, Intent, understand

INERT = (Action.IGNORE, Action.UNKNOWN)
BATCH = 8


class CommandRecognizer(Protocol):
    def __call__(self, samples: np.ndarray, wake: float) -> tuple[Intent, str]:
        """Return the command said after the wake word heard at ``wake`` seconds."""


def after_wake(text: str) -> Intent:
    """Read a transcript whose first word is VOX, however it was written.

    The detector already heard VOX, so the word itself does not matter. No list of
    accepted misspellings is needed.
    """
    words = re.findall(r"[\w']+", text)
    if len(words) <= 1:
        found = understand(text, awake=True)
        return Intent(Action.WAKE) if found.action in INERT else found
    for skip in (1, 0, 2):
        found = understand(' '.join(words[skip:]), awake=True)
        if found.action not in (*INERT, Action.WAKE):
            return found
    return Intent(Action.UNKNOWN)


class Parakeet:
    """Free transcription with the engine of the product."""

    def __init__(self, boost: float, hotwords: str = '', threads: int = 4) -> None:
        import sherpa_onnx

        folder = MODELS / 'parakeet'
        options = {}
        if boost:
            options = {
                'decoding_method': 'modified_beam_search',
                'hotwords_score': boost,
                'modeling_unit': 'bpe',
                'bpe_vocab': str(folder / 'bpe.vocab'),
            }
        self._hotwords = hotwords
        self._engine = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=str(folder / 'encoder.int8.onnx'),
            decoder=str(folder / 'decoder.int8.onnx'),
            joiner=str(folder / 'joiner.int8.onnx'),
            tokens=str(folder / 'tokens.txt'),
            model_type='nemo_transducer',
            num_threads=threads,
            **options,
        )

    def __call__(self, samples: np.ndarray, wake: float | None = None):
        hot = {'hotwords': self._hotwords} if self._hotwords else {}
        stream = self._engine.create_stream(**hot)
        stream.accept_waveform(RATE, samples)
        self._engine.decode_stream(stream)
        text = str(stream.result.text).strip()
        return text if wake is None else (after_wake(text), text)


class ParakeetCut(Parakeet):
    """Hear only what comes after VOX."""

    def __call__(self, samples: np.ndarray, wake: float):
        start = max(0, int((wake - 0.12) * RATE))
        text = super().__call__(
            np.concatenate([np.zeros(RATE // 5, np.float32), samples[start:]])
        )
        if len(re.findall(r"[\w']+", text)) == 0:
            return Intent(Action.WAKE), text
        # The end of VOX may still be there, so one extra word is accepted.
        words = re.findall(r"[\w']+", text)
        for skip in (0, 1):
            found = understand(' '.join(words[skip:]), awake=True)
            if found.action not in (*INERT, Action.WAKE):
                return found, text
        return Intent(
            Action.WAKE
            if len(words) == 1 and len(samples) / RATE - wake < 1
            else Action.UNKNOWN
        ), text


class ParakeetRetry:
    """Hear the whole phrase and, only if it is not a command, what follows VOX."""

    def __init__(self, boost: float = 0, hotwords: str = '') -> None:
        self._whole = Parakeet(boost, hotwords)
        self._cut = ParakeetCut.__new__(ParakeetCut)
        self._cut.__dict__ = self._whole.__dict__  # one model in memory

    def __call__(self, samples: np.ndarray, wake: float) -> tuple[Intent, str]:
        intent, text = self._whole(samples, wake)
        if intent.action not in INERT:
            return intent, text
        again, more = self._cut(samples, wake)
        text = f'{text} | {more}'
        return (again if again.action is not Action.WAKE else intent), text


# Closed commands as people say them, to score or restrict recognizers.
CLOSED = {
    'pt': [
        *('que horas são', 'que horas são agora', 'que hora é agora', 'qual é a hora'),
        *('me diga as horas', 'que dia é hoje', 'qual é a data de hoje'),
        *('qual a data de hoje', 'olá', 'oi', 'bom dia', 'boa tarde', 'boa noite'),
        *('encerrar', 'encerre', 'sair', 'parar', 'tchau', 'até logo'),
        *(
            f'{verb} {site}'
            for verb in ('abra', 'abre', 'abrir')
            for site in ('o google', 'a wikipédia', 'o youtube', 'o chatgpt')
        ),
    ],
    'en': [
        *('what time is it', 'what time is it now', 'what is the time'),
        *('what day is today', 'what day is it', 'what day is it today'),
        *('what is the date today', 'hello', 'hi', 'good morning', 'good afternoon'),
        *('good evening', 'exit', 'quit', 'stop', 'goodbye'),
        *(f'open {site}' for site in ('google', 'wikipedia', 'youtube', 'chatgpt')),
    ],
}
SEARCH = {
    'pt': (
        'pesquise',
        'procure',
        'busque',
        'pesquise por',
        'procure por',
        'busque por',
    ),
    'en': ('search for', 'look for', 'search'),
}
# Words missing from the small Vosk vocabularies, replaced by the nearest that exist.
SPLIT = {
    'pt': {'chatgpt': 'chat [unk]', 'wikipédia': '[unk] pedia'},
    'en': {'chatgpt': 'chat g p t'},
}
JOIN = {'chat g p t': 'chatgpt', 'chat': 'chatgpt', 'pedia': 'wikipédia'}


class VoskGrammar:
    """Kaldi models restricted to the closed commands. Arguments are not possible."""

    def __init__(self) -> None:
        import vosk

        vosk.SetLogLevel(-1)
        self._engines, self.missing = {}, {}
        for lang, folder in (('pt', 'small-pt-0.3'), ('en', 'small-en-us-0.15')):
            model = vosk.Model(str(MODELS / f'vosk-model-{folder}'))
            phrases = []
            for phrase in (*CLOSED[lang], *(f'{verb} [unk]' for verb in SEARCH[lang])):
                for whole, parts in SPLIT[lang].items():
                    phrase = phrase.replace(whole, parts)
                absent = [
                    word
                    for word in phrase.split()
                    if word != '[unk]' and model.vosk_model_find_word(word) < 0
                ]
                if absent:
                    self.missing.setdefault(lang, set()).update(absent)
                else:
                    phrases.append(phrase)
            grammar = json.dumps([*phrases, '[unk]'], ensure_ascii=False)
            engine = vosk.KaldiRecognizer(model, RATE, grammar)
            engine.SetWords(True)
            self._engines[lang] = engine

    def __call__(self, samples: np.ndarray, wake: float) -> tuple[Intent, str]:
        data = (samples[max(0, int((wake - 0.1) * RATE)) :] * 32767).astype(np.int16)
        best, best_score, heard = Intent(Action.UNKNOWN), 0.0, []
        for lang, engine in self._engines.items():
            engine.Reset()
            engine.AcceptWaveform(data.tobytes())
            result = json.loads(engine.FinalResult())
            words = result.get('result', [])
            known = [word for word in words if word['word'] != '[unk]']
            heard.append(f'{lang}: {result.get("text", "")}')
            if not known:
                continue
            text = ' '.join(word['word'] for word in known)
            for parts, whole in JOIN.items():
                if parts in text:
                    text = text.replace(parts, whole)
                    break
            intent = understand(
                text + ' ?' if text in SEARCH[lang] else text, awake=True
            )
            score = float(np.mean([word['conf'] for word in words]))
            if intent.action not in INERT and score > best_score:
                best, best_score = intent, score
        if all(line.split(':')[1].strip() in ('', '[unk]') for line in heard):
            # Nothing recognizable: VOX alone if there is no more sound.
            rest = samples[int((wake + 0.25) * RATE) :]
            level = np.abs(samples).max() * 0.1
            if not len(rest) or (np.abs(rest) > level).mean() < 0.01:
                best = Intent(Action.WAKE)
        return best, ' | '.join(heard)


class WhisperGrammar:
    """Whisper scores each closed command and is compared with its free transcript.

    A command is accepted when it explains the sound almost as well as the best free
    text; ``margin`` is the largest accepted loss of log probability.
    """

    def __init__(self, margin: float, size: str = 'fw-base') -> None:
        from faster_whisper import WhisperModel

        self._margin = margin
        self._model = WhisperModel(
            str(MODELS / size),
            device='cpu',
            compute_type='int8',
            cpu_threads=4,
            local_files_only=True,
        )
        tokenizer = self._model.hf_tokenizer
        self._start = {
            lang: [
                tokenizer.token_to_id(t)
                for t in (
                    '<|startoftranscript|>',
                    f'<|{lang}|>',
                    '<|transcribe|>',
                    '<|notimestamps|>',
                )
            ]
            for lang in ('pt', 'en')
        }
        self._phrases = {
            lang: [('VOX', Intent(Action.WAKE))]
            + [(f'VOX, {text}', understand(text, awake=True)) for text in CLOSED[lang]]
            for lang in ('pt', 'en')
        }
        self._tokens = {
            lang: [
                tokenizer.encode(' ' + text, add_special_tokens=False).ids
                for text, _ in phrases
            ]
            for lang, phrases in self._phrases.items()
        }

    def scores(self, samples: np.ndarray) -> tuple[float, str, float, Intent]:
        """Return free score and text, and the best closed score and its intent."""
        import ctranslate2

        features = self._model.feature_extractor(samples)
        frames = min(features.shape[-1], 3000)
        padded = np.zeros((features.shape[0], 3000), np.float32)
        padded[:, :frames] = features[:, :frames]
        encoded = self._model.encode(padded)
        array = np.array(encoded)
        free = []
        for lang, start in self._start.items():
            result = self._model.model.generate(
                encoded,
                [start],
                beam_size=1,
                max_length=60,
                return_scores=True,
                suppress_blank=True,
                length_penalty=0,
            )[0]
            text = self._model.hf_tokenizer.decode(result.sequences_ids[0])
            free.append((float(result.scores[0]), text.strip()))
        closed = []
        for lang, start in self._start.items():
            tokens = self._tokens[lang]
            # Larger batches overflow the stack of CTranslate2 4.9 on Windows.
            for first in range(0, len(tokens), BATCH):
                some = tokens[first : first + BATCH]
                batch = ctranslate2.StorageView.from_array(
                    np.repeat(array, len(some), 0)
                )
                found = self._model.model.align(
                    batch, start, some, [frames] * len(some)
                )
                for (_, intent), item in zip(
                    self._phrases[lang][first:], found, strict=False
                ):
                    chances = np.maximum(item.text_token_probs, 1e-9)
                    closed.append((float(np.log(chances).sum()), intent))
        best = max(closed, key=lambda item: item[0])
        return *max(free), *best

    def __call__(self, samples: np.ndarray, wake: float) -> tuple[Intent, str]:
        free, text, score, intent = self.scores(samples)
        heard = f'{text} [{free:.1f} {score:.1f}]'
        spoken = after_wake(text)
        if spoken.action is Action.SEARCH:
            return spoken, heard
        if score >= free - self._margin:
            return intent, heard
        return spoken if spoken.action is not Action.WAKE else Intent(
            Action.UNKNOWN
        ), heard
