"""What the assistant says."""

import random
from datetime import datetime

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


def current_time():
    """Return the current date and time as a sentence."""
    return datetime.now().strftime('Today is: %A, %d %B %Y exactly at %H:%M:%S')


def greeting():
    """Return a greeting for the time of day."""
    hour = datetime.now().hour
    if hour < 12:
        return random.choice(MORNING)
    # Noon itself falls through to the night greetings, as in the original prototype.
    if 12 < hour < 18:
        return random.choice(AFTERNOON)
    return random.choice(NIGHT)


def welcome(user_name):
    """Return the full welcome message."""
    addressee = random.choice((*TITLES, user_name))
    opening = random.choice(OPENINGS)
    wish = random.choice(WISHES)
    return f'\n{greeting()}\n{opening} {addressee}, {wish}!\n'


def farewell():
    """Return a goodbye message."""
    return random.choice(FAREWELLS)
