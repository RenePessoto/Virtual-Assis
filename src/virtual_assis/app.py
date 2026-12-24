"""Choose the adapters and start the assistant."""

import os
import random
import sys
import traceback
import webbrowser
from datetime import datetime

from virtual_assis import __version__
from virtual_assis.adapters.devices import check_devices
from virtual_assis.adapters.google_recognizer import GoogleRecognizer
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.adapters.pyttsx3_speaker import Pyttsx3Speaker
from virtual_assis.core.assistant import Assistant
from virtual_assis.core.ports import MicrophoneUnavailableError

INTRODUCTION = f"""\
VOX {__version__} - Listen. Interpret. Express.
Privacy: what the microphone hears is sent to Google for speech recognition.
Privacidade: o que o microfone capta é enviado ao Google para reconhecimento de fala.
Press Ctrl+C to stop. / Pressione Ctrl+C para parar.
"""


def main() -> int:
    """Run the assistant, or only check the devices; return the exit code."""
    if sys.argv[1:] == ['--check']:
        print(f'VOX {__version__}')
        return 0 if check_devices(print) else 1

    configure_logging(os.environ.get('ASSIS_LOG_LEVEL', 'WARNING'), sys.stderr)
    print(INTRODUCTION)
    try:
        _build_assistant().run()
    except KeyboardInterrupt:
        return 0
    except MicrophoneUnavailableError as error:
        print(f'No microphone is available: {error}')
    except Exception:
        print('VOX stopped because of an unexpected error.')
        traceback.print_exc()
    else:
        return 0
    _wait_before_closing()
    return 1


def _build_assistant() -> Assistant:
    return Assistant(
        recognizer=GoogleRecognizer(),
        speaker=Pyttsx3Speaker(),
        open_url=webbrowser.open_new_tab,
        show=print,
        now=datetime.now,
        choose=random.choice,
        user_name=os.environ.get('ASSIS_USER_NAME', 'User'),
    )


def _wait_before_closing() -> None:
    """Keep the message readable when the executable was opened with a double click."""
    if getattr(sys, 'frozen', False) and sys.stdin.isatty():
        input('Press Enter to close.')
