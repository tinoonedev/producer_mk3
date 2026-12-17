---
name: song-check
description: Run and interpret `producer check` for a song folder, and fix what fails. Use after writing any instrument, when a check or validation error appears, or when asked whether a new part works with the approved ones.
---

# Song check

Run it after every `producer write`, before showing the part to Alvaro.

```sh
source .venv/bin/activate && producer check songs/<name>
```

It runs the validator first (files, lengths, tempo). If the validator fails, only those errors show: fix them first. Otherwise it runs five sanity checks. Passing means the files are consistent. It does not mean they sound good: never say that.

## What each failure means and the fix

| Message | Threshold | Fix, in order |
|---|---|---|
| `X (energy a) is denser than Y (energy b)` | a lower-energy section has more notes per bar than a higher one | Thin the lower section (fewer notes, not just quieter). Only raise the higher section if the structure allows; never raise energy without asking. |
| `bass plays the chord's bass note on beat 1 in only n/m bars` | at least 80% of bass bars | Check the song sheet chord for those bars first. Then `producer write bass --redo` with another `--seed`. Warn that keys and guitar written against the old bass must be redone. |
| `only n/m bass onsets lock to the kick` | at least 40% within a sixteenth of a kick | Redo the bass, or revisit the drums if the kick is too sparse for the bass to lock to. Redo drums only with his approval, since it invalidates bass, keys and guitar. |
| `only n/m pitched notes are in <key> <mode>` | at least 90% diatonic | Wrong key or chords in `song.json`, or an out-of-key chord. Confirm the chords before redoing a part. |
| `sections X and Y are identical on paper` | same instruments, energy and chords | Change one thing in one section: who plays, energy or a chord. `verse-a` and `verse-b` are exempt. |

## Rules
- Fix the earliest cause, not the last symptom: drums, then bass, then keys, then guitar.
- A `--redo` makes a new take. Say which later instruments were written against the old one.
- Do not edit generated MIDI by hand, and do not loosen a threshold in `sanity.py` to make a song pass. If a threshold looks wrong for a song, tell Alvaro.
- Report: which checks passed, which failed, what you changed, what is still open.
