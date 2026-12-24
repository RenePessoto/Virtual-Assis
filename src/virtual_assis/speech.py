"""Voice input and output."""

import pyttsx3
import speech_recognition as sr

LANGUAGE = 'en-US'


def speak(text):
    """Say the text with the first voice installed, a little slower than its default."""
    engine = pyttsx3.init()
    engine.setProperty('voice', engine.getProperty('voices')[0].id)
    engine.setProperty('rate', engine.getProperty('rate') - 20)
    engine.say(text)
    engine.runAndWait()


def listen():
    """Record one phrase and return its text.

    The audio is sent to Google for recognition. Raises ``UnknownValueError`` when the
    phrase is not understood and ``RequestError`` when the service is unavailable.
    """
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 1.0
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print('Say something...')
        audio = recognizer.listen(source)
    return recognizer.recognize_google(audio, language=LANGUAGE)
