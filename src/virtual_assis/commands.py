"""Turn a recognized phrase into an action."""

import sys
import webbrowser
from urllib.parse import quote_plus

from virtual_assis import phrases
from virtual_assis.speech import speak

# Keyword in the phrase, what is said (if anything) and the address opened.
SITES = (
    ('google', 'Opening Google for you.', 'https://www.google.com'),
    ('wikipedia', 'The Wikipedia is open.', 'https://en.wikipedia.org/wiki/'),
    ('youtube', 'Here is your YouTube.', 'https://www.youtube.com'),
    ('chat gpt', None, 'https://chat.openai.com/chat'),
)


def run_command(phrase, user_name):
    """Run the command in the phrase; return True when it was a question about time."""
    if any(word in phrase for word in ('time', 'hour', 'today')):
        speak(phrases.current_time())
        return True
    if 'exit' in phrase or 'quit' in phrase:
        say_goodbye()
    elif 'assis' in phrase:
        say_welcome(user_name)
    elif 'open' in phrase:
        open_site(phrase.lower().split('open')[1])
    return False


def say_welcome(user_name):
    message = phrases.welcome(user_name)
    print(message)
    speak(message)


def say_goodbye():
    message = phrases.farewell()
    print(message)
    print('finalizing...')
    speak(message)
    sys.exit()


def open_site(target):
    """Open a known site, or search for anything else."""
    for keyword, message, url in SITES:
        if keyword in target:
            if message:
                speak(message)
            webbrowser.open_new_tab(url)
            return
    speak(f'Searching for {target}.')
    webbrowser.open(f'https://www.google.com/search?q={quote_plus(target.strip())}')
