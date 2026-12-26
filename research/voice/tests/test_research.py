"""Checks of the experiment itself. Needs no model, audio or microphone.

Usage: python -m pytest research/voice/tests
"""

import itertools
import re
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from commands import judge  # noqa: E402
from common import mix, rate_limit, read_csv, rms, wilson  # noqa: E402
from ctc_grammar import CtcPhrases  # noqa: E402
from detectors import spaced  # noqa: E402
from errors import classify  # noqa: E402
from recognizers import after_wake  # noqa: E402
from synthesize import VOICES  # noqa: E402
from vad import join  # noqa: E402
from virtual_assis.core.intents import Action, Intent  # noqa: E402


@pytest.mark.parametrize(
    ('phrase', 'heard', 'cause'),
    [
        ('VOX, bom dia', 'VOX, bom dia.', ''),
        ('VOX, bom dia', 'Bom dia!', 'wake_word'),
        ('VOX', 'Fox.', 'wake_word'),
        ('VOX, encerrar', 'VOX vai serrar.', 'command'),
        ('VOX, tchau', 'Взлом с чего?', 'wake_word+command'),
        ('VOX, pesquise bolo', 'VOX, pesquise gobo', 'argument'),
        ('bom dia, tudo bem?', 'Fox, bom dia', 'false_activation'),
    ],
)
def test_errors_are_attributed_to_one_stage(phrase, heard, cause):
    assert classify(phrase, heard)['cause'] == cause


def test_wrong_argument_counts_as_wrong_action():
    assert classify('VOX, pesquise bolo', 'VOX, pesquise gobo')['wrong_action'] == '1'
    row = {'action': 'search', 'target': 'bolo'}
    assert judge(row, Intent(Action.SEARCH, 'pt', 'gobo'))['wrong_action'] == 1
    assert judge(row, Intent(Action.UNKNOWN))['wrong_action'] == 0


@pytest.mark.parametrize(
    ('text', 'action'),
    [
        ('Fox, que horas são?', Action.TELL_TIME),
        ('Bom dia!', Action.GREET),
        ('W Alks, que horas são agora?', Action.TELL_TIME),
        ('Thoughts.', Action.WAKE),
        ('', Action.WAKE),
        ('Вокс Ой.', Action.UNKNOWN),
        ('VOX, abra a janela', Action.UNKNOWN),
    ],
)
def test_text_after_an_activation(text, action):
    assert after_wake(text).action is action


def test_sets_do_not_share_voices_or_training_speakers():
    names = {
        name: {voice for voices in VOICES[name].values() for voice in voices}
        for name in VOICES
    }
    assert not names['tune'] & names['validation']
    for voice, speaker in names['tune'] | names['validation']:
        assert 'libritts' not in voice or speaker >= 600
        assert 'vctk' not in voice or speaker >= 70


def test_labels_are_complete():
    for name in ('tune', 'validation'):
        for row in read_csv(HERE / 'data' / f'{name}.csv'):
            assert row['action'] in {str(action) for action in Action}
            assert (row['kind'] in ('similar', 'other')) == (row['action'] == 'ignore')


def test_noise_has_the_requested_level():
    rng = np.random.default_rng(0)
    speech, noise = rng.normal(size=16000) * 0.1, rng.normal(size=16000)
    added = mix(speech, noise, 10) - speech
    assert 20 * np.log10(rms(speech) / rms(added)) == pytest.approx(10, abs=0.2)


def test_statistics():
    low, high = wilson(95, 100)
    assert low == pytest.approx(0.888, abs=0.002)
    assert high == pytest.approx(0.978, abs=0.002)
    assert rate_limit(0, 3) == pytest.approx(1.0, abs=0.01)  # the rule of three


def test_repeated_detections_count_once():
    assert spaced([1.0, 1.1, 2.0, 4.0]) == [1.0, 4.0]


def test_experiments_cannot_listen_act_or_send_audio():
    forbidden = (
        r'PyAudio|sounddevice|speech_recognition|webbrowser|requests|urllib|socket'
        r'|Microphone\b'
    )
    for path in HERE.glob('*.py'):
        text = path.read_text(encoding='utf-8')
        if path.name == 'fetch.py':  # downloads the public files, and nothing else
            text = text.replace('import urllib.request', '')
            text = text.replace('urllib.request.urlretrieve(', '')
        if path.name == 'vad.py':  # the way alpha.2 cuts phrases, fed from memory
            text = text.replace('import speech_recognition as sr', '')
        assert not re.search(forbidden, text), path.name


def test_a_phrase_ends_after_the_chosen_silence():
    second = round(1 / 0.032)
    chances = [0.0] * second + [0.9] * second + [0.0] * second
    ((start, end),) = join(chances, threshold=0.5, silence=0.5)
    assert start == pytest.approx(0.7, abs=0.05)  # a little before the speech
    assert end == pytest.approx(2.5, abs=0.05)
    assert join([0.1] * 100, 0.5, 0.5) == []


def test_a_phrase_never_exceeds_the_limit():
    lengths = [end - start for start, end in join([0.9] * 1000, 0.5, 0.5)]
    assert max(lengths) <= 10.4


def test_ctc_grammar_agrees_with_listing_every_path():
    rng = np.random.default_rng(3)
    chances = np.log(rng.dirichlet(np.ones(4), size=6))
    phrases = [[1], [1, 2], [2, 2], [3, 1, 3]]
    expected = []
    for phrase in phrases:
        total = 0.0
        for path in itertools.product(range(4), repeat=6):
            letters = [key for key, _ in itertools.groupby(path) if key]
            if letters == phrase:
                total += np.exp(sum(chances[i, c] for i, c in enumerate(path)))
        expected.append(np.log(total))
    assert CtcPhrases(phrases).score(chances) == pytest.approx(expected)


def test_interrupted_extraction_starts_again(tmp_path, monkeypatch):
    import hashlib

    import fetch

    (tmp_path / 'data').mkdir()
    (tmp_path / 'data' / 'sources.csv').write_text(
        'file,url,sha256,extract_to\n'
        f'dl/a.zip,https://example,{hashlib.sha256(b"a").hexdigest()},audio\n'
    )
    monkeypatch.setattr(fetch, 'HERE', tmp_path)
    monkeypatch.setattr(fetch, 'LOCAL', tmp_path)
    monkeypatch.setattr(
        fetch.urllib.request, 'urlretrieve', lambda _, path: path.write_bytes(b'a')
    )

    def interrupted(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(fetch, 'extract', interrupted)
    with pytest.raises(KeyboardInterrupt):
        fetch.main(only_check=False)
    assert not (tmp_path / 'dl' / 'a.zip').exists()

    extracted = []
    monkeypatch.setattr(fetch, 'extract', lambda *args: extracted.append(args))
    fetch.main(only_check=False)
    assert extracted
    assert (tmp_path / 'dl' / 'a.zip').exists()
