# Arrangement rules (all lanes)

These apply to every structure. A lane README adds style on top; it never overrides these.

## Order and approval

1. Drums, then bass, then guitar, then keys. One instrument at a time.
2. After each instrument the user listens and approves or adjusts. Do not start the next instrument until they do.
3. Every new part is checked against all approved parts (see "Lock-together" below) before it is shown.

## Lock-together

- **Bass follows the kick.** Place bass note onsets on or next to kick hits, especially in verses. A bass note that lands where the kick does not should be a deliberate pickup.
- **Keys leave room for the bass.** Keep keys voicings above the bass register (keep them above MIDI note 48, C3, when the bass is playing). Never double the bass root an octave above.
- **Guitar and keys do not play the same rhythm.** If the guitar strums on every beat, keys hold long chords; if the guitar plays short stabs, keys can sustain.
- **Leave room for the vocal.** In verses the melodic instruments stay out of the vocal's range and the busiest part is the drums or the bass, not a lead line.
- **Chords come from the song sheet.** Do not invent harmony in an instrument pass. Bass roots and keys/guitar voicings agree with the chord written for that bar.

## Energy and density

- Density follows the section's energy (see `section-vocabulary.md`). Energy 1 to 2 sections play fewer notes, not just quieter ones.
- Never raise the energy of a section above what the structure says without asking.
- Second occurrences of a section (verse 2, chorus 2) are the same part with **one** change: an added instrument, a new fill, a counter-line. Not a new part.
- The last chorus is the largest. If the structure has a `chorus-final`, make it different from the earlier choruses in at least two ways (more drums, wider guitar, extra bars).

## Entrances and exits

- Instruments enter on a section start or in the last bar of the previous section with a fill or pickup. Do not enter mid-phrase unless it is a marked pickup.
- A fill goes at the end of a 4, 8 or 16-bar phrase, not in every phrase.
- Silence is a part: when a section lists fewer instruments, the missing ones are muted, not played softly.

## Restraint

Play only what the song needs. If a part does not improve the section, remove it. When unsure, leave it out and offer it as an option.

## Feel and humanising

- `feel.push_pull_ms` is per instrument; **positive values are behind the beat**, negative values ahead.
- `feel.swing` runs from 0.0 (straight) to about 0.3 (heavy shuffle).
- Every pattern gets its own seed so no two patterns have the same micro-timing. Velocities vary within a pattern as a real player's would.
- The groove stays inside the tempo range given by the structure unless the user changes it.

## Standing sounds (the user's decision, 2026-12-16; do not suggest others)

| Instrument | Sound | Notes |
| --- | --- | --- |
| Drums | Abbey Road 70s Drummer | Kick 36, snare 38, closed hat 42, ride 51 |
| Bass | Prime Bass | Takes literal notes |
| Acoustic guitar | Session Guitarist Strummed Acoustic 1 and 2 | Pattern engine: ignores velocity; use keyswitches, pitch wheel and CC |
| Electric guitar | Electric Storm Deluxe and Electric Mint | Pattern engine: same as above |
| Keys | Hypha | Takes literal notes |

Maschine behaviour with these sounds is not yet verified. Do not claim a pattern "will sound like" something in Maschine until the user has heard it.

## Naming

The project's naming rule is set in the design spec (`docs/superpowers/specs/2026-12-16-producer-mk3-design.md`): `<song>-<section>-<instrument>-<variant>`, lower-case, for example `fire-chorus-bass-a`. The same names are used for MIDI files, Maschine patterns, scenes and the setup sheet.

The engine design under discussion proposes a different order (`<song>-<section>-<variant>-<instrument>`). Until the user settles it, follow the rule in the design spec and do not mix the two in one song.

## Originality

- Structures describe form only. Write riffs, bass lines, chord progressions and melodies fresh for the user's song.
- Do not reproduce a recognisable riff, bass line, melody or chord sequence from a reference band, even approximately. If a part starts to sound like a known song, change it.
- It is fine, and expected, to borrow a *feel*: tempo, groove type, density, who plays when.
