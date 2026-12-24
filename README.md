# Virtual-Assis

Experimental Python voice assistant exploring speech recognition, speech synthesis and desktop automation.

## Original capabilities

- Wake word: `Assis`.
- Open Google, Wikipedia and YouTube.
- Report the current time.
- End the interaction with a voice command.

## Technology

Python, SpeechRecognition, pyttsx3, webbrowser (standard library) and Poetry.

## Running the prototype

The original documentation identifies `loud_clear.py` as the entry point. After installing the required dependencies, run:

```bash
python loud_clear.py
```

Example commands: "Open Google", "Open Wikipedia", "Open YouTube", "What time is it?" and "Okay".

Microphone access and a working audio environment are required. Current dependency compatibility and runtime behavior have not yet been revalidated.

## Engineering roadmap

- Separate speech input, command routing and speech output.
- Introduce configuration and structured logging.
- Add unit tests using mocked audio services.
- Validate dependencies and document supported platforms.
- Establish continuous integration.

## Status

Historical learning prototype. The roadmap describes proposed work, not implemented features. The original project was developed with learning assistance from ChatGPT.
