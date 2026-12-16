# Pink Floyd lane

**Reference lane:** lane of Pink Floyd  
**Character:** British psychedelic and progressive rock: slow, spacious, long  
**Genres:** psychedelic, prog, ballad, ambient-rock  
**How sure is this profile?** High: long builds, solo peaks and the 7/4-to-4/4 idea are well established.

> The structures below are *form* analyses (section order, bar counts, energy, who plays when).
> They contain no chords, riffs or melodies from any recording. Write the notes yourself, from the brief.

## 1. What this lane sounds like

- Slow tempos, long intros, and patience. Energy grows over minutes, not bars.
- The guitar solo is an emotional peak with long, sustained bends.
- Atmosphere and space matter: keys, effects and silence are all instruments.
- Occasionally an odd meter (7/4) for a verse and a switch to 4/4 for the solo.

## 2. Choose this lane when

- The brief says 'spacey', 'epic', 'melancholy', 'long', 'psychedelic', 'solo'.
- The song can run five minutes or more.

## 3. Structures in this lane

| Id | Title | BPM | Meter | Bars | ≈ Minutes | Energy curve |
| --- | --- | --- | --- | --- | --- | --- |
| `pf-slow-epic-solo` | Slow Epic with Climactic Solo | 60–80 | 4/4 | 96 | 4.8–6.4 | ▁▃▆▅▆█▅ |
| `pf-odd-meter-to-straight` | Odd Meter into Straight Time | 110–130 | 4/4 | 64 | 2.8–3.3 | ▃▅▅▅█▅ |
| `pf-atmospheric-suite` | Atmospheric Suite | 55–80 | 4/4 | 136 | 6.8–9.9 | ▁▃▅▁▅█▅▁ |

### `pf-slow-epic-solo`: Slow Epic with Climactic Solo

- **Genres:** psychedelic, prog, ballad
- **Order:** intro → verse → chorus → verse2 → chorus → solo → outro-vamp
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +10, bass +8, keys +5, guitar +4
- **Use when:** The song has a sad or yearning mood; a lead guitar moment is the emotional peak.
- **Avoid:** Fast tempos; short solos; staccato playing.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro | 8 | 1 | keys, guitar | Keys and clean guitar alone. |
| verse | 16 | 2 | drums, bass, keys | Soft drums, bass long notes, keys hold the harmony. |
| chorus | 8 | 4 | drums, bass, keys, guitar | Guitar fills the space; drums open up. |
| verse2 | 16 | 3 | drums, bass, keys, guitar | Same chords, more texture. |
| solo | 16 | 5 | drums, bass, keys, guitar | Guitar solo over a steady vamp; long sustained bends. |
| outro-vamp | 24 | 3 | drums, bass, keys, guitar | Vamp that repeats and fades; the guitar continues to play over it. |

### `pf-odd-meter-to-straight`: Odd Meter into Straight Time

- **Genres:** psychedelic, prog, blues-rock
- **Order:** intro → verse → bridge → verse → solo → outro
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +3, bass +0, keys +2, guitar +2
- **Use when:** The bass riff is the hook; the singer likes a dry, ironic or sardonic delivery.
- **Avoid:** Changing the meter more than once; a solo in 7/4.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro (7/4) | 4 | 2 | drums, bass | Bass riff in 7/4 with drums staying minimal. |
| verse (7/4) | 16 | 3 | drums, bass, guitar | 7/4 verse; drums lock to the bass riff, guitar and keys stay sparse. |
| bridge | 4 | 3 | drums, bass, guitar | Switch to 4/4 as a transition. |
| solo | 16 | 5 | drums, bass, keys, guitar | Solo over straight 4/4 with a bluesy feel. |
| outro | 8 | 3 | drums, bass, keys | Return to the riff and end. |

### `pf-atmospheric-suite`: Atmospheric Suite

- **Genres:** psychedelic, prog, ambient-rock
- **Order:** intro → theme → verse → interlude → build → solo → theme-return → fade
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +10, bass +8, keys +6, guitar +5
- **Use when:** The song is a long, immersive piece with room for atmosphere; seven minutes or more is acceptable.
- **Avoid:** A short radio format; sudden changes.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro | 16 | 1 | keys | Slow ambient keys; no rhythm. |
| theme | 16 | 2 | bass, keys, guitar | Bass and a guitar theme join; drums still absent. |
| verse | 16 | 3 | drums, bass, keys, guitar | Drums enter with a very gentle pattern; the vocal enters here. |
| interlude | 16 | 1 | keys, guitar | Dropout, ambient textures only. |
| build | 16 | 3 | drums, bass, keys, guitar | Gradual swell; drums add toms. |
| solo | 24 | 5 | drums, bass, keys, guitar | Extended guitar solo; the emotional peak of the track. |
| theme-return | 16 | 3 | drums, bass, keys, guitar | The theme returns, now with full band. |
| fade | 16 | 1 | keys, guitar | Fade to silence. |

## 4. Instructions for the producer agent

Write instruments **one at a time** in this order, and get the user's approval after each. Every new part is checked against the parts already approved (see `../_shared/arrangement-rules.md`).

### Drums (first)

- Very laid back (positive push, up to 10 ms): spare hats and toms, a simple backbeat. Let the cymbals ring.
- In suites, withhold the drums until the verse; entering them is a major event.

### Bass (second)

- Long, round notes with melodic movement between chords. In the 7/4 structure, the bass riff is the hook; write it first.
- Play fewer notes than you think. Space is what makes the groove feel big.

### Guitar (third)

- Verse: soft arpeggio or sustained single notes. Solo: slow, melodic, with long bends and held notes.
- Electric parts use the standing electric sounds; they ignore velocity, so write phrasing through keyswitches, pitch-wheel and CC.

### Keys (last, if the structure lists them)

- Hypha (the standing keys) creates the atmosphere: held chords, slow swells. Keys can stand alone as the intro and interlude.

## 5. Never

- Copy a Pink Floyd bass riff or melody. The odd-meter idea is a form, not a riff.
- Hurry. If the song feels too long, check the tempo and section lengths before cutting sections.
- Add an instrument to a section whose `Plays` column does not list it, unless the user asks.
- Present a structure as final. Propose, explain, and let the user adjust bars, order and energy.

## 6. Known gap

- The odd-meter structure uses section-level `time_sig`; `song.json` does not support that yet.

## Checklist before handing the lane's structure to the song sheet

- [ ] BPM chosen inside the structure's range, with the reason given to the user.
- [ ] Every section has chords written for every bar (one chord per bar), original to this song.
- [ ] Energy curve is intact: the peak section is the highest, and quiet sections stay quiet.
- [ ] Each section lists only the instruments it needs.
- [ ] User approved the order, bar counts and BPM.
