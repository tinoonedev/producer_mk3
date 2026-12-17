# producer_mk3

A studio-producer helper for Maschine 3 / MK3, built to work with Claude. It proposes a proven song structure and BPM for a style, writes drums, bass and keys/guitar one instrument at a time so they fit together, and generates organic MIDI for every pattern. It works from a growing library of **fake songs**: stylistic analogues of well-known songs, split by section and instrument.

Design: [docs/superpowers/specs/2026-12-16-producer-mk3-design.md](docs/superpowers/specs/2026-12-16-producer-mk3-design.md). It has three parts, built in this order:

1. **Library format and pilot songs** (done): the format, a validator, an exporter and three pilot songs.
2. **Producer engine** (done, see [Producer workflow](#producer-workflow)): style to structure and BPM, instrument-by-instrument generation, organic feel. Design: [docs/superpowers/specs/2026-12-17-producer-engine-design.md](docs/superpowers/specs/2026-12-17-producer-engine-design.md).
3. **Maschine template and import** (after that): a professional template project, scenes and named patterns.

## Install

Python 3.10 or later.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Use

```sh
producer list                                  # the songs in library/
producer validate                              # check every song against its MIDI files
producer export slowburn-ballad --out ~/Music/Producer/Pilots
                                               # flat files: slowburn-ballad-verse-bass.mid, ...
pytest                                         # unit tests and musical-sanity checks
```

`export` never overwrites existing files.

## Producer workflow

Start a song from a style, then build it one instrument at a time. Each step is its own command, so you can listen in between.

```sh
producer propose ballad 90s --key F#           # structure, BPM and key for a style; writes nothing
producer new my-song --style ballad 90s --key F# --seed 3
                                               # songs/my-song/song.json: the structure, chords in your key
producer write drums songs/my-song             # drums for every section
producer write bass songs/my-song              # bass, locked to this song's own kicks
producer write keys songs/my-song
producer write guitar songs/my-song
producer check songs/my-song                   # validator plus the musical sanity checks
producer finalize songs/my-song --out ~/Music/Producer/My-Song
```

- **Order.** Drums first, then bass, then keys and guitar (both follow the bass). Out of order is refused and the message names the instrument to write first. A second `write` of the same instrument is refused unless you pass `--redo`, which makes a new take and warns which later instruments were written against the old one. An instrument the reference song never plays cannot be written.
- **Retarget and vary, not compose.** Each pattern starts from the reference song's pattern for that section, is moved onto your key and chords, then changed by seeded rules (ghost notes, pickups, dropped hits, an octave jump). Same mode as the reference only: major stays major. Repeats of a section (`verse-a`, `verse-b`) differ from each other, the same seed gives the same notes, and another `--seed` gives another take.
- **Finalize** moves the grid-perfect patterns off the grid with feel measured from human drum performances (`src/producer/data/feel-drums.json`, built by `producer feel-build GROOVES_DIR --out FILE`), applies the song's push/pull, and makes the bass follow the kick's timing. Keys, guitar and bass use the drum statistics scaled down, which is an assumption. `--looseness 0` gives grid plus push only; the default is 0.6.
- **Output** in the `--out` folder: `<song>-<section>-<instrument>.mid` (the pattern names), `<song>-song-sheet.json` and `<song>-setup.md` (sounds, a scenes table in song order, import hints). Finalize never overwrites.
- **Import plan** for Maschine: `producer import-plan songs/my-song --finalized ~/Music/Producer/My-Song` writes `<song>-import-plan.json`, the ordered scene/group/file/pattern-name steps a supervised import follows. Driving Maschine itself is not built yet; see `docs/maschine/spike.md` once it exists.
- `songs/` is git-ignored: your songs stay yours.

## The pilot songs

| Song | Lane | Feel |
| --- | --- | --- |
| `slowburn-ballad` | Black by Pearl Jam | 80 BPM, D major, behind the beat |
| `driving-rock` | Even Flow by Pearl Jam | 112 BPM, E minor, straight eighths |
| `dark-hypnotic` | She's Lost Control by Joy Division | 118 BPM, A minor, bass-led |

They are analogues, not transcriptions: tempo, feel, structure and density follow the lane, and every note is original. See [docs/library-authoring.md](docs/library-authoring.md) for the format, the rules and how to add a song.

## Status

The tests prove the files are valid, the right length and tempo, in key, and that bass and kick line up. They do not prove anything sounds good.

Nothing here has been checked inside Maschine yet. The Abbey Road 70s Drummer note map, importing these files onto Sounds, how Kontakt reacts and whether pattern and scene names can be set on import are all still to be tested by ear. Part 3 (the Maschine template) has not been started.