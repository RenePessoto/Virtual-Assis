"""Choose the adapters and start VOX."""

import argparse
import contextlib
import os
import sys
import traceback
import webbrowser
from datetime import datetime
from pathlib import Path

from virtual_assis import __version__
from virtual_assis.adapters.devices import check_devices
from virtual_assis.adapters.json_logging import configure_logging
from virtual_assis.adapters.microphone import MicrophoneListener
from virtual_assis.adapters.parakeet_recognizer import (
    ModelMissingError,
    ParakeetRecognizer,
)
from virtual_assis.adapters.pyttsx3_speaker import Pyttsx3Speaker
from virtual_assis.adapters.text import TextListener, VoiceOffSpeaker
from virtual_assis.adapters.wav_files import WavListener
from virtual_assis.core.assistant import Assistant
from virtual_assis.core.intents import Language
from virtual_assis.core.ports import (
    Listener,
    MicrophoneUnavailableError,
    Speaker,
    SpeechError,
)

INTRODUCTION = f"""\
VOX {__version__} - Listen. Interpret. Express.
Privacidade: a fala é reconhecida aqui. Nenhum áudio sai deste computador.
Privacy: speech is recognized here. No audio leaves this computer.
Ctrl+C encerra / stops.
"""
VOICE_TEST: tuple[tuple[Language, str], ...] = (
    ('pt', 'Olá! Este é um teste da voz em português.'),
    ('en', 'Hello! This is a test of the English voice.'),
)


def main(arguments: list[str] | None = None) -> int:
    """Run VOX with the command-line arguments; return the exit code."""
    options = _parse(arguments)
    # A recognized word may not exist in the code page of a redirected output.
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    configure_logging(os.environ.get('VOX_LOG_LEVEL', 'WARNING'), sys.stderr)
    if options.check:
        print(f'VOX {__version__}')
        return 0 if check_devices(print, model_folder()) else 1
    if options.test_voice:
        return _test_voice()

    print(INTRODUCTION)
    try:
        speaker: Speaker = VoiceOffSpeaker() if options.no_voice else Pyttsx3Speaker()
        Assistant(
            listener=_listener(options),
            speaker=speaker,
            open_url=webbrowser.open_new_tab,
            show=print,
            now=datetime.now,
        ).run()
    except KeyboardInterrupt:
        return 0
    except MicrophoneUnavailableError as error:
        print(f'No microphone is available: {error}')
    except ModelMissingError as error:
        print(f'The speech model is missing. Keep the whole VOX folder. {error}')
    except Exception:
        print('VOX stopped because of an unexpected error.')
        traceback.print_exc()
    else:
        return 0
    _wait_before_closing()
    return 1


def _parse(arguments: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog='VOX')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--text', action='store_true', help='type instead of speaking')
    mode.add_argument('--audio', nargs='+', type=Path, help='use WAV files as speech')
    mode.add_argument('--check', action='store_true', help='check the parts and leave')
    mode.add_argument('--test-voice', action='store_true', help='speak two sentences')
    parser.add_argument('--no-voice', action='store_true', help='answer only in text')
    return parser.parse_args(arguments)


def _listener(options: argparse.Namespace) -> Listener:
    if options.text:
        return TextListener()
    recognizer = load_recognizer()
    if options.audio:
        return WavListener(options.audio, recognizer)
    return MicrophoneListener(recognizer)


def load_recognizer() -> ParakeetRecognizer:
    print('Carregando o modelo de voz / Loading the speech model...')
    return ParakeetRecognizer(model_folder())


def model_folder() -> Path:
    """Return the model beside VOX.exe or, in development, in the repository."""
    if getattr(sys, 'frozen', False):
        root = Path(sys.executable).parent
    else:
        root = Path(__file__).parents[2]
    return root / 'models' / 'parakeet-tdt-0.6b-v3-int8'


def _test_voice() -> int:
    code = 0
    for language, text in VOICE_TEST:
        try:
            Pyttsx3Speaker().speak(text, language)
        except SpeechError as error:
            code = 1
            print(f'{language}: FAILED ({error})')
        else:
            print(f'{language}: spoken ({text})')
    return code


def _wait_before_closing() -> None:
    """Keep the message readable when the executable was opened with a double click."""
    if getattr(sys, 'frozen', False) and sys.stdin.isatty():
        with contextlib.suppress(EOFError):
            input('Press Enter to close.')
