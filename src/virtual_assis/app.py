"""Choose the adapters and start the assistant."""

import os
import random
import sys
import webbrowser
from datetime import datetime

from virtual_assis.adapters.google_recognizer import GoogleRecognizer
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.adapters.pyttsx3_speaker import Pyttsx3Speaker
from virtual_assis.core.assistant import Assistant


def main() -> None:
    configure_logging(os.environ.get('ASSIS_LOG_LEVEL', 'WARNING'), sys.stderr)
    Assistant(
        recognizer=GoogleRecognizer(),
        speaker=Pyttsx3Speaker(),
        open_url=webbrowser.open_new_tab,
        show=print,
        now=datetime.now,
        choose=random.choice,
        user_name=os.environ.get('ASSIS_USER_NAME', 'User'),
    ).run()
