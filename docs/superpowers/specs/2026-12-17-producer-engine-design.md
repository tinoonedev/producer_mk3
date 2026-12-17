# Producer engine: design (sub-project 2)

Date: 2026-12-17. Refines "Producer engine" in `2026-12-16-producer-mk3-design.md`. Status: the user said "keep going" after sub-project 1; the calls below are mine and are marked **(my call)**.

## Intent

Turn "I want a song in this style" into a full set of named, organic, mutually fitting MIDI patterns, one instrument at a time, ready for the Maschine stage.

## What it does

1. **Propose.** From style tags (and optionally a BPM, key, mode) find the closest fake songs in the library and propose a structure (sections, bars, energy), a BPM and a key, with reasons.
2. **New song.** Create a song folder: a `song.json` in the library format whose sections are the proposed structure. Every occurrence of a section gets its own variant name (`verse-a`, `verse-b`), so repeats can differ. The song sheet is that file.
3. **Write one instrument at a time:** drums, then bass, then keys, then guitar. Each reads the song sheet and the parts already written, so the bass locks to the kick and the harmony parts sit above the bass.
4. **Check.** The musical-sanity checks from sub-project 1 run on any song, including a generated one.
5. **Finalize.** Apply organic feel, write named files, and write a Maschine setup sheet (scene by scene) plus the song sheet.

## Decisions

- **Retarget and vary, not compose from nothing (my call).** Each pattern starts from the reference song's pattern for that section. It is moved to the new key and chords, then varied by seeded rules. This keeps the groove DNA that makes the library useful and keeps the parts compatible. Composing from scratch is a different, larger project.
- **Engine output is a library-format song (my call).** Sections are named `<section>-<variant>`, so the validator, sanity checks and exporter work unchanged. Extra metadata lives under a `sheet` key that the loader ignores.
- **Same mode only (my call).** A major reference is not turned into a minor song; third-of-chord retargeting only handles major/minor chord qualities within the same mode.
- **Variation is deterministic.** Every pattern has a seed built from the song seed, section, variant and instrument via `zlib.crc32` (never `hash()`), so the same inputs give identical bytes and different variants differ.
- **Organic feel is learned from real performances (my call).** Timing and velocity statistics come from the 2,000 Abbey Road 70s Drummer MIDI grooves (per voice and per grid position). Only aggregate statistics are stored in the repo (`src/producer/data/feel-drums.json`), not the patterns. For bass, keys and guitar there is no performance data, so they use the drum statistics scaled down; that is an assumption to be judged by ear.
- **Players lock together in feel too (my call).** Bass notes that land on a kick take that kick's humanized timing, so the pair stays tight.
- **Feel is applied only at finalize.** Library and song-folder MIDI stays on the grid; `feel.push_pull_ms` plus learned jitter are applied when writing the final files. Positive push means behind the beat.
- **Naming (my call):** `<song>-<section>-<variant>-<instrument>.mid`, which is `<slug>-<section-key>-<instrument>.mid` since the variant is part of the section key. Setup-sheet scenes and pattern names use the same strings.

## Structures library, mixed meter and key shift (added 2026-12-17)

The `structures/` folder (form maps in 9 lanes, see `structures/README.md`) is a proposal source for step 1, alongside the fake-song library. A structure carries sections, bars, energy and instruments, but no key, chords or notes. Two of its ideas cannot be expressed in `song.json` today. The calls below are mine and are marked **(my call)**.

### Proposing from structures

- **Two sources, one proposal (my call).** `propose` searches fake songs (for groove DNA) and structures (for form). A structure supplies sections, bars, energy and a BPM range; the closest fake song supplies the patterns to retarget. When no fake song fits a structure's section, the engine says so instead of inventing one.
- **Matching** uses the structure's `genres`, `family`, `bpm` range and `feel`. Scoring weights are left to the builder.
- **Structure to song sheet:** pick `bpm` inside the range, `key` and `mode`, write one chord per bar per section, and copy `bars`, `energy`, `instruments`, `structure` and `feel`. The field mapping is in `structures/_shared/section-vocabulary.md`.

