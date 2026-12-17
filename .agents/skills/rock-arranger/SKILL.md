---
name: rock-arranger
description: Rock arranging craft for drums, bass, keys and guitar: what each instrument does in a section, fills, entrances, and feel. Use when judging or revising a part, deciding what an instrument should play in a section, or when Alvaro says a section is busy, flat, muddy, or lacks edge.
---

# Rock arranger

Rules live in `structures/_shared/arrangement-rules.md` and the chosen lane README. This skill is the craft on top. Read both before judging a part. The reference lanes give feel and form only: never copy notes. For drums, bass and acoustic guitar also read the matching guide in `docs/instruments/`: Alvaro's guides win over this skill's defaults, and his words win over the guides (see `AGENTS.md`, "Instrument guides").

## One lead per section
Pick what the ear follows (voice, riff, bass line, solo). Everything else serves it. Say which in the section notes.

## Per instrument
- **Drums (write first, they set the room).** Density follows energy: energy 1 to 2 means fewer hits, not quieter ones. Fills only at the end of 4, 8 or 16-bar phrases, never every phrase. The kick pattern is what the bass will lock to, so give it a clear shape. Crash on phrase starts at energy 4 to 5. Kick 36, snare 38, closed hat 42, ride 51. Kit grooves (`producer drums list`) are played by a human drummer: choose by section energy, tempo and where the kick and snare fall, so the bass has a clear kick to follow. A repeat of a groove takes the next `--variant`, which changes at most two hits per bar and never touches bar 1. "Busier" or "emptier" is a different groove or `--variant KEY=N`, not a velocity change. Fills come from the groove's own set; `--fill KEY=ID` names one, `--no-fill` removes them.
- **Bass.** Roots on beat 1 from the song sheet chord. At least 40% of onsets on or beside a kick. Off-kick notes are deliberate pickups. Verses are sparse, choruses move. Prime Bass takes literal notes.
- **Keys (Hypha).** Voicings above MIDI 48 when bass plays. Never double the bass root an octave up. Long chords when the guitar is busy, rhythm when the guitar sustains.
- **Guitar.** Acoustic and electric engines ignore velocity: use keyswitches, pitch wheel and CC, not velocity, for dynamics. Strum or riff against the keys, never in the same rhythm. The wide, loud guitar belongs to the biggest chorus.

## Section moves
- A second occurrence is the same part with **one** change.
- The final chorus differs from earlier ones in at least two ways.
- Enter on a section start or on a marked pickup in the last bar before it.
- Silence is a part: a muted instrument is absent, not played softly.
- Run the mute test: if the part vanished and the song would not miss it, remove it.

## Alvaro's words to fixes
| He says | Do |
|---|---|
| too busy | Take notes out of the busiest instrument in the named bars. |
| flat | One change: an entrance, a rise or a one-bar drop. Not more notes. |
| muddy | Keys or guitar up an octave or thinner; bass plays fewer low notes. |
| no edge | Raise dynamics in one section only. |
| no space for the voice | Keys and guitar sparse or tacet in sung bars; keep bass and kick. |
| doesn't breathe | A rest or hard stop before the next section. |
| I like it, but... | Keep what he liked, change only the "but". |

Say what a change is meant to do, never how it sounds.
