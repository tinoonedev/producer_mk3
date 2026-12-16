# Section vocabulary

One vocabulary for every structure, so the engine and the producer agent talk about the same things.

## Instruments

`drums`, `bass`, `keys`, `guitar`. These are the only four keys. They match `library/*/song.json` and `src/producer/schema.py`.

## Energy scale (1 to 5)

| Energy | Meaning | Drums | Everyone else |
| --- | --- | --- | --- |
| 1 | Whisper, atmosphere | Absent, or kick and rim/hat only at low volume | One or two instruments, long notes |
| 2 | Restrained groove | Simple pulse, no crashes | Sparse, leave room for the vocal |
| 3 | Full groove, moderate | Complete pattern, ghost notes, small fills | Parts support the vocal |
| 4 | Driving | Dense, open hats or ride, crashes at phrase starts | Wider chords, more movement |
| 5 | Peak | Strongest drums of the song, crashes, big fills | Everything at full weight |

Rule: a song needs at least a two-step spread between its quietest and loudest sections. The loudest section is that song's peak: 4 or 5 in most styles, and 3 is acceptable for deliberately restrained songs.

## Common section names

| Name | Job |
| --- | --- |
| `intro` | Sets key, tempo and mood |
| `verse`, `verse2` | Story. The second verse adds one change |
| `prechorus`, `lift` | Short build into the chorus |
| `chorus`, `refrain` | The hook. `chorus-final` / `refrain-final` is the biggest one |
| `bridge`, `interlude` | Contrast section |
| `solo`, `jam` | Instrumental peak |
| `breakdown`, `pullback`, `dub-break` | Strip back to the groove |
| `outro`, `coda`, `tag`, `fade` | Ending |

Section names use only lower-case letters, digits and hyphens (the loader requires `[a-z0-9-]+`), for example `chorus-final` or `act1-verse`. A name is defined once per structure; repeating a section in the `structure` list reuses the same bars, energy and instruments.

## Optional section fields

| Field | Meaning | Supported by `song.json` today? |
| --- | --- | --- |
| `time_sig` | The section is in a different meter from the structure's main one, for example `[7, 4]` | No. The engine must add it. Until then, write the whole song in one meter |
| `key_shift` | The section is played this many semitones above the song's key | No. Same note as above |

`song.json` also accepts only x/4 meters (4/4, 3/4, 7/4 and so on). A 6/8 or 12/8 feel is written in 4/4 on a triplet grid.

## Turning a structure into a `song.json`

A structure JSON in this folder has no key, mode, chords or title of its own. To make a song:

1. Pick `bpm` inside the structure's `bpm` range.
2. Choose `key` and `mode` for the singer's range.
3. Write one chord per bar for every section (the list length must equal `bars`).
4. Copy `bars`, `energy` and `instruments` as they are, or adjust them with the user.
5. Copy `structure`, add `id`, `title`, `reference_lane` and `style_tags`, and put `feel` under the `feel` key as in `library/slowburn-ballad/song.json`.
