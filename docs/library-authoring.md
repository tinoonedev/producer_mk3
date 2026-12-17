# Authoring the fake-song library

The library is a growing set of **fake songs**: stylistic analogues of well-known songs, split by arrangement section and by instrument, so the producer can borrow their structure, feel and the way the parts lock together.

## The analogue rule

An entry copies the **groove DNA** of its reference lane:

- tempo and time feel
- section structure and bar counts
- how the kick and bass relate
- how dense each section is (the energy curve)
- the kind of chord movement

It must **not** copy the bass line, riffs or melody of the recording. Every note you write is original. The reference is a tag (`"reference_lane": "lane of Black by Pearl Jam"`), not a transcription target. A validator cannot judge originality, so every new entry gets a human listen before it counts.

## Layout

```
library/<slug>/
  song.json
  <section>/<instrument>.mid      # instrument is drums, bass, keys or guitar
```

The slug is lowercase letters, digits and hyphens, and must equal both the folder name and `id`.

### song.json

| Field | Meaning |
| --- | --- |
| `id`, `title` | slug and display name |
| `reference_lane` | the lane the song is an analogue of |
| `style_tags` | search tags (`alt-rock`, `90s`, ...) |
| `bpm` | integer, 40 to 220 |
| `time_sig` | `[beats, 4]`, e.g. `[4, 4]` or `[3, 4]`. Only quarter-note meters for now: 6/8 and similar are rejected, because a bar's length would be mismeasured |
| `key`, `mode` | tonic (`D`, `F#`, `Bb`) and `major` or `minor` (natural) |
| `feel.swing` | 0.0 is straight |
| `feel.push_pull_ms` | per instrument, **positive = behind the beat, negative = ahead** |
| `sections.<name>` | `bars`, `energy` (1 to 5), `chords` (one per bar), `instruments`. Section names are lowercase letters, digits and hyphens, because they become folder and file names |
| `structure` | the section names in song order; a section can repeat |

## Conventions

- **MIDI on the grid.** Patterns are quantised, with velocities authored for dynamics (accents, ghost notes, build-ups). The `feel` offsets are metadata: the producer engine applies them at finalize time (see the Producer workflow in the [README](../README.md)), so do not bake them into the MIDI.
- **480 ticks per beat**, tempo and time-signature meta messages equal to `song.json`, and a length of exactly `bars x beats per bar`. Notes must not run past the end of the section, and the same pitch must not be struck again while it is still sounding (the earlier note-off would cut the new note short). End a note before the same pitch comes round again.
- **Drum notes** use the Abbey Road 70s Drummer default keys: kick 36, snare 38, closed hat 42, crash 49, ride 51. Library songs may use any pad from 36 to 51. Notes outside 36 to 51 are allowed only in a section the song sheet records as `extended: true` (kit grooves written with `--extended`). This map comes from the kit's manual and is **not yet verified inside Maschine**: the kit loading in Maschine standalone, a drum file importing onto its Sound and the hats by ear are still open.
- **Note ranges:** bass 28 to 67, keys 36 to 96, guitar 40 to 88.
- **Pattern-engine guitars** (Strummed Acoustic, Electric Storm and Mint) ignore velocity and are conducted with keyswitches and pitch-wheel data. The library stores plain notes for guitar; conversion to those instruments' controls belongs to the producer engine.
- **Restraint.** Play only what the song needs. Silence is part of the arrangement.

## Authoring checklist

1. Pick the reference lane and write down its tempo, feel, structure and density curve in your own words.
2. Fix `bpm`, `key`, `mode`, `feel` and the section list with bar counts and energy 1 to 5.
3. Write the chords, one per bar.
4. Write **drums first, then bass, then keys and guitar**. Each part reads the ones before it: the bass follows the kick, the keys and guitar leave room for the bass.
5. Put the song in a script under `tools/pilots/` (see `slowburn_ballad.py`), run it, then run `producer validate` and `pytest`.
6. Listen. Check that nothing is a recognisable copy of the reference.

## What the tests enforce

For every song in `library/`, `tests/test_pilots.py` checks:

- the validator reports no errors;
- denser sections have higher energy (notes per bar never fall as energy rises);
- in at least 80% of bars with bass, the lowest bass note on beat 1 is the chord's bass note;
- at least 40% of bass onsets fall within a sixteenth note of a kick;
- at least 90% of pitched notes are in the key's scale;
- no two sections are identical in instruments, energy and chords.

If a test fails, fix the music, not the threshold.

## Commands

```sh
producer validate            # check every song in library/
producer list                # id, bpm, key, bars, lane
producer export SLUG --out DIR   # flat files named SLUG-section-instrument.mid
```

`export` never overwrites: if any target file exists it stops before writing anything.
