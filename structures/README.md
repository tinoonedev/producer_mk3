# Song structures

Proven song forms for rock, grouped by inspiration lane. The producer agent uses this folder first, when a song is still an idea, to propose a structure and BPM, and again while writing parts, to know who plays when and how loud each section is.

These are **form maps**: section order, bar counts, energy, which instruments play. They contain no riffs, bass lines, melodies or chord sequences from any recording. The notes are written fresh for every song.

## Layout

```
structures/
├── README.md                     this file: how the producer agent uses the folder
├── index.json                    machine-readable list of every structure
├── _shared/
│   ├── selection-guide.md        intake questions and how to propose a structure
│   ├── arrangement-rules.md      rules every instrument must follow (all lanes)
│   ├── section-vocabulary.md     section names, energy scale, mapping to song.json
│   └── genre-index.md            find structures by genre
├── _template/
│   ├── structure.template.json   blank structure
│   └── ADDING-A-STRUCTURE.md     how to extend the library, and the checks
└── <lane>/
    ├── README.md                 lane profile + producer instructions for this lane
    └── <id>.json                 one file per structure (three per lane)
```

## Lanes

| Lane | Genres | Structures |
| --- | --- | --- |
| [Pearl Jam](pearl-jam/README.md) | grunge, alt-rock, hard-rock, ballad | `pj-slowburn-solo-climb`, `pj-midtempo-driver`, `pj-fast-punch` |
| [Nirvana](nirvana/README.md) | grunge, punk, alt-rock | `nv-quiet-loud`, `nv-punk-burst`, `nv-quiet-confessional` |
| [Soundgarden](soundgarden/README.md) | grunge, heavy-rock, psychedelic, prog | `sg-heavy-riff-engine`, `sg-odd-meter-twist`, `sg-psych-slow-burn` |
| [Audioslave](audioslave/README.md) | hard-rock, alt-rock, funk-rock, ballad | `as-groove-riff-anthem`, `as-power-ballad-build`, `as-syncopated-funk-heavy` |
| [Radiohead](radiohead/README.md) | alt-rock, art-rock, electronic-rock, prog | `rh-quiet-eruption`, `rh-three-act-suite`, `rh-loop-grow` |
| [Pink Floyd](pink-floyd/README.md) | psychedelic, prog, ballad, ambient-rock | `pf-slow-epic-solo`, `pf-odd-meter-to-straight`, `pf-atmospheric-suite` |
| [Patricio Rey y sus Redonditos de Ricota](patricio-rey/README.md) | rock-nacional, blues-rock, ska, ballad | `pr-rock-stomp-vamp`, `pr-ska-offbeat-groove`, `pr-ballad-12-8` |
| [Sumo](sumo/README.md) | post-punk, dub-reggae, ska, new-wave, rock-nacional | `su-dub-bass-led`, `su-postpunk-motorik`, `su-ska-new-wave-quick` |
| [Spinetta y los Socios del Desierto](spinetta-y-los-socios-del-desierto/README.md) | blues-rock, hard-rock, jazz-rock, psychedelic, ballad | `ss-bluesy-hard-jam`, `ss-poetic-ballad-lift`, `ss-psych-jazz-groove` |

Total: 27 structures in 9 lanes.

## How the producer agent uses this folder

1. **Read the brief.** Ask the intake questions in [`_shared/selection-guide.md`](_shared/selection-guide.md) (four at most).
2. **Pick a lane.** Use the mapping table in the selection guide, or [`_shared/genre-index.md`](_shared/genre-index.md) when the user names a genre.
3. **Read that lane's README completely.** It has the lane profile, the per-structure section tables, and instructions for drums, bass, guitar and keys.
4. **Propose two structures, recommend one,** with BPM, meter, bars, approximate length, energy curve and the reason. Stop and wait for the user's choice.
5. **Write the song sheet.** Pick the key and mode, one original chord per bar for every section, and the final BPM. The field mapping is in [`_shared/section-vocabulary.md`](_shared/section-vocabulary.md).
6. **Create instruments one at a time:** drums, then bass, then guitar, then keys. Follow the lane README and [`_shared/arrangement-rules.md`](_shared/arrangement-rules.md). Check each new part against the approved parts, and ask the user to approve it before the next.
7. **Name everything** by the project's naming rule (see "Naming" in [`_shared/arrangement-rules.md`](_shared/arrangement-rules.md)).

## Rules that never change

- **One instrument at a time,** each fitted to what is already approved.
- **Ask before changing anything the user has approved,** and before editing code or configuration.
- **No copying.** Take the feel and the form of a lane, never its notes.
- **Standing sounds only:** Abbey Road 70s Drummer, Prime Bass, Session Guitarist Strummed Acoustic 1 and 2, Electric Storm Deluxe, Electric Mint, Hypha.
- **Honest status.** Maschine behaviour with these sounds is unverified until the user has heard it.

## How reliable is this?

- The lane profiles are written from general musical knowledge of each lane's habits (form, groove, dynamics). They are **not** bar-by-bar analyses of specific recordings, and bar counts are practical templates, not claims about particular songs.
- The Pearl Jam, Nirvana, Soundgarden, Audioslave and Pink Floyd profiles are the best established. The Radiohead profile is varied by nature. The Patricio Rey, Sumo and Spinetta y los Socios del Desierto profiles are the most general; each lane README says so. Confirm them by ear against the user's own references.
- Two ideas used by a few structures are not yet supported by `song.json`: a **section-level meter** (`time_sig` on a section) and a **section key shift** (`key_shift`). Affected lanes list this under "Known gap". Until the engine supports them, the producer should tell the user and write the song in one meter and key.
- `library/` (MIDI grooves) and `structures/` (forms) are separate on purpose: structures say what happens when; the library says how it is played.
