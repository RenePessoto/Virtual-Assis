# Protocol fixed before the validation

Written on 25 December 2026, before any detector or recognizer was run on the
validation set.

**Sets**

| Set | Use | Voices |
| --- | --- | --- |
| Training | only the VOX detector | Piper `cadu`, `jeff`, libritts_r 0-599, vctk 0-69; real speech: FLEURS pt_br train, LibriSpeech dev-clean |
| Tuning | choosing settings | Piper `cadu`, `jeff`, `faber`, `edresson`, libritts_r 610-740, vctk 72 and 85; real speech: FLEURS dev |
| Validation | one single run | Supertonic 3 (10 voices, both languages), libritts_r 760-880, vctk 95 and 105; real speech: FLEURS test, MLS Portuguese test, LibriSpeech test-clean |

`cadu` and `jeff` are both in training and in tuning, so tuning results in Portuguese are
optimistic for them. Validation shares no voice with the other sets, but most of its
command sentences are the same closed commands: that is what the product accepts.

**Compared:** detectors `trained@0.1`, `trained@0.5`, `trained@0.9`, `kws-zh-en@0.05`
and `kws-gigaspeech-boost6@0.02`; pipelines `alpha2` (reference), `wake+parakeet-retry`,
`wake+vosk-grammar` and `closed-ctc+parakeet`. Settings are in `settings.json`.

**Selection rule used on the tuning set:** no wrong action outside the phrases that only
replace VOX by a similar word; among those rules, the most correct commands.

**Targets, from the owner's request, unchanged:** activation at least 95%; correct
commands at least 95% in each language; zero wrong or undue actions; 95th percentile of
latency up to 2 s; lower idle consumption; fully offline.

**Rules:** an action is wrong if its type or its argument differs from the label. Case,
accents and punctuation of arguments are ignored; every other difference counts. Saying
a command after "Fox", "Box" or "Voz" counts as undue. Nothing is adjusted after seeing
the validation.

---

**Note added after the validation.** The text above was not changed. One statement was
wrong: most validation sentences are new, not repeated. Of its 71 sentences, 20 are also
in the tuning set and 51 are not.

---

# Second round: open source research

Written on 25 December 2026, before anything was run on the new set.

**New set, "fresh":** the 71 validation phrases said by a third voice generator, Kokoro
82M 1.0, with 3 Brazilian and 8 English voices: 792 recordings. No earlier step used
these voices. The sentences are not new, and Portuguese has only 3 voices.

**One single run of:**

- pipelines `alpha2` (reference), `closed-ctc+parakeet` (best of the first round) and
  `hybrid` (new: closed grammar first, Parakeet only for searches, no wake word detector);
- delimiters `volume` (as in alpha.2) and `silero-500`, and `silero-500+hybrid`;
- detectors `trained@0.5` and `kws-zh-en@0.05`.

`hybrid` is also run over the 6.7 hours of real speech of the first validation. Its
settings were chosen without looking at that speech.

**How `hybrid` was set, on the tuning set:** the most correct commands among the rules
with no more undue actions than alpha.2 (27 there). Silero waits 0.5 s of silence: it was
the shortest wait that cut no phrase.

**`enroll.py`** is an exploration, with voices already used in the first validation. It
approves nothing.

Targets and rules are those of the first round.

---

**Note added after the second round.** The text above was not changed. The run of `hybrid`
over real speech stopped at an empty audio file, left by an interrupted extraction. No
result had been written or seen. The file was restored from its archive, the size of all
the FLEURS test and tuning files was checked against theirs, and the run was repeated
with the same settings. No other measurement had used that file since it was emptied.
