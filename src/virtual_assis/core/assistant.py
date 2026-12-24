"""Listen to phrases and carry out the commands in them."""

import logging
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from urllib.parse import quote_plus

from virtual_assis.core import phrases
from virtual_assis.core.ports import (
    NotUnderstoodError,
    RecognitionUnavailableError,
    Speaker,
    SpeechRecognizer,
)

logger = logging.getLogger(__name__)

# Keyword in the phrase, what is said (if anything) and the address opened.
SITES = (
    ('google', 'Opening Google for you.', 'https://www.google.com'),
    ('wikipedia', 'The Wikipedia is open.', 'https://en.wikipedia.org/wiki/'),
    ('youtube', 'Here is your YouTube.', 'https://www.youtube.com'),
    ('chat gpt', None, 'https://chat.openai.com/chat'),
)


@dataclass(frozen=True)
class Assistant:
    recognizer: SpeechRecognizer
    speaker: Speaker
    open_url: Callable[[str], object]
    show: Callable[[str], None]
    now: Callable[[], datetime]
    choose: Callable[[Sequence[str]], str]
    user_name: str

    def run(self) -> None:
        """Listen and answer until the user asks to stop."""
        logger.info('assistant.started')
        while self._listen_once():
            pass
        logger.info('assistant.stopped')

    def _listen_once(self) -> bool:
        """Handle one phrase; return False when the user asked to stop."""
        try:
            phrase = self.recognizer.listen(lambda: self.show('Say something...'))
        except NotUnderstoodError:
            logger.info('recognition.failed', extra={'reason': 'not_understood'})
            self.show("Don't get it!Say again, please")
            self.show('Error: UnknownValueError')
            return True
        except RecognitionUnavailableError:
            logger.warning('recognition.failed', extra={'reason': 'unavailable'})
            self.show('could not request results')
            self.show('Error: RequestError')
            return True
        return self._answer(phrase)

    def _answer(self, phrase: str) -> bool:
        """Carry out the command in the phrase; return False to stop listening."""
        self.show(f'{self.user_name} said: {phrase}')
        if any(word in phrase for word in ('time', 'hour', 'today')):
            _log_command('time')
            self.speaker.speak(phrases.current_time(self.now()))
            return True
        if 'exit' in phrase or 'quit' in phrase:
            _log_command('exit')
            self._say_goodbye()
            return False
        if 'assis' in phrase:
            self._welcome()
        elif 'open' in phrase:
            self._open_site(phrase.lower().split('open')[1])

        if 'Assis' in phrase:
            self.show('Keyword "Assis" recognized, triggering assistant...')
            self._welcome()
        elif 'Stop' in phrase:
            _log_command('stop')
            return False
        self.show(f'Successfully recognized user command: {phrase}')
        return True

    def _welcome(self) -> None:
        _log_command('welcome')
        message = phrases.welcome(self.user_name, self.now(), self.choose)
        self.show(message)
        self.speaker.speak(message)

    def _say_goodbye(self) -> None:
        message = self.choose(phrases.FAREWELLS)
        self.show(message)
        self.show('finalizing...')
        self.speaker.speak(message)

    def _open_site(self, target: str) -> None:
        """Open a known site, or search for anything else."""
        for keyword, message, url in SITES:
            if keyword in target:
                _log_command('open_site')
                if message:
                    self.speaker.speak(message)
                self.open_url(url)
                return
        _log_command('search')
        self.speaker.speak(f'Searching for {target}.')
        query = quote_plus(target.strip())
        self.open_url(f'https://www.google.com/search?q={query}')


def _log_command(name: str) -> None:
    # Only the command name: what the user said must never reach the log.
    logger.info('command.executed', extra={'command': name})