### Per-section meter (`time_sig`)

Three structures change meter between sections: `sg-odd-meter-twist` (7/4 and 4/4), `pf-odd-meter-to-straight` (7/4 and 4/4) and `rh-three-act-suite` (3/4 slow act). Three more use one odd meter for the whole song, which `song.json` already supports: `sg-five-four-pulse`, `rh-five-four-loop` and `ss-seven-four-groove`. The 12/8 ballad (`pr-ballad-12-8`) is written in 4/4 on a triplet grid and needs nothing new.

- **Optional `time_sig` on a section (my call).** A section may carry `time_sig: [n, 4]`; absent means the song's meter. Only x/4 meters stay allowed.
- **Why it is cheap:** the exporter writes one MIDI file per section and instrument, and Maschine imports patterns one file at a time. Each file can carry its own time-signature meta event, so no mixed-meter timeline is needed.
- **What must change:** the loader parses and validates the field; `total_bars` stays a bar count, while duration and every bar-length calculation (validator, sanity checks, exporter) use the section's own beats per bar; the humanizer's grid positions follow the section meter.
- **Unchanged:** tempo stays one value per song, as the quarter note.
- **Fallback until built:** the producer tells the user and writes the whole song in one meter, as the lane READMEs already instruct.

### Key shift (`key_shift`)

`structures/ss-poetic-ballad-lift` marks `chorus-lift` with `key_shift: 2` (semitones up).

- **Authoring hint only (my call).** `song.json` chords stay literal, so the loader ignores `key_shift`. When the proposer writes the song sheet it transposes that section's chords by the shift, and retargeting then follows the chords as usual. No transposition code goes in the exporter.
- **Sanity checks:** the in-key checks need the section's own key. They derive it from the section's `key_shift` when present, kept under the `sheet` metadata key.
- **Pivot rule:** the section before the lift ends on a chord shared by both keys, so the lift is prepared (the Spinetta lane README says so).

### Order of work

1. Loader field and validation, with tests (section meter accepted, non-x/4 section meter rejected, missing field means song meter).
2. Bar-length and duration calculations use the section meter.
3. Exporter writes the section's meter event.
4. Sanity checks honour the section key.
5. `propose` reads `structures/index.json`.

Steps 1 to 4 are testable without Maschine. Whether Maschine keeps a per-pattern meter on import is **not verified**; it belongs to the sub-project 3 import spike.

## Goals

- A proposal in one command, with reasons the user can argue with.
- Instruments written in order, each refusing to run before its prerequisites.
- Repeated sections that are different but related.
- Final files that pass the validator, with the same bar lengths, and sound human.
- Everything testable without Maschine.

## Non-goals

- Composing new melodies or chord progressions from nothing; the user supplies custom chords or takes the reference's.
- Changing mode (major to minor), or turning a reference song into a different meter. Meters that come from a chosen structure are covered in the section above.
- Automating Maschine (sub-project 3).
- Learning feel for bass, keys or guitar from real recordings.

## Anti-goals

- Output that copies a reference pattern verbatim while claiming to be new. Variation is required and tested.
- Humanization that breaks the validator (notes past the section end, negative ticks, overlapping same pitches).
- Silent surprises: a style with no match must say what the library does contain.

## Constraints

- Everything in the library constraints of sub-project 1 still holds (480 ticks per beat, drum map, ranges, x/4 meters).
- The learned feel profile must be reproducible: a `producer feel-build` command regenerates it from the groove folder, and the committed JSON is what ships.
- The Abbey Road library lives on the user's machine at `/Users/Shared/Abbey Road 70s Drummer Library/MIDI Files`; tests use synthetic grooves, not that folder.

## Left to the builder

Exact variation probabilities, scoring weights, and the layout of `setup.md`, as long as the tests and rules above hold. Anything that changes how a result sounds is judged by the user's ears at the next listening gate.
