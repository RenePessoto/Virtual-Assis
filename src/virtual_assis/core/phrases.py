"""What the assistant says."""

from collections.abc import Callable, Sequence
from datetime import datetime

Choose = Callable[[Sequence[str]], str]

MORNING = (
    'GOOD MORNING!!!!!',
    'SUNSHINE ON YOUR FACE!',
    'TIME TO WAKE UP!!',
    'OW! YOU REALLY NEED A COFFEE OR MORE!!!',
    'LETS GO TO THE BEACH. RIGHT NOW!',
    'DAY OFF?',
)
AFTERNOON = (
    'GOOD AFTERNOON',
    'LETS TAKE A BREAK?',
    'HAVE YOU ALREADY GOT LUNCH?',
    'ANOTHER COFFEE?',
)
NIGHT = (
    'GOOD NIGHT.',
    'TIME TO GO TO BED!',
    'zzzzz',
    'HOW WAS YOUR DAY?',
    'ENOUGH COFFEE!',
)
TITLES = ('Sir', 'Master', 'Creator', 'My Creator')
OPENINGS = (
    'Hi ',
    'Hello ',
    'Whats up! ',
    'Greetings ',
    'Namastê ',
    'Nice too see you!',
    'May I Help you?',
    'How Are You?',
)
WISHES = (
    "Hope you're having a great week",
    "Hope you're having a great day",
    "Hope you're doing well",
    "Hope you're doing good",
)
FAREWELLS = (
    'OK dok',
    'see you soon',
    'wish something else?',
    'if you need me, you know where to look for',
    'glad to help',
)


def current_time(now: datetime) -> str:
    """Return the date and time as a sentence."""
    return now.strftime('Today is: %A, %d %B %Y exactly at %H:%M:%S')


def greeting(now: datetime, choose: Choose) -> str:
    """Return a greeting for the time of day."""
    if now.hour < 12:
        return choose(MORNING)
    # Noon itself falls through to the night greetings, as in the original prototype.
    if 12 < now.hour < 18:
        return choose(AFTERNOON)
    return choose(NIGHT)


def welcome(user_name: str, now: datetime, choose: Choose) -> str:
    """Return the full welcome message."""
    addressee = choose((*TITLES, user_name))
    opening = choose(OPENINGS)
    wish = choose(WISHES)
    return f'\n{greeting(now, choose)}\n{opening} {addressee}, {wish}!\n'
