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

| Id | Title | Form | BPM | Meter | Bars | ≈ Minutes | Energy curve |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pf-slow-epic-solo` | Slow Epic with Climactic Solo | verse-chorus | 60–80 | 4/4 | 96 | 4.8–6.4 | ▁▃▆▅▆█▅ |
| `pf-odd-meter-to-straight` | Odd Meter into Straight Time | odd-meter | 110–130 | 4/4 | 64 | 2.8–3.3 | ▃▅▅▅█▅ |
| `pf-atmospheric-suite` | Atmospheric Suite | suite | 55–80 | 4/4 | 136 | 6.8–9.9 | ▁▃▅▁▅█▅▁ |
| `pf-radio-ballad` | Radio-Length Ballad | verse-chorus | 68–88 | 4/4 | 68 | 3.1–4.0 | ▁▃▅▃▅█▆▁ |
| `pf-instrumental-journey` | Instrumental Journey | instrumental | 70–95 | 4/4 | 112 | 4.7–6.4 | ▁▃▅█▅▁ |
| `pf-acoustic-electric-finale` | Acoustic Opening, Electric Finale | verse-chorus | 70–90 | 4/4 | 104 | 4.6–5.9 | ▁▃▅▃▅▆█▅ |
| `pf-pulse-drift` | Pulse and Drift | loop-build | 90–110 | 4/4 | 112 | 4.1–5.0 | ▁▃▅▃▆█▁ |
| `pf-nocturne` | Nocturne | through-composed | 55–70 | 4/4 | 96 | 5.5–7.0 | ▁▁▃▆▃▁ |
| `pf-slow-seven` | Slow Seven (whole song in 7/4) | odd-meter | 90–108 | 7/4 | 64 | 4.1–5.0 | ▃▅▅▆▅▁ |

### `pf-slow-epic-solo`: Slow Epic with Climactic Solo

- **Genres:** psychedelic, prog, ballad
- **Form:** verse-chorus (see [forms-primer](../_shared/forms-primer.md))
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

**Notes for this structure**

- Solo: three phrases, each with a longer held note than the one before.
- Outro vamp: 24 bars; keep drums constant and let guitar lines drift in and out.

### `pf-odd-meter-to-straight`: Odd Meter into Straight Time

- **Genres:** psychedelic, prog, blues-rock
- **Form:** odd-meter (see [forms-primer](../_shared/forms-primer.md))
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

**Notes for this structure**

- Write the 7/4 bass riff before anything else; the drums are built around its accent pattern.
- If the engine cannot mix meters, write the whole song in 7/4 or 4/4 and tell the user what changed.

### `pf-atmospheric-suite`: Atmospheric Suite

- **Genres:** psychedelic, prog, ambient-rock
- **Form:** suite (see [forms-primer](../_shared/forms-primer.md))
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

**Notes for this structure**

- Drums arrive in the verse; do not allow a pattern earlier than that.
- Keep a list of 'entrance events' (bass, guitar, drums, voice, solo) and space them evenly through the first half.

### `pf-radio-ballad`: Radio-Length Ballad

- **Genres:** psychedelic, ballad, alt-rock
- **Form:** verse-chorus (see [forms-primer](../_shared/forms-primer.md))
- **Order:** intro → verse → chorus → verse2 → chorus → solo → chorus-final → outro
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +8, bass +6, keys +4, guitar +3
- **Use when:** The song has the slow, spacey mood but must stay near four minutes.
- **Avoid:** Intros longer than eight bars.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro | 4 | 1 | keys | Keys alone. |
| verse | 12 | 2 | drums, bass, keys | Soft drums and bass. |
| chorus | 8 | 3 | drums, bass, keys, guitar | Guitar joins; richer harmony. |
| verse2 | 12 | 2 | drums, bass, keys, guitar | Same, with a guitar line. |
| solo | 12 | 5 | drums, bass, keys, guitar | Short, sustained guitar solo. |
| chorus-final | 8 | 4 | drums, bass, keys, guitar | Final chorus. |
| outro | 4 | 1 | keys, guitar | Keys and guitar fade. |

**Notes for this structure**

- Intro is four bars so the voice arrives quickly; keep the solo to twelve.
- The final chorus drops a notch (energy 4) so the ending feels like a landing.

### `pf-instrumental-journey`: Instrumental Journey

- **Genres:** psychedelic, prog, ambient-rock
- **Form:** instrumental (see [forms-primer](../_shared/forms-primer.md))
- **Order:** opening → theme → development → climax → recap → dissolve
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +8, bass +6, keys +5, guitar +4
- **Use when:** There is no lyric; the music tells the story.
- **Avoid:** Aimless wandering. Every section must change something audible.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| opening | 16 | 1 | keys | Ambient keys. |
| theme | 16 | 2 | bass, keys, guitar | A melodic theme on guitar over bass and keys. |
| development | 24 | 3 | drums, bass, keys, guitar | The theme grows; drums enter; harmony shifts. |
| climax | 24 | 5 | drums, bass, keys, guitar | Full band; a guitar peak. |
| recap | 16 | 3 | drums, bass, keys, guitar | The theme returns. |
| dissolve | 16 | 1 | keys, guitar | Fade to silence. |

**Notes for this structure**

- Define the theme as a four-bar guitar melody; every later section transforms it (slower, harmonised, inverted).
- Without a vocal, use dynamics changes at least every eight bars.

### `pf-acoustic-electric-finale`: Acoustic Opening, Electric Finale

- **Genres:** psychedelic, prog, ballad
- **Form:** verse-chorus (see [forms-primer](../_shared/forms-primer.md))
- **Order:** intro → verse → chorus → verse2 → chorus2 → electric-break → solo → outro
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +8, bass +6, keys +4, guitar +3
- **Use when:** The song has two halves: intimate first, grand second.
- **Avoid:** Electric sounds in the first half.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro | 8 | 1 | guitar | Acoustic guitar alone. |
| verse | 16 | 2 | bass, guitar | Acoustic guitar and bass. |
| chorus | 8 | 3 | drums, bass, guitar | Drums enter softly. |
| verse2 | 16 | 2 | drums, bass, guitar | Fuller. |
| chorus2 | 8 | 3 | drums, bass, guitar | Chorus again. |
| electric-break | 16 | 4 | drums, bass, keys, guitar | Electric guitar enters; keys add a pad. |
| solo | 16 | 5 | drums, bass, keys, guitar | Guitar solo. |
| outro | 16 | 3 | drums, bass, keys, guitar | Vamp that fades. |

**Notes for this structure**

- Acoustic sections use Strummed Acoustic; the electric entrance should be a single clear gesture.
- Outro vamp can fade by removing keys first, then guitar.

### `pf-pulse-drift`: Pulse and Drift

- **Genres:** psychedelic, prog, ambient-rock
- **Form:** loop-build (see [forms-primer](../_shared/forms-primer.md))
- **Order:** pulse → layer → groove → drift → swell → solo → fade
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +6, bass +4, keys +3, guitar +3
- **Use when:** A repeating bass figure is the identity of the song.
- **Avoid:** Changing the bass figure. It is the constant.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| pulse | 16 | 1 | bass | A repeating bass figure alone. |
| layer | 16 | 2 | bass, keys, guitar | Keys and guitar add slow layers. |
| groove | 16 | 3 | drums, bass, keys, guitar | Drums enter with a steady pattern. |
| drift | 16 | 2 | bass, keys, guitar | Drums drop out; the texture floats. |
| swell | 16 | 4 | drums, bass, keys, guitar | Drums return and the band builds. |
| solo | 16 | 5 | drums, bass, keys, guitar | Guitar solo over the pulse. |
| fade | 16 | 1 | keys | Keys alone. |

**Notes for this structure**

- Pulse: write a one- or two-bar bass figure and never change it.
- Drift: drums leave but the pulse stays; this is the moment to add slow keys swells.

### `pf-nocturne`: Nocturne

- **Genres:** psychedelic, ballad, ambient-rock
- **Form:** through-composed (see [forms-primer](../_shared/forms-primer.md))
- **Order:** intro → verse → verse2 → solo → verse3 → outro
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +10, bass +8, keys +6, guitar +5
- **Use when:** The song is a late-night lullaby with one moment of intensity.
- **Avoid:** Loud drums; a fast solo.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| intro | 16 | 1 | keys | Slow keys, wide spaces. |
| verse | 16 | 1 | bass, keys | Keys and bass, voice almost whispered. |
| verse2 | 16 | 2 | drums, bass, keys | Drums enter very softly. |
| solo | 16 | 4 | drums, bass, keys, guitar | A slow, sustained guitar solo. |
| verse3 | 16 | 2 | keys, guitar | Quiet again, keys and guitar. |
| outro | 16 | 1 | keys | Keys fade. |

**Notes for this structure**

- A whispered voice means the instruments stay under it; keep the keys above the bass register.
- Solo: three phrases, each longer than the last, ending on a held note.

### `pf-slow-seven`: Slow Seven (whole song in 7/4)

- **Genres:** psychedelic, prog
- **Form:** odd-meter (see [forms-primer](../_shared/forms-primer.md))
- **Order:** pulse → groove → verse → solo → comeback → fade
- **Feel:** swing 0.0; push/pull in ms (positive = behind the beat): drums +5, bass +3, keys +3, guitar +3
- **Use when:** The 7/4 bass riff is the identity of a dark, slow song.
- **Avoid:** Switching to 4/4; filling every bar.

| Section | Bars | Energy | Plays | Role |
| --- | --- | --- | --- | --- |
| pulse | 8 | 2 | bass | The 7/4 bass riff alone. |
| groove | 8 | 3 | drums, bass, keys | Drums and keys join; choose one accent grouping and keep it. |
| verse | 16 | 3 | drums, bass, keys, guitar | Voice enters; the guitar plays sparse notes. |
| solo | 16 | 4 | drums, bass, keys, guitar | Guitar solo over the verse changes. |
| comeback | 8 | 3 | drums, bass, keys | Back to the groove. |
| fade | 8 | 1 | bass, keys | Bass and keys fade. |

**Notes for this structure**

- The whole song is 7/4; the bar count is unchanged, but each bar is seven beats.
- Choose 4+3 or 3+4 for the accent grouping and write every instrument to it.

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
