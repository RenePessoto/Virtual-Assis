"""What each phrase means, and what must not be taken as a command."""

import pytest

from virtual_assis.core.intents import Action, Intent, understand

PT, EN = 'pt', 'en'


@pytest.mark.parametrize(
    ('phrase', 'action', 'language', 'target'),
    [
        ('VOX, que horas são?', Action.TELL_TIME, PT, ''),
        ('VOX, que dia é hoje?', Action.TELL_DATE, PT, ''),
        ('VOX, bom dia!', Action.GREET, PT, ''),
        ('VOX, olá', Action.GREET, PT, ''),
        ('VOX, abra o Google', Action.OPEN_SITE, PT, 'google'),
        ('VOX, abrir a Wikipédia.', Action.OPEN_SITE, PT, 'wikipedia'),
        ('VOX, abra o ChatGPT', Action.OPEN_SITE, PT, 'chatgpt'),
        ('VOX, pesquise por receita de bolo', Action.SEARCH, PT, 'receita de bolo'),
        ('VOX, abre o YouTube', Action.OPEN_SITE, PT, 'youtube'),
        ('VOX, encerrar', Action.EXIT, PT, ''),
        ('VOX, até logo!', Action.EXIT, PT, ''),
        ('VOX, what time is it?', Action.TELL_TIME, EN, ''),
        ('VOX, what day is today?', Action.TELL_DATE, EN, ''),
        ('VOX, good morning', Action.GREET, EN, ''),
        ('VOX, open YouTube', Action.OPEN_SITE, EN, 'youtube'),
        ('VOX. OpenChat GPT', Action.OPEN_SITE, EN, 'chatgpt'),
        ('VOX, search for chocolate cake', Action.SEARCH, EN, 'chocolate cake'),
        ('VOX, exit', Action.EXIT, EN, ''),
    ],
)
def test_understands_commands(phrase, action, language, target):
    assert understand(phrase) == Intent(action, language, target)


@pytest.mark.parametrize('phrase', ['vox EXIT', 'VOX... exit!!!', '  Vox,exit ', 'VOX'])
def test_case_and_punctuation_do_not_matter(phrase):
    expected = Action.WAKE if phrase == 'VOX' else Action.EXIT

    assert understand(phrase).action is expected


@pytest.mark.parametrize(
    'phrase',
    [
        'que horas são?',
        'open Google',
        'exit',
        'the box is open',
        'vou abrir o Google',
        'você pode encerrar',
        'volte logo',
        'vote em abrir a janela',
        'eu disse VOX, encerrar',
        '',
        '...',
    ],
)
def test_ignores_phrases_that_do_not_start_with_the_wake_word(phrase):
    assert understand(phrase).action is Action.IGNORE


@pytest.mark.parametrize(
    'phrase',
    [
        'VOX, sometimes I sing',
        'VOX, what time does the store open',
        'VOX, the exit is over there',
        'VOX, reopen the case',
        'VOX, conte uma piada',
        'VOX, a que horas sai o ônibus',
        'VOX, abra a janela',
        'VOX, search for',
        'VOX, pesquise',
    ],
)
def test_words_inside_other_phrases_are_not_commands(phrase):
    assert understand(phrase).action is Action.UNKNOWN


@pytest.mark.parametrize('heard', ['Box', 'Fox', 'Vote', 'Voz', 'Volte'])
def test_common_mishearings_of_the_wake_word_need_a_complete_command(heard):
    assert understand(f'{heard}, open Google').action is Action.OPEN_SITE
    assert understand(f'{heard} em branco').action is Action.IGNORE
    assert understand(heard).action is Action.IGNORE


def test_repeated_wake_word_counts_once():
    assert understand('VOX, VOX, hello').action is Action.GREET
    assert understand('VOX VOX VOX').action is Action.WAKE


def test_wake_word_written_in_cyrillic_by_the_recognizer():
    assert understand('Вокс.').action is Action.WAKE


def test_small_recognition_errors_are_accepted():
    assert understand('VOX, abro o Youtube!').target == 'youtube'
    assert understand('VOX INCERRAR').action is Action.EXIT


def test_no_wake_word_is_needed_right_after_waking():
    assert understand('que horas são?', awake=True).action is Action.TELL_TIME
    assert understand('conte uma piada', awake=True).action is Action.UNKNOWN
    assert understand('VOX, exit', awake=True).action is Action.EXIT
