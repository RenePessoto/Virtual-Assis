"""Record what the original prototype does, using fake audio, browser and clock.

Usage: python record_legacy.py <folder> <output.json>

<folder> holds the original Skills/*.py files (commit e3d3ce6) plus a my_users.py
exposing ``Alpha_Prime.user_name = 'Test User'``, which the prototype needs to start.
"""
import contextlib, datetime as real_dt, io, json, random, runpy, sys, types
legacy = sys.argv[1]
sys.path.insert(0, legacy)
SCRIPTS = {
 'time': ['what time is it'], 'hour': ['which hour'], 'today': ['what day is today'],
 'exit': ['exit'], 'quit': ['please quit'], 'wake_lower': ['assis'], 'wake_upper': ['Assis'],
 'stop': ['Stop'], 'google': ['open Google'], 'wikipedia': ['open Wikipedia'],
 'youtube': ['open YouTube'], 'chat_gpt': ['open chat GPT'], 'search': ['open python tutorials'],
 'open_capitalised': ['Open Google'], 'unknown_command': ['hello there'], 'okay': ['okay'],
 'wake_and_open': ['Assis open Google'], 'stop_and_time': ['Stop the time'],
 'substring_time': ['sometimes'], 'open_twice': ['open google open youtube'],
 'unintelligible': ['!unknown'], 'service_down': ['!request'],
 'search_reserved': ['open cats & dogs #1'], 'says_error': ['Error'], 'says_none': ['None'],
}
def run(phrases, hour):
    ev, queue = [], iter(phrases)
    class End(Exception): pass
    sr = types.ModuleType('speech_recognition')
    class UV(Exception): pass
    class RE(Exception): pass
    sr.UnknownValueError, sr.RequestError = UV, RE
    class Mic:
        def __enter__(self): return self
        def __exit__(self, *a): pass
    class Rec:
        def adjust_for_ambient_noise(self, s, duration): self.d = duration
        def listen(self, s):
            try: return next(queue)
            except StopIteration: raise End
        def recognize_google(self, a, language):
            assert (language, self.d, self.pause_threshold) == ('en-US', 1, 1.0)
            if a == '!unknown': raise UV
            if a == '!request': raise RE
            return a
    sr.Microphone, sr.Recognizer = Mic, Rec
    tts = types.ModuleType('pyttsx3')
    class Eng:
        def getProperty(self, n): return [types.SimpleNamespace(id='v0'), types.SimpleNamespace(id='v1')] if n == 'voices' else 200
        def setProperty(self, n, v): assert (n, v) in (('voice', 'v0'), ('rate', 180))
        def say(self, t): ev.append(['say', t])
        def runAndWait(self): pass
    tts.init = Eng
    wb = types.ModuleType('webbrowser')
    wb.open = wb.open_new_tab = lambda u: ev.append(['browse', u])
    dt = types.ModuleType('datetime')
    class D(real_dt.datetime):
        @classmethod
        def now(cls): return cls(2023, 2, 13, hour, 30, 5)
    dt.datetime = D
    fakes = {'speech_recognition': sr, 'pyttsx3': tts, 'webbrowser': wb, 'datetime': dt}
    for m in ('formal', 'greetings', 'my_users'): sys.modules.pop(m, None)
    saved = {k: sys.modules.get(k) for k in fakes}
    sys.modules.update(fakes); random.seed(7)
    out, stdin = io.StringIO(), sys.stdin; sys.stdin = io.StringIO(); end = 'running'
    try:
        with contextlib.redirect_stdout(out): runpy.run_path(legacy + '/loud_clear.py')
    except End: pass
    except SystemExit: end = 'exited'
    finally:
        sys.stdin = stdin
        for k, v in saved.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    return {'phrases': phrases, 'hour': hour, 'events': ev, 'stdout': out.getvalue(), 'end': end}
r = {n: run(p, 9) for n, p in SCRIPTS.items()}
for h in (0, 11, 12, 13, 17, 18, 23): r[f'greeting_at_{h:02}'] = run(['assis'], h)
r['session'] = run(['hello', 'assis', 'open google', '!unknown', 'what time is it', 'quit', 'never heard'], 15)
json.dump(r, open(sys.argv[2], 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
for n, v in r.items(): print(n, v['end'], v['events'], repr(v['stdout'][-90:]))
