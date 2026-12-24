"""The dialogue: listen, understand, act and answer, reporting each step apart."""

import logging
from collections.abc import Callable
from datetime import datetime
from urllib.parse import quote_plus

from virtual_assis.core import replies
from virtual_assis.core.intents import Action, Intent, Language, understand
from virtual_assis.core.ports import (
    InputEndedError,
    Listener,
    NothingHeardError,
    NotUnderstoodError,
    Speaker,
    SpeechError,
)

logger = logging.getLogger(__name__)

# How each site is called in the answers, and its address.
SITES: dict[str, dict[Language, tuple[str, str]]] = {
    'google': {
        'pt': ('o Google', 'https://www.google.com/'),
        'en': ('Google', 'https://www.google.com/'),
    },
    'wikipedia': {
        'pt': ('a Wikipédia', 'https://pt.wikipedia.org/'),
        'en': ('Wikipedia', 'https://en.wikipedia.org/'),
    },
    'youtube': {
        'pt': ('o YouTube', 'https://www.youtube.com/'),
        'en': ('YouTube', 'https://www.youtube.com/'),
    },
    'chatgpt': {
        'pt': ('o ChatGPT', 'https://chatgpt.com/'),
        'en': ('ChatGPT', 'https://chatgpt.com/'),
    },
}


class Assistant:
    def __init__(
        self,
        listener: Listener,
        speaker: Speaker,
        open_url: Callable[[str], bool],
        show: Callable[[str], None],
        now: Callable[[], datetime],
        language: Language = 'pt',
    ) -> None:
        self._listener = listener
        self._speaker = speaker
        self._open_url = open_url
        self._show = show
        self._now = now
        self._language = language  # of the last command
        self._awake = False  # just called; the next phrase needs no wake word

    def run(self) -> None:
        """Listen and answer until the user asks to stop or the input ends."""
        logger.info('assistant.started')
        while self._listen_once():
            pass
        logger.info('assistant.stopped')

    def _listen_once(self) -> bool:
        """Handle one phrase; return False to stop."""
        awake, self._awake = self._awake, False
        try:
            texts = self._listener.listen(lambda: self._show_ready(awake))
        except InputEndedError:
            return False
        except NothingHeardError:
            logger.debug('speech.failed', extra={'reason': 'silence'})
            return True
        except NotUnderstoodError:
            logger.info('speech.failed', extra={'reason': 'no_words'})
            self._show('Sem palavras reconhecidas / No words recognized')
            if awake:
                self._answer(replies.NOT_UNDERSTOOD[self._language])
            return True

        logger.info('speech.transcribed')
        text, intent = _best(texts, awake)
        logger.info('intent.recognized', extra={'action': str(intent.action)})
        self._show(f'Ouvi / Heard: {text}')
        self._language = intent.language or self._language
        return self._act(intent)

    def _show_ready(self, awake: bool) -> None:
        self._show(
            'Diga o comando / Say the command'
            if awake
            else 'Diga "VOX" e o comando / Say "VOX" and the command'
        )

    def _act(self, intent: Intent) -> bool:
        """Carry out the intent and answer; return False to stop."""
        language = self._language
        match intent.action:
            case Action.IGNORE:
                self._show('Ignorado: não começa com VOX / Ignored: no VOX')
            case Action.UNKNOWN:
                self._answer(replies.NOT_UNDERSTOOD[language])
            case Action.WAKE:
                self._awake = True
                self._answer(replies.AWAKE[language])
            case Action.GREET:
                self._complete(intent, replies.greeting(language, self._now()))
            case Action.TELL_TIME:
                self._complete(intent, replies.time(language, self._now()))
            case Action.TELL_DATE:
                self._complete(intent, replies.date(language, self._now()))
            case Action.OPEN_SITE:
                name, url = SITES[intent.target][language]
                self._open(intent, url, name, replies.OPENED[language].format(name))
            case Action.SEARCH:
                url = f'https://www.google.com/search?q={quote_plus(intent.target)}'
                done = replies.SEARCHED[language].format(intent.target)
                self._open(intent, url, replies.BROWSER[language], done)
            case Action.EXIT:
                self._complete(intent, replies.GOODBYE[language])
                return False
        return True

    def _open(self, intent: Intent, url: str, name: str, done: str) -> None:
        if self._open_url(url):
            self._complete(intent, done)
            return
        logger.error('action.failed', extra={'action': str(intent.action)})
        self._show(f'{intent.action}: failed')
        self._answer(replies.NOT_OPENED[self._language].format(name))

    def _complete(self, intent: Intent, answer: str) -> None:
        """Report an action that really happened, and answer."""
        logger.info('action.executed', extra={'action': str(intent.action)})
        self._show(f'{intent.action}: done')
        self._answer(answer)

    def _answer(self, text: str) -> None:
        self._show(f'VOX: {text}')
        try:
            self._speaker.speak(text, self._language)
        except SpeechError as error:
            logger.error('response.failed', extra={'reason': type(error).__name__})
            self._show(f'Resposta sem voz / Answer not spoken: {error}')
        else:
            logger.info('response.spoken')


def _best(texts: tuple[str, ...], awake: bool) -> tuple[str, Intent]:
    """Choose the first text with a command, or else the first one meant for VOX."""
    options = [(text, understand(text, awake)) for text in texts]
    for unwanted in ({Action.IGNORE, Action.UNKNOWN}, {Action.IGNORE}):
        for option in options:
            if option[1].action not in unwanted:
                return option
    return options[0]
