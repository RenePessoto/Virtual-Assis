"""The listening loop."""

import os
import sys

import speech_recognition as sr

from virtual_assis.commands import run_command, say_welcome
from virtual_assis.speech import listen


def main():
    """Listen and answer until the user asks to stop."""
    user_name = os.environ.get('ASSIS_USER_NAME', 'User')
    while True:
        try:
            phrase = listen()
        except sr.UnknownValueError:
            print("Don't get it!Say again, please")
            print('Error: UnknownValueError')
        except sr.RequestError:
            print('could not request results')
            print('Error: RequestError')
        else:
            answer(phrase, user_name)


def answer(phrase, user_name):
    """React to one recognized phrase."""
    print(f'{user_name} said: {phrase}')
    if run_command(phrase, user_name):
        return
    if 'Assis' in phrase:
        print('Keyword "Assis" recognized, triggering assistant...')
        say_welcome(user_name)
    elif 'Stop' in phrase:
        sys.exit()
    print(f'Successfully recognized user command: {phrase}')
