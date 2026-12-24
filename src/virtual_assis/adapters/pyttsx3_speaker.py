"""Speech with the voices installed in the operating system."""

import pyttsx3


class Pyttsx3Speaker:
    """Use the first voice installed, a little slower than its default."""

    def speak(self, text: str) -> None:
        engine = pyttsx3.init()
        engine.setProperty('voice', engine.getProperty('voices')[0].id)
        engine.setProperty('rate', engine.getProperty('rate') - 20)
        engine.say(text)
        engine.runAndWait()
