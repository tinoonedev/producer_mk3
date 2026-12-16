# producer_mk3

A studio-producer helper for Maschine 3 / MK3, built to work with Claude. It proposes a proven song structure and BPM for a style, writes drums, bass and keys/guitar one instrument at a time so they fit together, and generates organic MIDI for every pattern. It works from a growing library of **fake songs**: stylistic analogues of well-known songs, split by section and instrument.

Design: [docs/superpowers/specs/2026-12-16-producer-mk3-design.md](docs/superpowers/specs/2026-12-16-producer-mk3-design.md). It has three parts, built in this order:

1. **Library format and pilot songs** (this stage, done): the format, a validator, an exporter and three pilot songs.
2. **Producer engine** (next): style to structure and BPM, instrument-by-instrument generation, organic feel.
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

## The pilot songs

| Song | Lane | Feel |
| --- | --- | --- |
| `slowburn-ballad` | Black by Pearl Jam | 80 BPM, D major, behind the beat |
| `driving-rock` | Even Flow by Pearl Jam | 112 BPM, E minor, straight eighths |
| `dark-hypnotic` | She's Lost Control by Joy Division | 118 BPM, A minor, bass-led |

They are analogues, not transcriptions: tempo, feel, structure and density follow the lane, and every note is original. See [docs/library-authoring.md](docs/library-authoring.md) for the format, the rules and how to add a song.

## Status

Nothing here has been checked inside Maschine yet. The Abbey Road 70s Drummer note map, importing these files onto Sounds and how Kontakt reacts are all still to be tested by ear.