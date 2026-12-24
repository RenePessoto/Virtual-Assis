"""Find out what a phrase asks for, in Portuguese or English."""

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from enum import StrEnum
from typing import Literal

Language = Literal['pt', 'en']


class Action(StrEnum):
    IGNORE = 'ignore'  # not addressed to VOX
    UNKNOWN = 'unknown'  # addressed to VOX, but not a known command
    WAKE = 'wake'
    GREET = 'greet'
    TELL_TIME = 'tell_time'
    TELL_DATE = 'tell_date'
    OPEN_SITE = 'open_site'
    SEARCH = 'search'
    EXIT = 'exit'


@dataclass(frozen=True)
class Intent:
    action: Action
    language: Language | None = None
    target: str = ''


WAKE_WORD = 'vox'
# What recognizers often write instead of "VOX". Accepted only before a full command.
MISHEARD_WAKE_WORDS = {
    'box',
    'fox',
    'vock',
    'vocs',
    'voks',
    'volte',
    'vot',
    'vote',
    'votes',
    'votos',
    'voz',
}

# How similar a phrase must be to a command, to forgive small recognition errors.
SIMILARITY = 0.85

_PHRASES: dict[Language, dict[Action, tuple[str, ...]]] = {
    'pt': {
        Action.TELL_TIME: (
            'que horas sao',
            'que horas sao agora',
            'que hora e agora',
            'qual e a hora',
            'me diga as horas',
        ),
        Action.TELL_DATE: (
            'que dia e hoje',
            'qual e a data de hoje',
            'qual a data de hoje',
        ),
        Action.GREET: ('ola', 'oi', 'bom dia', 'boa tarde', 'boa noite'),
        Action.EXIT: ('encerrar', 'encerre', 'sair', 'parar', 'tchau', 'ate logo'),
    },
    'en': {
        Action.TELL_TIME: (
            'what time is it',
            'what time is it now',
            'what is the time',
        ),
        Action.TELL_DATE: (
            'what day is today',
            'what day is it',
            'what day is it today',
            'what is the date today',
        ),
        Action.GREET: ('hello', 'hi', 'good morning', 'good afternoon', 'good evening'),
        Action.EXIT: ('exit', 'quit', 'stop', 'goodbye'),
    },
}
_OPEN: dict[Language, tuple[str, ...]] = {
    'pt': tuple(
        f'{verb}{article}'
        for verb in ('abra', 'abre', 'abrir')
        for article in ('', ' o', ' a')
    ),
    'en': ('open', 'open the'),
}
SITE_NAMES = ('google', 'wikipedia', 'youtube', 'chatgpt')
_SEARCH: dict[Language, re.Pattern[str]] = {
    'pt': re.compile(r'(?:pesquis|procur|busc|busqu)(?:e|a|ar) (?:por )?(?!por$)(.+)'),
    'en': re.compile(r'(?:search for|look for|search) (?!for$)(.+)'),
}


def _all_commands() -> dict[str, Intent]:
    """Map each complete command, written without spaces, to its intent."""
    commands = {
        phrase.replace(' ', ''): Intent(action, language)
        for language, actions in _PHRASES.items()
        for action, phrases in actions.items()
        for phrase in phrases
    }
    for language, openings in _OPEN.items():
        for opening in openings:
            for site in SITE_NAMES:
                key = opening.replace(' ', '') + site
                commands[key] = Intent(Action.OPEN_SITE, language, site)
    return commands


_COMMANDS = _all_commands()


def understand(phrase: str, awake: bool = False) -> Intent:
    """Return what the phrase asks for.

    When ``awake``, VOX has just been called and the wake word is optional.
    """
    words = normalize(phrase).split()
    while words[:2] == [WAKE_WORD, WAKE_WORD]:
        words.pop(0)
    if not words:
        return Intent(Action.IGNORE)
    first, rest = words[0], ' '.join(words[1:])
    if first == WAKE_WORD:
        if not rest:
            return Intent(Action.WAKE)
        return _command(rest) or Intent(Action.UNKNOWN)
    if awake:
        return _command(' '.join(words)) or Intent(Action.UNKNOWN)
    if first in MISHEARD_WAKE_WORDS:
        return _command(rest) or Intent(Action.IGNORE)
    return Intent(Action.IGNORE)


def normalize(text: str) -> str:
    """Return lowercase words without accents or punctuation."""
    text = text.lower().replace('вокс', WAKE_WORD)  # written so by some recognizers
    decomposed = unicodedata.normalize('NFKD', text)
    plain = ''.join(char for char in decomposed if not unicodedata.combining(char))
    return ' '.join(re.findall(r'[a-z0-9]+', plain))


def _command(words: str) -> Intent | None:
    for language, pattern in _SEARCH.items():
        if match := pattern.fullmatch(words):
            return Intent(Action.SEARCH, language, match[1])

    def similarity(command: str) -> float:
        return SequenceMatcher(None, command, words.replace(' ', '')).ratio()

    best = max(_COMMANDS, key=similarity)
    return _COMMANDS[best] if similarity(best) >= SIMILARITY else None
