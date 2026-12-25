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
