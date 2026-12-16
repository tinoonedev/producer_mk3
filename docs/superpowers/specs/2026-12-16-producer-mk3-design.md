# Producer MK3: design

Date: 2026-12-16. Status: written from the conversation; the user said "start developing this idea" after seeing the approaches. Items marked **(my call)** were proposed by Claude and not explicitly confirmed.

## Intent

A studio-producer helper, run with Claude, for a singer who has no instrument. Given a song idea and a style, it:

1. proposes a proven song structure and BPM for that style;
2. writes drum, bass and keys/guitar parts **one instrument at a time**, each fitted to the parts already written, so the band works together (a hard requirement);
3. generates MIDI for every pattern that sounds as organic as possible, with a unique groove per pattern;
4. sets up Maschine 3 / MK3 so the band sounds professional: scenes laid out, every pattern clearly named.

The user also wants a very large **library of "fake songs"**: stylistic analogues of well-known songs, deconstructed per instrument and per arrangement section. The producer works from this library.

## Goals

- Structure and BPM proposals grounded in the style, drawn from the library.
- Parts that lock together: bass follows kick, keys leave room for the bass, density follows the section's energy.
- Organic feel measured from real performances, not random jitter.
- A repeatable path from "song sheet" to "named scenes in Maschine".
- A library that grows without changing its format.

## Non-goals

- Live/real-time accompaniment (that was zenoband's prototype).
- Audio rendering, mixing the user's voice, or mastering.
- Controlling the MK3 hardware directly; Maschine has no scripting API.
- Ableton integration (installed, but out of scope).

## Anti-goals

- Note-for-note transcriptions of copyrighted recordings. A library of "clones" that reproduce a song's bass line, riff or melody would be a failure even if it worked technically.
- Rigid, quantized, identical-every-time patterns.
- A mix rebuilt by mouse automation for every song.
- Claiming Maschine behaviour as verified without evidence (see Open verification).

## Constraints

- macOS, Maschine 3.5.0 standalone, MK3, Kontakt libraries in `/Users/Shared`.
- Standing instruments, decided by the user on 2026-12-16 for every project: **Abbey Road 70s Drummer** (drums), **Prime Bass** (bass), **Session Guitarist Strummed Acoustic 1 and 2** (acoustic), **Electric Storm Deluxe and Electric Mint** (electric), **Hypha** (keys). Do not suggest other sounds.
- Maschine project files are proprietary. The only automation route known so far is dragging `.mid` files in through the UI (needs full mouse control, slow, fragile). Drum files go on the Pattern Editor grid; melodic files on the Sound's name in the Sound list.
- Pattern-engine instruments (Strummed Acoustic, Storm, Mint) ignore velocity and are conducted with keyswitches, pitch wheel and CC data; Prime Bass and Hypha take literal notes.
- Prior art lives in `~/Desktop/DEVELOPMENT/zenoband` (humanizer, drum maps, Maschine import notes, curated music library). Reuse proven pieces by copying; do not depend on that repo.

## Approaches considered (Maschine setup)

| | What | Trade-off |
| --- | --- | --- |
| **A. Template + per-song import** | Build one professional Maschine template once (Groups, Kontakt sounds, bus FX, sends, levels, checked by ear). Per song: open, Save As, import MIDI, name patterns and scenes. | Mix done once, by ear. Only the import step is fragile. |
| B. Full mouse automation per song | Build everything every time. | Hands-off but slow, breaks when windows move. |
| C. Files only | Named MIDI plus a setup sheet; the user drags files in. | Most reliable, about ten minutes per song by hand. |

**Chosen: A, with C as the always-available fallback (my call).** C falls out of A for free: the setup sheet is generated either way.

The musical engine is identical in all three.

## Design

### Three sub-projects, in order (my call)

1. **Library format and 3 pilot fake songs.** Defines the data everything else consumes.
2. **Producer engine.** Style → structure and BPM → song sheet → instrument-by-instrument generation → organic MIDI → named export.
3. **Maschine template and import.** Template project, import spike, scene/naming map, setup sheet.

Each gets its own plan. This document covers all three at the level needed to start; details of 2 and 3 are refined when their turn comes.

### Fake-song library

An **analogue** copies the reference song's groove DNA only: tempo, time feel, section structure, kick/bass interaction, density per section, chord-movement type. The bass line, riffs and melodies are original. Each entry carries a tag naming its reference lane (for example "lane of Black by Pearl Jam") so it can be searched by it. The pilot entries are reviewed by the user, since no validator can judge originality.

One directory per fake song:

```
library/<slug>/
  song.json          # id, title, reference lane, style tags, bpm, time_sig, key, mode,
                     # feel (swing, push/pull per instrument), structure[], chords per section,
                     # energy per section, instruments present per section
  <section>/<instrument>.mid   # e.g. verse/drums.mid, chorus/bass.mid
```

`song.json` is checked by a validator: every section lists exactly the instrument files that exist, bar counts match the structure, tempo and meter agree with the MIDI files, and instruments stay inside their note ranges. Plain JSON plus standard MIDI scales to hundreds of entries and stays diffable.

Pilot set (3 entries, different feels so the format is stressed): a slow-burn 90s alt-rock ballad (the "Black"-lane example the user gave), a mid-tempo driving rock song, and a sparse dark/hypnotic groove (the user's band direction). Final choices are made when sub-project 1 starts; the user approves them.

Growth path: toward a few hundred entries over time; quality over count. New entries are authored by Claude from musical analysis of the reference lane, through a repeatable authoring checklist and the validator, then reviewed by ear.

### Producer engine

- **Style → structure/BPM:** selected from library entries' `structure` and `bpm` (nearest-neighbour by style tags and feel), proposed with the reasoning, adjustable by the user.
- **Song sheet:** one file per song (key, BPM, chords, sections, energy) written first and read by every instrument generator. This is how parts work together.
- **Order:** drums → bass → keys/guitar. Each generator receives the song sheet plus the parts already written, and the user can listen and adjust between instruments.
- **Organic feel:** timing and velocity profiles learned from real performances (the Abbey Road 70s Drummer library ships about 2,000 MIDI grooves), applied per instrument with a per-pattern seed so every pattern is unique. Restraint rule from the user: play only what the song needs.
- **Naming:** `<song>-<section>-<instrument>-<variant>`, consistent across files, scenes and the setup sheet.
- **Delivery:** a Claude Code skill (producer persona and workflow) backed by a small Python toolkit (mido) with a CLI. Python 3.10+. **(my call)**

### Maschine layer

- Template project built once with the user, mix judged by ear.
- Scene map: each song section is a Scene; each instrument's pattern for that section sits in its Group slot.
- Import automation is first a **spike**: prove one drum file and one bass file land correctly with names, before building the rest.
- The setup sheet (`setup.md`) is always produced and is the fallback.

## Open verification (carried from zenoband, not yet proven)

- Abbey Road 70s Drummer loads in Maschine standalone and a drum file imported onto its Sound plays the right drums.
- Kontakt reacts to imported keyswitch, pitch-wheel and CC data.
- Prime Bass keyswitch/CC details are unconfirmed.
- Whether pattern and scene names can be set during or after import.

Nothing here is described as working until tested, and the user's ears are the final check.

## Left to the builder

Schema details, file naming specifics, how the nearest-neighbour match weighs tags, the humanizer's statistical model, and the exact template layout. Decisions that change the user's results go back to the user.
