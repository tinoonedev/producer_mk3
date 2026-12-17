# Native Instruments SESSION BASSIST – PRIME BASS
## Complete performance, MIDI programming, Maschine MK3 and AI virtual bassist reference

**Version:** 1.0 | **Date:** 2026-12-17  
**Audience:** Human producers, arrangement assistants, MIDI-generating agents, virtual musicians and software engineers.  
**Primary use:** Original rock, alternative, grunge, psychedelic, progressive, post-punk, Argentine and Brazilian rock productions, including Astropolaris and a future live virtual band.

This document consolidates the two previous research installments into a portable Markdown knowledge base. Interactive diagrams have been converted to tables, formulas and code. Official instrument behavior, recommended creative techniques and untested integration assumptions are distinguished throughout.

### Evidence levels

- **[DOC]** Native Instruments documentation describes the behavior.
- **[REC]** Recommended musical or engineering starting point; not a manufacturer specification.
- **[CAL]** Requires testing against the installed PRIME BASS, Kontakt, Maschine and operating-system versions.
- **[EXAMPLE]** Original illustrative data, not a measured result or a transcription.

**Critical:** No actual Kontakt/Maschine instance has been tested for this guide. Do not mark an instrument or host capability as operationally verified until the calibration suite passes. In particular, do not treat sounding MIDI pitch as identical to PRIME BASS input MIDI note numbers without checking the playable region.

## Contents

1. Corrections and implementation overview
2. Instrument modes and sample engine
3. Keyswitches and register mapping
4. MIDI controllers
5. Articulations, transitions and expression
6. Native Maschine MK3 setup
7. Controller Editor and MIDI routing
8. Factory-pattern workflows
9. Realism and musicianship engine
10. Genre profiles
11. Original groove examples
12. Sound settings
13. Studio mixing
14. Arrangement intelligence
15. Agent architecture and contracts
16. Instrument definition and state
17. MIDI compiler
18. Maschine MIDI import
19. Calibration and testing
20. Pattern playback settings
21. Live-performance architecture
22. Agent system instructions
23. Implementation roadmap
24. Official references
25. Technical assessment

---

## 1. Corrections and implementation overview

| Topic | Correct implementation or caution |
|---|---|
| Slides | B1 is a dedicated sampled-slide modifier in the Melody instrument; pitch bends are distinct. |
| Pattern slides | In compatible single-note patterns, high incoming velocity (above 110) can request slides. |
| Slap vs Pop | The behavior depends on tapping versus holding D#1, not simply two velocity zones. |
| Round robin | CC3 resets the variation counter; do not reset before each note. |
| Transport offset | CC111 adjusts pattern phase for metric changes. |
| Fret position | CC114 selects a discrete preference from positions 0–12. |
| Pattern dynamics | Impact controls pattern intensity; ordinary pitch-trigger velocity is not normal played-note dynamics. |
| Hammer-ons/pull-offs | Open notes, interval no greater than three semitones, overlap and significantly softer destination. |
| Hybrid | When Pattern is the default, Pop is unavailable. |
| MIDI routing | A Maschine macro receiving a CC is not proof that the internal Kontakt patch receives that CC. |
| Note mapping | Keyswitch pitches and sounding pitches are distinct domains. Confirm numerical mapping and playable range. |
| Quantization | Pattern triggers benefit from anticipation; manual melody timing follows musical onset. |
| Sound presets | Suggested parameter values below are producer starting points, not verified factory presets. |

## 2. PRIME BASS sound engine and instrument modes

[DOC] PRIME BASS is a sampled vintage electric bass for Kontakt, with finger and pick performances, playable articulations, recorded/sequenced patterns and integrated amp/effect processing. NI lists 355 patterns (including 209 phrases), and 81 song presets. Patterns adapt to host tempo; the library combines recordings with single-note sample sequencing.

| Capability | Prime Bass.nki (Pattern) | Melody .nki |
|---|---|---|
| Factory grooves | Yes | Yes |
| Pattern slots | 8 | 4 |
| Original note-by-note performance | No; pattern-driven pitch control | Yes |
| Full manual articulations | Limited | Yes |
| Manual melodic fills | Limited | Yes |
| Sampled melodic transitions | Pattern dependent | Yes |
| Hybrid switching | Not the purpose of this variant | Yes |
| Recommended role | Fast arranged accompaniment | Original studio bass and live virtual musician |

**[REC] Default for the AI bassist: Melody instrument, Melody default mode, Mono, Open articulation.** Use Pattern mode when a recorded groove is preferable; Hybrid mode is useful for recorded patterns plus original fills.

Architecture:

```text
Musical director → original melody / factory groove / hybrid
                 → performance planner
                 → instrument MIDI compiler
                 → Kontakt PRIME BASS → audio processing → mixer
```

## 3. Complete keyswitch map

### 3.1 Pitch notation: do not confuse display labels and bytes

Kontakt/NI-style octave labeling commonly uses C3 for MIDI 60, while scientific pitch notation uses C4 for MIDI 60. Under this NI convention C1=36 and B1=47. This is the **candidate numerical map**, to be confirmed on the actual installed instrument before compiling any production MIDI. NI's documented labels are the authority; the absolute byte mapping is a calibration requirement.

| NI display label | Candidate MIDI number | Scientific pitch name of the same input key |
|---|---:|---|
| E0 | 28 | E1 |
| C1 | 36 | C2 |
| B1 | 47 | B2 |
| C2 | 48 | C3 |
| C3 | 60 | C4 |

The physical bass's lowest E has a sounding frequency near 41.2 Hz (sounding MIDI 28). A playable key in PRIME BASS may be mapped to that note while carrying a higher input MIDI number. Inspect the blue playable region and render a calibration sweep. Store an explicit sounding-pitch → input-note mapping. **Never send a musical note that collides with a keyswitch.** A constant transposition may work but must be demonstrated; a per-note lookup is more robust.

### 3.2 Melody instrument

| NI label | Candidate MIDI | Function | Behavior |
|---|---:|---|---|
| C1 | 36 | Open | Select unmuted articulation |
| C#1 | 37 | Muted | Select damped pitched articulation |
| D1 | 38 | Flageolet | Select harmonic articulation |
| D#1 | 39 | Slap / Pop | Tap selects slap; hold while playing for pop |
| E1 | 40 | Pattern slot 1 | Temporary hold in Melody default mode |
| F1 | 41 | Pattern slot 2 | Temporary hold in Melody default mode |
| F#1 | 42 | Pattern slot 3 | Temporary hold in Melody default mode |
| G1 | 43 | Pattern slot 4 | Temporary hold in Melody default mode |
| G#1 | 44 | Upward ending slide | End ringing notes; velocity influences speed |
| A1 | 45 | Downward ending slide | End ringing notes; velocity influences speed |
| Bb1 | 46 | Dead notes | Tap for percussion, hold with pitched keys for chromatic dead notes |
| B1 | 47 | Sampled slide modifier | Hold at destination onset; prior note determines interval and direction |

[DOC] In the regular Pattern instrument, C1–G1 selects the eight pattern slots; G#1 is a long ending; A1 is a downward ending; Bb1 gives mute/thumb-slap sounds; B1 gives a downward slide (high velocity can generate up-down). Do not apply the Melody mapping to the regular Pattern instrument.

[DOC] With Melody configured as the default, holding a pattern switch temporarily changes to pattern playback. With Pattern as default, holding a melody switch temporarily permits manual playing. Pop is not available in the latter configuration. D#1 may generate a preparatory percussive sound; avoid unnecessary retriggers.

Flageolet pitches and available harmonic positions need checking: the first overtone is above the played note. Do not assume ordinary pitched-note input/output mapping applies to harmonics.

### 3.3 Articulation balance by genre [REC]

| Technique | Grunge | Alternative | Psychedelic | Funk rock |
|---|---:|---:|---:|---:|
| Open | 88% | 78% | 75% | 50% |
| Muted | 5% | 12% | 10% | 15% |
| Dead notes | 4% | 5% | 5% | 15% |
| Slides / legato | 3% | 5% | 8% | 10% |
| Harmonics | 0% | 0% | 2% | 0% |
| Slap / pop | 0% | 0% | 0% | 10% |

These are tendencies rather than quotas. Techniques can overlap, and musical context overrides percentages.

## 4. MIDI continuous controller reference

Maintain persistent controller state; CCs do not automatically reset at note-off.

| Message | Values | Purpose |
|---|---|---|
| CC1 | 0–127 | Melody vibrato depth; can be routed to pattern Impact depending on configuration |
| CC3 | event | Round-robin reset; verify triggering value |
| CC64 | 0–127 | Sustain behavior; verify mode/host |
| CC111 | 0–127 | Pattern transport offset |
| CC112 | 0–127 | Vibrato speed selection |
| CC113 | 0–127 | Melody pitch bend target |
| CC114 | 0–127 | Fret position preference |
| Pitch wheel | unsigned 0–16383 or signed −8192…8191 | Melody pitch bend; Pattern Impact depending on setup |
| Note velocity | 1–127 | Performance intensity and conditional articulations |
| MIDI Learn | Parameter-dependent | Optional additional controls, e.g. decay |

### 4.1 Vibrato speed (CC112)

| Range | Rate | Representative value |
|---|---|---:|
| 0–42 | Slow | 21 |
| 43–84 | Medium | 63 |
| 85–127 | Fast | 106 |

CC1 controls depth. [REC] Prefer delayed onset on sustained notes over full-depth vibrato from the very beginning.

| Musical use | CC1 depth target | Rate |
|---|---:|---|
| Repeated rock eighths | 0 | Off |
| Sustained verse | 8–20 | Slow |
| Emotional line | 20–45 | Slow/medium |
| Sustained chorus | 10–30 | Medium |
| Solo ending | 30–60 | Medium |
| Dramatic psychedelic | 40–70 | Slow/medium |

Example envelope: CC112=21, CC1=0 at attack; after 250 ms, ramp CC1 to 35 across 180 ms; fade or reset after release. These are suggested timings and values, not instrument-defined thresholds.

### 4.2 Pitch-bend target (CC113)

| Range | Target | Recommended value |
|---|---|---:|
| 0–21 | All | 10 |
| 22–42 | Lowest | 32 |
| 43–63 | Highest | 53 |
| 64–84 | Softest | 74 |
| 85–105 | Loudest | 95 |
| 106–127 | Latest | 116 |

For monophonic rock, All is usually sufficient. Highest or Latest can be useful for melodic lines over an open pedal or double-stops. Test interactions with Mono mode.

### 4.3 Fret position (CC114)

| Position | CC range | Representative |
|---:|---|---:|
| 0 | 0–9 | 4 |
| 1 | 10–19 | 14 |
| 2 | 20–29 | 24 |
| 3 | 30–39 | 34 |
| 4 | 40–49 | 44 |
| 5 | 50–59 | 54 |
| 6 | 60–69 | 64 |
| 7 | 70–79 | 74 |
| 8 | 80–89 | 84 |
| 9 | 90–99 | 94 |
| 10 | 100–109 | 104 |
| 11 | 110–119 | 114 |
| 12 | 120–127 | 124 |

Position 0 allows open strings. Higher positions can favor warmer alternate string/fret choices. CC114 is a preference, **not guaranteed direct string selection**. Set a stable position over a phrase; change only for purposeful shifts. Verse starting point: 2–4; higher melodic passages: 5–8. Verify response when a note is only physically playable on one or two strings.

### 4.4 Round robin (CC3)

[DOC] Reset sample variation sequence for repeatability. [REC] Use before comparable renders or test cases, not every note. Live performances should normally let repeated-sample variation proceed naturally. Compare identical renders after reset to establish which additional random, phase or host factors affect determinism.

### 4.5 Pattern transport offset (CC111)

The pattern engine uses a two-bar reference cycle; 12 controller units represent a quarter note, 6 an eighth, 4 an eighth-note triplet. Example offsets:

| Amount | CC111 |
|---|---:|
| None | 0 |
| Eighth triplet | 4 |
| Eighth | 6 |
| 1 quarter | 12 |
| 2 quarters | 24 |
| 3 quarters | 36 |
| 4 quarters / 1 bar in 4/4 | 48 |
| 5 quarters | 60 |
| 6 quarters | 72 |
| 7 quarters | 84 |
| 8 quarters / 2 bars | 96 |

[CAL] Test wraparound, offset direction and behavior at actual meter changes. This controller is not ordinary MIDI track delay.

## 5. Realistic techniques and MIDI event scheduling

### 5.1 Open and muted playing

Open means normally plucked/unmuted, not necessarily an open physical string. Use Mono for most rock. Select finger for warmer melodic parts or pick for driving/gritty articulation. Persist the selection across a section, vary velocities by phrase and leave physical gaps between attacks.

Muted pitched notes (C#1), short Open notes and dead notes (Bb1) have different sounds. Do not treat them as equivalent.

### 5.2 Hammer-on / pull-off

[DOC] Open articulation, two overlapping notes, interval up to a minor third (1–3 semitones) and substantially softer second note. Ascending = hammer-on; descending = pull-off. [CAL] Exact velocity threshold and overlap duration are not established.

[REC] Start with source velocity 95–110, destination 45–70, 15–50 ms overlap; test Mono. Avoid overlapping unrelated notes.

Example in sounding pitches, with input keys resolved through calibration:

```json
[
  {"time_ms":0,"type":"note_on","sounding_midi":28,"velocity":100},
  {"time_ms":240,"type":"note_on","sounding_midi":31,"velocity":65},
  {"time_ms":260,"type":"note_off","sounding_midi":28},
  {"time_ms":480,"type":"note_off","sounding_midi":31}
]
```

The example E1→G1 uses a three-semitone interval; notes overlap 20 ms. Translate these sounding notes into valid input keys.

### 5.3 Sampled fretboard slides (B1)

[DOC] The Melody B1 modifier starts the target note with a sampled slide whose direction and interval depend on the previous pitch. Prefer this over artificial pitch wheel glides for natural fret-to-fret transitions.

[REC/CAL] Timing test example; compare the source held versus released before destination to determine optimal behavior.

```json
[
  {"time_ms":0,"type":"note_on","sounding_midi":40,"velocity":95},
  {"time_ms":450,"type":"keyswitch_on","ni_key":"B1","velocity":80},
  {"time_ms":480,"type":"note_off","sounding_midi":40},
  {"time_ms":500,"type":"note_on","sounding_midi":43,"velocity":102},
  {"time_ms":550,"type":"keyswitch_off","ni_key":"B1"},
  {"time_ms":1000,"type":"note_off","sounding_midi":43}
]
```

Use at phrase entrances, section transitions, moving registers and melodic fills. Measure actual sample onset latency and audible interval. Earlier examples using raw MIDI numbers 40 and 43 as both notes and keyswitches are unsafe without mapping; this version explicitly separates them.

### 5.4 Ending slides

G#1 ends ringing notes with an upward slide; A1 ends them downward. With no ringing note, a regular slide may sound. Velocity affects slide speed; higher velocity corresponds to faster slide in the documented mapping. Use on final sustained notes before a break, chorus ending, dramatic stop or instrumental entrance. Keep only the desired note ringing and confirm note-off timing.

### 5.5 Dead and ghost notes

- Dead: tap Bb1, or hold Bb1 while playing chromatically selected keys.
- Ghosted pitched: quiet Open/Muted note, often shortened.
- Muted pitched: C#1 and target note.
- Staccato: shorter ordinary note, not a distinct sampled articulation.

Place percussive events before strong kicks or new roots, rather than uniformly adding them to every bar. Return to the intended articulation after temporary modifiers.

### 5.6 Pitch bend

| State | Unsigned | Signed (e.g. mido) |
|---|---:|---:|
| Lowest | 0 | -8192 |
| Center | 8192 | 0 |
| Highest | 16383 | 8191 |

Pitch wheel is not a CC. Use it for small expressive scoops, bends and deliberate effects. Measure the actual pitch range and curve rather than assuming selectable 2/5/12 semitone ranges. If a desired bend is outside the calibrated range, use a sampled slide or other appropriate technique. Reset wheel to center before the next unbent note. CC113 Latest may isolate bends in polyphonic passages.

---

## 6. Maschine MK3 native workflow

### 6.1 Project setup

1. Create Group `BASS – PRIME BASS`.
2. Load Prime Bass Melody into Sound 1 via the instrument/NKS browser or load Kontakt and open the Melody .nki manually.
3. Leave other Sound slots empty initially.
4. Set Playback Default Mode to Melody and Mono, articulation Open, finger or pick.
5. Set preferred fret position 2–4 and vibrato off.
6. Create a 4- or 8-bar Pattern; match tempo/time signature to the song.
7. Save a neutral reference preset after calibration.

### 6.2 Performing and editing with pads

Select the Sound → KEYBOARD → Chromatic scale → choose octave/root until the desired playable or keyswitch region appears. Disable fixed velocity for expressive playing. Record a bassline, inspect the Pattern Editor in Keyboard view and edit note pitch, velocity, timing, duration and articulation note events. Scale/chord filtering can hide or transpose keyswitches; avoid it for the control octave.

### 6.3 Proposed 16-pad articulation bank (Controller Editor MIDI mode)

| Pad | Label | Message |
|---:|---|---|
| 1 | OPEN | C1 (candidate note 36) |
| 2 | MUTED | C#1 (37) |
| 3 | HARMONIC | D1 (38) |
| 4 | SLAP/POP | D#1 (39) |
| 5 | PATTERN 1 | E1 (40) |
| 6 | PATTERN 2 | F1 (41) |
| 7 | PATTERN 3 | F#1 (42) |
| 8 | PATTERN 4 | G1 (43) |
| 9 | SLIDE UP | G#1 (44) |
| 10 | SLIDE DOWN | A1 (45) |
| 11 | DEAD | Bb1 (46) |
| 12 | SLIDE MOD | B1 (47) |
| 13 | FRET 0 | CC114=4 |
| 14 | FRET 3 | CC114=34 |
| 15 | FRET 5 | CC114=54 |
| 16 | FRET 7 | CC114=74 |

Configure momentary note messages with note-on and note-off; retain velocity when required. Do not toggle Pop, dead-note modifier, B1 or temporary pattern switches. Fixed CC pads are a template proposal requiring verification that Controller Editor supports desired press/release behavior. A separate pad bank can contain musical notes in the desired scale.

Alternative native experiment: configure secondary Sounds with MIDI output routed to the PRIME BASS Sound, set individual Base Keys, rename and color. [CAL] Do not assume intra-project forwarding works for arbitrary note/CC routing; test actual Kontakt response before relying on it.

### 6.4 Smart Strip

PITCH mode sends pitch-wheel behavior, useful for Melody bends or routed Impact in Pattern mode. MOD mode sends modulation for CC1-like expression. Record strip movements when supported. Confirm replay, not just live response.

### 6.5 MIDI control lanes vs. plug-in modulation

In Maschine software, select the Sound and expand the Control Lane below the Pattern Editor. Select the MIDI connector icon, add a MIDI track, choose the controller by right-clicking the unassigned track, and draw events.

**Important:** NI's Maschine documentation describes MIDI automation tracks feeding enabled MIDI output and MIDI export. This does not by itself prove delivery of arbitrary CC tracks to Kontakt loaded in the very same Sound.

| Mechanism | Behavior |
|---|---|
| Maschine modulation | Changes exposed host/plugin parameters |
| Macro control | Controls assigned parameters |
| MIDI automation track | MIDI events for supported output/export |
| Incoming raw MIDI | Note/controller delivery from a configured port |
| MIDI Learn | Kontakt parameter mapped to a received controller |

Test CC114, CC112, CC113 and pitch wheel separately for live input and recorded playback. Use host automation for exposed internal parameters where possible. NI documents MIDI Learn for Damping Decay.

Suggested custom eight-knob macro page (not a factory NKS map):

1. DI Tone
2. DI Drive
3. Note Decay
4. Fret Noise
5. Amplifier Drive
6. Compression
7. Pattern Impact
8. Output or additional expression

## 7. Controller Editor, Ableton and virtual MIDI routing

MK3 MIDI mode: **SHIFT + CHANNEL (MIDI)** to switch modes; use Native Instruments Controller Editor for custom assignments.

| Knob | MIDI |
|---:|---|
| 1 | CC1 vibrato |
| 2 | CC112 speed |
| 3 | CC113 bend target |
| 4 | CC114 position |
| 5 | CC20 optional decay |
| 6 | CC21 optional tone |
| 7 | CC22 optional drive |
| 8 | CC23 optional noise |

CC20–23 are proposed MIDI Learn assignments, not native instrument controls. Set Smart Strip pitch bend with center return if the editor/host supports it. Verify message behavior through a MIDI monitor.

### macOS virtual band routing [REC/CAL]

1. Enable the IAC Driver in Audio MIDI Setup.
2. Create bus `AI_BASS`.
3. Configure the agent's real-time MIDI output to that bus.
4. Configure Maschine or Ableton to accept it on a dedicated channel.
5. Route to Kontakt (instrument input channel must match).
6. Verify all keyswitch and CC messages and actual rendered sound.
7. Prevent feedback loops and duplicate forwarding.
8. Save versions and routing configuration.

```text
AI bassist (notes/CC) ──┐
                        ├─ virtual MIDI bus / host ─ Kontakt ─ audio bus
MK3 (human control) ────┘
```

For straightforward composition, Maschine standalone plus Kontakt works well. For full expressive live MIDI control, hosting Kontakt directly in Ableton may simplify routing; verify the exact installed host. Do not conflate MK3 native Maschine mode with Controller Editor MIDI mode.

## 8. Creating factory-pattern grooves

### 8.1 Pattern types and roles

Recorded loops offer authentic performances but less note-level control. Single-note patterns have more flexible pitch and expression behavior. Phrases preserve melodic relationships around an input pitch, while One Pitch mode retains rhythmic structure while allowing external pitch sequencing. Pattern and phrase are not the same classification as recorded vs. single-note.

For a progression such as Em–C–G–D, assign a phrase or One Pitch groove and change the input pitch as appropriate. For original material, prefer One Pitch or Melody mode.

Suggested four slots:
- E1 verse main
- F1 verse variation
- F#1 chorus
- G1 fill/transition

Pattern Inspector: Start Shift, End Step (length), Volume, tempo ratio, and compatible articulation/fret settings. If you change pattern identity, timing ratio, length or start shift, re-export its trigger MIDI.

### 8.2 Trigger timing and dynamics

[DOC] Trigger pattern pitches and switches slightly ahead of their musical positions; avoid overlapping pattern pitch triggers. Host transport is the timing reference. [REC] Start testing a 20–50 ms anticipation and refine by listening. This is not a mandated NI delay. Manual melody follows actual onsets; hybrid mode must account for both.

Impact is the pattern intensity control. Suggested normalized knob values (not universal CC bytes):

| Section | Impact |
|---|---|
| Intro | −30 to −15% |
| Quiet verse | −35 to −10% |
| Driving verse | −10 to +15% |
| Build | Gradually toward +40% |
| Chorus | +25 to +50% |
| Climax | +45 to +75% |
| Breakdown | −45 to −20% |

Use intentional arrangement curves. Do not indiscriminately dip Impact at each harmonic change. Velocity above 110 can trigger slides for compatible single-note patterns; avoid accidental transitions if those pitches are intended only as triggers.

### 8.3 Pattern MIDI export

Use the instrument's phrase MIDI drag-and-drop mechanism. The exported data can represent pattern selection and pitch changes driving the engine in One Pitch mode, rather than isolated note-for-note sampled performances. Start at an odd-numbered bar when using host sync. Store pattern identity, slot, root, mode, inspector settings, tempo, MIDI role and local audio reference (if available). Never treat factory trigger MIDI as general-purpose bass note data without interpreting it.

---

## 9. Realism engine: playing like a human bassist

### 9.1 Musical and physical planning

Separate the following layers: harmony, rhythm, fretboard, articulation, humanization and expression.

Standard four-string tuning (sounding MIDI numbers):

| String | Scientific pitch | MIDI | Frequency |
|---|---|---:|---:|
| E | E1 | 28 | 41.20 Hz |
| A | A1 | 33 | 55.00 Hz |
| D | D2 | 38 | 73.42 Hz |
| G | G2 | 43 | 98.00 Hz |

Physical note alternatives are calculated as pitch minus open-string MIDI. For example, E2 (40) can occur at E-string fret 12, A-string fret 7 or D-string fret 2. Timbres differ. Use a sensible fretboard model, not an assumption that CC114 guarantees any exact fingering.

```python
STANDARD_TUNING = [28, 33, 38, 43]

def get_fret_candidates(pitch, max_fret=20):
    return [{"string": i, "fret": pitch - p}
            for i, p in enumerate(STANDARD_TUNING)
            if 0 <= pitch - p <= max_fret]

def movement_cost(previous, candidate, preferred_fret):
    return (abs(previous["fret"] - candidate["fret"]) * 1.0
            + abs(previous["string"] - candidate["string"]) * 1.5
            + abs(candidate["fret"] - preferred_fret) * 0.3)
```

[REC] Add constraints for hand shifts, string skips, feasible slide/legato candidates and avoidance of accidental note overlaps. Model physical finger choices independently of actual sample selection. More complicated performances can require dynamic programming across an entire phrase rather than greedily selecting the cheapest next note.

### 9.2 Velocity

Vary based on function rather than independent uniform randomness.

| Function | Suggested MIDI velocity |
|---|---:|
| Strong downbeat | 100–118 |
| Regular eighth | 80–100 |
| Offbeat | 72–94 |
| Passing | 65–88 |
| Ghosted pitched | 30–60 |
| Dead | 45–85 |
| Legato target | 45–70 |
| Dramatic accent | 110–124 |

Example eighth-note contour: 108, 87, 98, 84, 105, 90, 96, 79. These are performance heuristics, not sample layer boundaries.

### 9.3 Microtiming

| Style | Suggested displacement relative to intended groove |
|---|---|
| Driving punk | −5 to −12 ms |
| Tight alternative | −5 to +5 ms |
| Conventional rock | 0 to +8 ms |
| Laid-back psychedelic | +8 to +18 ms |
| Funk | Subdivision-dependent |
| Progressive | Tight around important accents |

Use drum performance timing as the anchor. Correlate timing of mutually intended accents; do not independently randomize every instrument. A useful model is intended grid onset + drummer anchor offset + section-level feel + small bounded residual. Preserve loop boundaries and avoid negative ticks.

Eighth duration = 30000 / BPM ms. At 110 BPM it is 272.7 ms. At 120 BPM it is 250 ms.

### 9.4 Gate and rhythmic space

| Behavior | Gate ratio |
|---|---|
| Staccato | 25–45% |
| Muted rhythmic | 35–65% |
| Driving eighths | 75–90% |
| Flowing | 85–98% |
| Sustained | 95–100% |
| Legato | Intentional overlap beyond next onset |

E.g., at 120 BPM, an 80% eighth gate is 200 ms with 50 ms gap. For unusual subdivisions calculate relative to actual interval, not always the eighth-note duration. Use short releases, rests and muting to reinforce the groove.

### 9.5 Drum-bass interaction

Example drummer input:

```json
{"tempo":105,"time_signature":[4,4],"kick_beats":[0,1.5,2,3.5],"snare_beats":[1,3],"hi_hat_subdivision":"eighth","groove_feel":"straight","section_energy":0.65}
```

Reinforce selected strong kicks, sustain through selected snares, anticipate changes, create syncopation, leave vocal space and respond to guitar riffs and drum fills. The bass does not have to mirror every kick. Prefer a recognizable motif with intentional variations rather than constant novelty.

## 10. Genre-specific profiles [REC]

Use broad performance characteristics, not transcriptions or exact imitations of existing songs.

| Parameter | Grunge | Post-punk | Psychedelic/prog | Argentine alt. | Brazilian dub/rock |
|---|---|---|---|---|---|
| Musical associations | Nirvana, Pearl Jam, Audioslave | Joy Division | Pink Floyd, Radiohead | Patricio Rey, Sumo, Charly García, Serú Girán | O Rappa |
| Technique | Pick/aggressive fingers | Pick | Fingers | Fingers or pick | Fingers |
| Base velocity | 88–108 | 80–100 | 65–95 | 78–102 | 75–98 |
| Accent | 108–120 | 100–115 | 90–110 | 95–115 | 90–110 |
| Fret preference | 0–4 | 3–8 | 3–7 | 2–6 | 3–6 |
| Gate | 75–94% | 85–98% | 85–100% | 70–95% | Variable |
| Vibrato | Rare | Selective | Sustained notes | Selective | Selective |
| Slides | Section transitions | Melodic | Moderate | Moderate | Selective |
| Harmony | Root/fifth/octave/chromatic approach | Pedals, motifs, melody | Pedals, inversions, counter-melody | Roots, 7ths, passing notes | Repetition, syncopated roots |
| Tone | Midrange, saturation | Bright mids | Warm DI | Warm defined mids | Thick lows |
| Attitude | Aggressive, riff-aware | Melodic, persistent | Spacious, expressive | Conversational | Space and percussion |

## 11. Original groove examples

All pitches are **sounding musical pitches** unless explicitly marked as input keys. First translate through calibrated mapping. These are original examples.

### 11.1 Driving alternative rock, 110 BPM, Em

| Beat | Pitch | Velocity | Gate | Technique |
|---|---|---:|---:|---|
| 1 | E | 110 | 88% | Open |
| 1 & | E | 88 | 80% | Open |
| 2 | B | 100 | 85% | Open |
| 2 & | E | 92 | 90% | Open |
| 3 | E | 107 | 90% | Open |
| 3 & | G | 94 | 75% | Open |
| 4 | E | 101 | 85% | Open |
| 4 & | F# | 80 | 80% | Open |
| 4 a | G | 60 | 80% | Legato candidate |

Choose a physically plausible octave (e.g. E1, B1, G1, F#1). Extend F# duration through the G onset to actually trigger a hammer-on; otherwise it is just a softer note. Gate percentages must reference the correct subdivisions.

### 11.2 Atmospheric psychedelic, 76 BPM

Progression Em–Cmaj7–Am7–Bm.

| Bar | Main | Secondary | Performance |
|---:|---|---|---|
| 1 | E | B, G | Warm sustain |
| 2 | C | E | Gentle response |
| 3 | A | G, E | Slide into phrase |
| 4 | B | F#, D | Resolve toward E |

Finger playing, position 4–5, subtle delayed vibrato, moderate decay.

### 11.3 Syncopated Latin alternative, 98 BPM, Am

| Beat | Pitch/function | Velocity | Articulation |
|---|---|---:|---|
| 1 | A | 105 | Open |
| 1 e | Rest | — | — |
| 1 & | A | 78 | Muted |
| 2 | Rest | — | — |
| 2 & | E | 96 | Open |
| 2 a | Dead note | 58 | Dead |
| 3 | G | 98 | Open |
| 3 & | A | 90 | Open |
| 4 e | C | 72 | Open |
| 4 & | B | 65 | Passing |
| 4 a | A | 85 | Open |

Preserve deliberate silence, avoid overplaying the vocal and use percussive notes sparingly.

## 12. Advanced sound engine configuration

[DOC] The Bass Settings, Playback and Amps & FX pages define instrument character and processing. The following knob values are normalized creative starting points, not factory values, calibrated decibels or guaranteed MIDI assignments.

| Parameter | Function |
|---|---|
| Signal Drive | Tube/transformer coloration |
| Signal Tone | Instrument brightness and attack |
| MIC 1, MIC 2 | Additional acoustic microphone signals |
| Damping Decay | Sustain and note decay; supports MIDI Learn |
| Fret Noise | Physical movement/noise character |
| Tuning | Original versus corrected pitch behavior |
| Octave Down | Sample-set transposition; recalibrate sounding pitches when enabled |

### 12.1 Drive

| Style | Suggested normalized setting |
|---|---|
| Atmospheric | 5–15% |
| Classic rock | 15–30% |
| Alternative | 20–40% |
| Grunge | 30–55% |
| Post-punk | 15–35% |
| Progressive | 10–30% |
| Dub/reggae rock | 5–20% |
| Heavy rock | 35–60% |

### 12.2 Tone

| Context | Suggested normalized position |
|---|---|
| Ambient intro | 30–45% |
| Clean guitar verse | 40–60% |
| Distorted chorus | 65–85% |
| Melodic post-punk | 75–95% |
| Dub section | 15–35% |
| Psychedelic solo | 45–70% |

Brightness can improve note definition under high guitar density without necessarily reducing bass weight. Audition against the entire arrangement.

### 12.3 Decay, fret noise and tuning

Decay, note gate, sampled release, mute articulation and compressor sustain are separate. Increasing decay does not necessarily restore notes that are too short; extending every MIDI note destroys rhythmic separation.

Suggested fret-noise levels: polished pop 10%, atmospheric 20%, alternative 30%, exposed DI 40%, raw grunge 50%. Prefer automatically generated physical noise instead of inserting artificial squeaks randomly. Compare original and corrected tuning: original variations can sound organic; corrected may sit better in dense layers. Retune/calibrate if octave or tuning settings change.

## 13. Professional mixing and studio production

Signal path: PRIME BASS articulation and tone → saturation → amplifier/cabinet → corrective EQ → compression → tonal EQ/saturation → final bass bus.

Use internal amp/effects or external processing as needed; avoid automatically duplicating amp simulation. Keep track of actual preset, plug-in parameters, routing and version.

### 13.1 Frequency regions

| Frequency | Character |
|---|---|
| 20–35 Hz | Subsonic rumble |
| 40–80 Hz | Low-end weight |
| 80–150 Hz | Fullness, many fundamentals |
| 150–300 Hz | Warmth / potential muddiness |
| 300–600 Hz | Body / woodiness |
| 600 Hz–1 kHz | Growl and definition |
| 1–2.5 kHz | Pick attack, melody clarity |
| 2.5–5 kHz | String presence |
| Above 5 kHz | Brightness and noise |

### 13.2 EQ starting presets

| EQ | Warm rock | Grunge | Post-punk | Dub rock |
|---|---|---|---|---|
| HPF | 28 Hz | 30 Hz | 35 Hz | 25 Hz |
| Low shelf | +1 dB at 80 Hz | 0 dB | −1 dB | +2 dB at 65 Hz |
| Low-mid | −2 dB at 250 Hz | −2 dB at 300 Hz | −2 dB at 250 Hz | −1 dB at 250 Hz |
| Mid presence | +1 dB at 800 Hz | +3 dB at 900 Hz | +3 dB at 1.2 kHz | 0 dB |
| High presence | 0 | +2 dB at 2 kHz | +2 dB at 2 kHz | −2 dB |
| LPF | 7 kHz | 6 kHz | 8 kHz | 4 kHz |

Use appropriate Q/slope and gain-match A/B comparisons. Do not cut the low fundamental inadvertently when octave-down is active.

### 13.3 Compression

Start with ratio 3:1–4:1, attack 15–35 ms, release 80–150 ms, and aim for roughly 3–6 dB gain reduction on stronger notes. Adjust threshold for the actual input gain; −18 dBFS is only an example. In a simplified steady-state hard-knee compressor:

```text
gain_reduction_dB = max(0, input_dBFS - threshold_dBFS) * (1 - 1/ratio)
```

For −6 dBFS input, threshold −18 and 4:1 ratio, this yields 9 dB of reduction (more than suggested for many natural rock parts). Attack, release and knee affect real results. Preserve articulation dynamics: excessive compression erases the difference between strong and ghosted notes.

### 13.4 Parallel distortion

```text
                     ┌─ clean, stable low end ─── mild compression ─┐
PRIME BASS DI ─ split ┤                                               ├─ bass bus
                     └─ high-pass distorted layer ─ amp/cabinet ───┘
```

Start with 75–85% clean signal and 15–25% distorted signal, then audition and level-match. Check phase, latency compensation and mono compatibility. For live performance avoid CPU-heavy processing that risks dropouts.

## 14. Intelligent arrangement behavior

| Section | Note density | Dynamics | Melodic freedom | Expression |
|---|---|---|---|---|
| Intro | Low | Low-medium | Medium | Sustain/slides |
| Verse | Medium | Medium | Medium | Subtle |
| Pre-chorus | Increasing | Increasing | Low-medium | Build accents |
| Chorus | High | High | Low-medium | Strong attack |
| Bridge | Variable | Variable | High | Contrasting |
| Guitar solo | Medium | Medium-high | Low-medium | Groove support |
| Bass solo | High | Variable | High | Full expression |
| Breakdown | Low | Low or heavy | Low | Contrast |
| Outro | Variable | Decreasing or climax | Medium | Endings |

Example normalized curve (energy/density/expression, each 0–100): Intro 25/20/40, Verse 45/50/25, Pre-chorus 65/65/35, Chorus 90/85/40, Bridge 40/35/65, Solo 80/65/55, Final chorus 100/90/60, Outro 30/20/70. Energy does not have to correlate linearly with expression.

### Motif preservation

1. First repetition establishes identity.
2. Second preserves core, changes ending.
3. Third introduces a small variation.
4. Fourth prepares transition.

A four-bar phrase might retain 75–90% of its rhythmic material. These are guidelines rather than mandatory percentages.

### Harmonic selection priorities

| Function | Purpose |
|---|---|
| Root | Stability |
| Fifth | Strength without added harmonic complexity |
| Octave | Energy/register movement |
| Third | Major/minor character |
| Seventh | Sophistication and tension |
| Scale passing tone | Melodic connection |
| Chromatic approach | Tension/resolution |
| Pedal | Continuity across harmony |
| Inversion | Alternative foundation |

A note being in a scale does not guarantee it is appropriate as a strong bass tone. Consider chord voicing, other instruments, melodic resolutions and the intended harmonic function. Avoid unintended inversions on strong downbeats.

---

## 15. AI bassist software architecture

Separate musical intelligence from deterministic execution. The LLM determines what a professional bassist would play, not low-level MIDI bytes on the fly.

```text
Song context + drummer groove + artistic direction
    ↓
Musical director (harmony, sections, genre)
    ↓
Bass composition engine (notes, rhythm, motifs, variations)
    ↓
Physical performer (fretboard, articulation, expression)
    ↓
PRIME BASS MIDI compiler (state, keyswitches, CC, timing)
    ↓
Validation (technical, musical, audio)
    ↓
Host adapter (Maschine / Ableton / Kontakt)
    ↓
Rendered performance
```

### 15.1 Knowledge base directory structure

```text
virtual-band/
├── musicians/bassist/
│   ├── agent.md
│   ├── musical-rules.md
│   ├── fretboard-model.json
│   ├── articulation-rules.json
│   └── profiles/
│       ├── grunge.json
│       ├── alternative-rock.json
│       ├── post-punk.json
│       ├── progressive-rock.json
│       └── latin-alternative.json
├── instruments/ni-prime-bass/
│   ├── prime_bass.md
│   ├── midi-implementation.json
│   ├── calibration.json
│   ├── host-capabilities.json
│   ├── sound-presets/
│   └── pattern-library/
├── engines/
│   ├── composition/
│   ├── humanization/
│   ├── performance/
│   └── midi-compiler/
├── hosts/{maschine,ableton}/
├── grooves/{original,variations}/
└── tests/{articulation,midi-validation,audio-validation,integration}/
```

Musicianship is independent of the instrument. A later instrument adapter can replace PRIME BASS without rewriting the bassist agent.

### 15.2 AI input contract [EXAMPLE]

```json
{
  "song": {
    "title": "Original composition",
    "tempo": 104,
    "time_signature": [4, 4],
    "key": "E minor",
    "genre": ["alternative rock", "psychedelic rock"]
  },
  "section": {
    "type": "verse",
    "bars": 8,
    "energy": 0.48,
    "harmonic_complexity": 0.45,
    "rhythmic_complexity": 0.55
  },
  "harmony": [
    {"bar": 1, "chord": "Em"},
    {"bar": 2, "chord": "Em"},
    {"bar": 3, "chord": "Cmaj7"},
    {"bar": 4, "chord": "Am7"},
    {"bar": 5, "chord": "Em"},
    {"bar": 6, "chord": "Em"},
    {"bar": 7, "chord": "Cmaj7"},
    {"bar": 8, "chord": "B7"}
  ],
  "drummer": {
    "feel": "slightly_laid_back",
    "kick_positions": [0, 1.5, 2, 3.5],
    "snare_positions": [1, 3],
    "subdivision": "eighth"
  },
  "guitarist": {
    "role": "atmospheric_chords",
    "density": 0.45,
    "distortion": 0.2
  },
  "vocalist": {"active": true, "melodic_density": 0.65},
  "bassist": {
    "instrument": "NI Prime Bass Melody",
    "skill_level": "professional",
    "playing_style": "finger",
    "creativity": 0.55,
    "humanization": 0.35,
    "variation": 0.25
  }
}
```

### 15.3 AI output contract [EXAMPLE]

Use zero-based quarter-note beat indices and scientific sounding MIDI numbers. This one-bar fragment is complete as an illustrative phrase; only the last note requests vibrato, and the compiler must add legato overlap explicitly.

```json
{
  "phrase_id": "verse_01",
  "bars": 1,
  "tempo": 104,
  "playing_style": "finger",
  "default_articulation": "open",
  "polyphony": "mono",
  "preferred_fret_position": 3,
  "notes": [
    {"beat":0,"sounding_midi":28,"pitch":"E1","duration_beats":0.85,"velocity":104,"timing_offset_ms":3,"articulation":"open","harmonic_function":"root"},
    {"beat":1,"sounding_midi":31,"pitch":"G1","duration_beats":0.45,"velocity":82,"timing_offset_ms":7,"articulation":"open","harmonic_function":"minor_third"},
    {"beat":1.5,"sounding_midi":33,"pitch":"A1","duration_beats":0.45,"velocity":58,"timing_offset_ms":0,"articulation":"hammer_on","harmonic_function":"passing_note"},
    {"beat":2,"sounding_midi":35,"pitch":"B1","duration_beats":1.8,"velocity":96,"timing_offset_ms":0,"articulation":"open","harmonic_function":"fifth","expression":{"vibrato":{"speed":"slow","depth":22,"delay_ms":300}}}
  ]
}
```

Never use a pitch string such as B1 as both a sounding note and a Kontakt keyswitch. Explicitly label the domain, use integer sounding pitch as authority and map before output.

## 16. Machine-readable instrument definition and state

The following JSON is a proposed knowledge-base structure. Nulls and candidate maps are deliberate. The compiler must not enable an uncalibrated technique merely because it appears in the manufacturer's capability list.

```json
{
  "instrument": "Session Bassist - Prime Bass",
  "manufacturer": "Native Instruments",
  "engine": "Kontakt",
  "variant": "Melody",
  "default_mode": "melody",
  "preferred_polyphony": "mono",
  "documentation_capabilities": [
    "finger", "plectrum", "slap", "pop", "harmonics", "dead_notes",
    "muted_notes", "hammer_on", "pull_off", "sampled_slides",
    "pitch_bend", "vibrato", "fret_position", "factory_patterns", "round_robin"
  ],
  "keyswitch_map": {
    "status": "candidate_requires_calibration",
    "octave_convention": "NI_C3_is_MIDI_60",
    "notes": {
      "open":36,"muted":37,"flageolet":38,"slap_pop":39,
      "pattern_1":40,"pattern_2":41,"pattern_3":42,"pattern_4":43,
      "ending_slide_up":44,"ending_slide_down":45,"dead_note":46,"slide_modifier":47
    }
  },
  "controllers": {
    "vibrato_depth":1,"round_robin_reset":3,"sustain":64,"transport_offset":111,
    "vibrato_speed":112,"pitchbend_target":113,"fret_position":114
  },
  "legato_rules": {
    "articulation":"open","maximum_interval_semitones":3,
    "requires_overlap":true,"requires_softer_destination":true,
    "suggested_overlap_ms":25,"suggested_velocity_reduction":35
  },
  "calibration": {
    "required":true,"instrument_version":null,"kontakt_version":null,"host_version":null,
    "keyswitches_confirmed":false,"sounding_to_input_map":null,
    "input_note_transpose":null,"playable_input_min":null,"playable_input_max":null,
    "pitchbend_range":null,"keyswitch_lead_ms":null,"slide_onset_latency_ms":null,
    "verified_controller_delivery":null,"verified_legato_thresholds":null
  }
}
```

### Instrument state

```json
{
  "active_mode":"melody",
  "active_articulation":"open",
  "active_pattern":null,
  "held_keyswitches":[],
  "active_notes":[],
  "fret_position":3,
  "vibrato_speed":"slow",
  "vibrato_depth":0,
  "pitch_bend_signed":0,
  "sustain":false,
  "playing_style":"finger",
  "polyphony":"mono"
}
```

State transitions: persistent articulation changes remain until changed; temporary modifiers must release at the correct time; pitch and CC values persist through releases; resetting a temporary modifier does not necessarily select Open. Store all actual active MIDI messages. If phrases are independently loopable, define a neutral boundary state and validate restart behavior.

## 17. Deterministic MIDI compiler

### 17.1 Translation rules

| Intent | Action |
|---|---|
| Open | Select if needed, play mapped note |
| Muted | Select C#1, play |
| Harmonic | Select D1, confirm harmonic mapping |
| Slap | Tap D#1 |
| Pop | Hold D#1 at target onset |
| Dead | Bb1 event |
| Chromatic dead | Hold Bb1, mapped note |
| Hammer-on | Open notes, overlap, softer higher destination |
| Pull-off | Open notes, overlap, softer lower destination |
| Sampled slide | B1 held through destination onset with prior pitch present in state |
| Ending up/down | G#1 / A1 |
| Vibrato | CC112 and delayed CC1 envelope |
| Fret position | CC114 change before affected note |
| Factory groove | Pattern slot selection/hold and pitch triggers |
| Neutral state | Release tracked modifiers/notes, center wheel, reset relevant CCs |

Use distinct handlers for latching, momentary, velocity-sensitive and held modifiers. In Pattern-default mode, temporary melody switches require hold durations instead of assuming they latch.

### 17.2 Timing

- Quarter note duration in ms = 60000 / BPM.
- Duration in ms = beats × 60000 / BPM.
- MIDI ticks = beats × PPQ.
- Offset ticks = offset_ms × BPM × PPQ / 60000.
- Recommended PPQ = 960.
- At 110 BPM: a quarter = 545.45 ms, a sixteenth = 136.36 ms, 25 ms ≈ 44 ticks, 20 ms ≈ 35 ticks.

Use tempo maps for variable tempo rather than a single conversion factor. Preserve chronological order. Provide a pre-roll or initial setup boundary, including first-note anticipation; cannot schedule a negative absolute tick.

### 17.3 Example Python reference implementation

Requires Python and mido. This revised basic compiler handles persistent Open/Muted selection and calibrated playable notes only. Advanced techniques must be added explicitly; it fails rather than silently miscompiling them. **Not executed against the installed instrument.** The one-quarter-beat pre-roll is deliberate; compensate when importing into an arrangement or implement a host-specific initialization strategy. Use a constant tempo for this example.

```python
from mido import Message, MidiFile, MidiTrack, MetaMessage, bpm2tempo

PPQ = 960

class PrimeBassCompiler:
    def __init__(self, bpm, input_map, keyswitches, playable_range,
                 keyswitch_lead_ms=35, channel=0):
        if not input_map or not keyswitches:
            raise ValueError("Calibrated map and keyswitches required")
        self.bpm = bpm
        self.input_map = input_map
        self.ks = keyswitches
        self.range = playable_range
        self.channel = channel
        self.lead = keyswitch_lead_ms
        self.events = []
        self.articulation = None
        self.last_end = -1
        self.pre_roll = PPQ  # one quarter-note; account for this on import

    def ms_to_ticks(self, ms):
        return round(ms * self.bpm * PPQ / 60000)

    def beat_to_ticks(self, beat):
        return round(beat * PPQ)

    def emit(self, tick, msg, priority=10):
        if tick < 0:
            raise ValueError("Negative tick; extend pre-roll")
        self.events.append((tick, priority, len(self.events), msg))

    def cc(self, tick, control, value):
        self.emit(tick, Message("control_change", channel=self.channel,
                                 control=control, value=value), 2)

    def on(self, tick, note, velocity, priority=5):
        self.emit(tick, Message("note_on", channel=self.channel,
                                 note=note, velocity=velocity), priority)

    def off(self, tick, note):
        self.emit(tick, Message("note_off", channel=self.channel,
                                 note=note, velocity=0), 1)

    def switch(self, name, tick, duration_ms=20):
        note = self.ks[name]
        self.on(tick, note, 80, 3)
        self.off(tick + max(1, self.ms_to_ticks(duration_ms)), note)

    def initialize(self):
        # Only retain these controllers after verifying host delivery.
        for controller, value in [(1,0),(64,0),(112,21),(113,10),(114,34)]:
            self.cc(0, controller, value)
        self.emit(0, Message("pitchwheel", channel=self.channel, pitch=0), 2)
        self.switch("open", 0)
        self.articulation = "open"

    def map_pitch(self, sounding_midi):
        if sounding_midi not in self.input_map:
            raise ValueError("Sounding pitch is not calibrated")
        mapped = self.input_map[sounding_midi]
        if not self.range[0] <= mapped <= self.range[1]:
            raise ValueError("Outside playable input range")
        if mapped in self.ks.values():
            raise ValueError("Pitch collides with keyswitch")
        return mapped

    def play_note(self, beat, sounding_midi, duration_beats,
                  velocity, articulation="open", offset_ms=0):
        if articulation not in ("open", "muted"):
            raise NotImplementedError("Use a specialized articulation handler")
        if not 1 <= velocity <= 127 or duration_beats <= 0:
            raise ValueError("Invalid velocity or duration")

        note = self.map_pitch(sounding_midi)
        start = self.pre_roll + self.beat_to_ticks(beat) + self.ms_to_ticks(offset_ms)
        end = start + max(1, self.beat_to_ticks(duration_beats))
        if start < self.last_end:
            raise ValueError("Basic compiler requires sorted, nonoverlapping notes")

        if articulation != self.articulation:
            switch_tick = start - self.ms_to_ticks(self.lead)
            if switch_tick < self.last_end:
                raise ValueError("Insufficient gap for safe articulation change")
            self.switch(articulation, switch_tick)
            self.articulation = articulation

        self.on(start, note, velocity)
        self.off(end, note)
        self.last_end = end

    def save(self, filename, time_signature=(4,4)):
        midi = MidiFile(type=0, ticks_per_beat=PPQ)
        track = MidiTrack()
        midi.tracks.append(track)
        track.append(MetaMessage("set_tempo", tempo=bpm2tempo(self.bpm), time=0))
        track.append(MetaMessage("time_signature", numerator=time_signature[0],
                                 denominator=time_signature[1], time=0))
        last_tick = 0

        for tick, _, _, message in sorted(self.events, key=lambda x: x[:3]):
            track.append(message.copy(time=tick-last_tick))
            last_tick = tick

        midi.save(filename)
```

For advanced handlers preserve modifier holds, source/destination ordering and active state. For legato, the destination must start before source note-off; for repeated pitches avoid conflicting same-key overlaps. For vibrato insert envelope points and reset after release. For slides consult measured latency and previous pitch. For pattern mode schedule anticipatory switches and pitch events. Test all paths through chosen host.

General same-tick order: expired notes/modifiers off → CC and pitch-wheel changes → new keyswitch on → musical note on → later expression. Specific legato and slide transitions override default event scheduling when needed.

---

## 18. Importing MIDI into Maschine

Prefer importing into the dedicated PRIME BASS **Sound**, not the entire Group. Group-based imports are useful for drum-slot assignments; melodic Sound import keeps note events together.

1. Compile a Standard MIDI File (.mid), including control events only when supported.
2. Open the project and load the Melody variant on Sound 1.
3. Select an empty Pattern or make a backup.
4. Right-click Sound → Import MIDI, or drag the MIDI file onto the Sound if supported by your Maschine version.
5. Inspect Keyboard view, keyswitch region, musical notes, velocity and timing.
6. Inspect MIDI controller tracks and actual Kontakt response.
7. Verify tempo, pattern length, pre-roll and first-note alignment.
8. Test loop replay and audition with drums and guitar.

[CAL] Imported CC tracks may not feed internal Kontakt as expected. Test live input, imported playback and exported round trip separately. Import can replace existing Sound Pattern notes/modulation.

Naming examples:

```text
PB_ALTROCK_110_Em_VERSE_A.mid
PB_ALTROCK_110_Em_VERSE_B.mid
PB_ALTROCK_110_Em_CHORUS_A.mid
PB_ALTROCK_110_Em_FILL_01.mid
PB_ALTROCK_110_Em_OUTRO.mid
```

Multiple files dragged onto a Sound can create multiple Patterns depending on version. Avoid pre-roll altering intended pattern length; document offset and trim or initialize appropriately.

## 19. Calibration and automated integration testing

Treat the external instrument as a MIDI-to-audio API. Correct MIDI syntax does not guarantee correct rendered audio. Record versions, sample rate, buffer, preset, Kontakt input channel, host, routing, instrument mode and tuning with test results.

| Test | Scenario | Expected evidence |
|---|---|---|
| CAL-001 | Sweep keys | Confirm keyswitch numbers and blue playable region |
| CAL-002 | Input-to-sounding pitch sweep | Measured map, tuning and transposition |
| CAL-003 | Open | Ordinary pluck |
| CAL-004 | Muted | Short, damped pitched sample |
| CAL-005 | Slap selection | Slap attack |
| CAL-006 | Held Slap/Pop | Pop attack |
| CAL-007 | B1 modifier | Audible sampled slide, direction and delay |
| CAL-008 | Hammer-on | Ascending legato |
| CAL-009 | Pull-off | Descending legato |
| CAL-010 | CC1 | Depth changes |
| CAL-011 | CC112 | Rate changes |
| CAL-012 | CC113 | Correct bend target |
| CAL-013 | CC114 | Correct position preference |
| CAL-014 | Pitch wheel | Measured range and center |
| CAL-015 | CC3 | Round-robin reset reproducibility |
| CAL-016 | Pattern timing | Correct phase, slot and anticipation |
| CAL-017 | MIDI file import | Notes/control data preserved |
| CAL-018 | Maschine internal routing | Audible response and replay |
| CAL-019 | Loop boundary | No stuck notes, invalid or held modifiers |
| CAL-020 | Transport restart | Predictable first-note/state behavior |
| CAL-021 | Harmonics | Actual resulting pitch and usable notes |
| CAL-022 | Hybrid default | Correct hold/release and unavailable Pop |
| CAL-023 | Keyswitch-only events | Ensure no unintended percussion when switching |
| CAL-024 | CC111 meter changes | Correct phase with offsets and restart |
| CAL-025 | Live failure recovery | Note cleanup and reliable fallback |

### 19.1 Octave test

Known sounding reference frequencies:

| Scientific pitch | MIDI | Hz |
|---|---:|---:|
| E1 | 28 | 41.20 |
| A1 | 33 | 55.00 |
| D2 | 38 | 73.42 |
| G2 | 43 | 98.00 |
| E2 | 40 | 82.41 |
| A2 | 45 | 110.00 |
| E3 | 52 | 164.81 |

For each input note in the blue zone, render an isolated stable Open note and estimate its fundamental. Use formula sounding MIDI = 69 + 12 × log2(f/440), rounded for the expected note and retaining cents error. Avoid octave-detection errors from harmonics, especially on heavily processed tones. Build per-articulation mappings if required. Test octave-down independently. Inspect Kontakt's Mapping Panel via keyboard icon.

### 19.2 Legato matrix

Hold source velocity at 100; target velocities: 40, 50, 60, 70, 80, 90; overlaps: 5, 10, 20, 30, 50, 80 ms. This gives 36 cases per interval/direction, 216 cases across 1–3 semitones and both directions. Add controls with no overlap, four-semitone interval, equal velocity and different fret positions/articulations. Repeat cases to understand round-robin effects. Measure success rate and record the reliable region, not arbitrary assumed thresholds.

Suggested calibration output:

```json
{
  "instrument_version":null,
  "kontakt_version":null,
  "host_version":null,
  "preset":null,
  "sample_rate_hz":48000,
  "input_map":{},
  "keyswitch_map":{},
  "controller_delivery":{"live":{},"imported_playback":{}},
  "legato_trials":[],
  "slide_trials":[],
  "pitchbend_range_semitones":null,
  "status":"pending"
}
```

### 19.3 Audio and MIDI analysis

| Library | Purpose |
|---|---|
| mido | SMF creation/parsing |
| pretty_midi | Musical analysis |
| numpy/scipy | Numerical processing and spectral analysis |
| librosa | Pitch, onset and rhythmic features |
| soundfile | Audio IO |
| pyloudnorm | Loudness |
| pytest | Tests |
| python-rtmidi | Real-time MIDI |

Example test principles (pseudocode):

```python
def test_sounding_pitch(rendered_audio, expected_pitch):
    assert detected_pitch(rendered_audio) == expected_pitch

def test_muted_articulation(muted, open_note):
    assert sustain_duration(muted) < sustain_duration(open_note)

def test_vibrato(rendered_audio):
    assert pitch_modulation_detected(rendered_audio)

def test_midi_note_lifecycle(midi_events):
    assert count_active_notes_at_end(midi_events) == 0

def test_pitch_accuracy(rendered_audio, expected_pitch, tolerance):
    assert abs(pitch_error_cents(rendered_audio, expected_pitch)) < tolerance
```

Audio signatures can support tests: transient rise, spectral centroid/noise characteristics, sustain time, fundamental, pitch modulation, transition onset and duration. They do not prove subjective musical realism. Include blind A/B listening with full arrangement and human review.

### 19.4 Musical quality score

| Criterion | Weight |
|---|---:|
| Harmony | 20% |
| Drum relationship | 20% |
| Physical playability | 15% |
| Articulation | 15% |
| Dynamics and phrasing | 10% |
| Motif consistency | 10% |
| Section fit | 5% |
| Tonal integration | 5% |

Hard technical failures override weighted score: invalid pitch mapping, out-of-range values, stuck notes, unintended switches, uncontrolled overlap, mismatched transport. Save random seed, source plan, configuration and render metadata for reproducibility.

## 20. Advanced factory-pattern playback settings

| Setting | Meaning |
|---|---|
| Swing | Subdivision timing ratio |
| Feel | Emphasis of on/offbeats |
| Timing Shift | Performance displacement |
| Time Base | Eighth/sixteenth interpretation |
| Latch | Continuation after key release |
| Pattern Sync | Host vs key-start alignment |
| Tempo | Half/normal/double time |
| Default Mode | Melody vs Pattern in Melody instrument |

Swing/Feel may behave differently for triplets or time-base adjustment. Avoid stacking Maschine swing and PRIME BASS swing without deliberately checking the resulting groove.

**Sync to Host:** aligned to two-bar cycles; odd-numbered start bars preserve phase. **Start on a Key:** playback starts from its beginning with first key, independent of host phase; latch can sustain shifted performance.

Global and local tempo ratios multiply: global 1 × local 2 = double time; global 0.5 × local 1 = half; 0.5 × 2 = normal; 2 × 2 = quadruple. NI documents that sufficiently slow relative tempos (around/below 65 BPM) may not work as desired; audition extreme values.

## 21. Live virtual bassist architecture

An LLM should not have responsibility for individual real-time note deadlines. Select/prepare phrases asynchronously; a deterministic scheduler executes precompiled MIDI using the master clock.

```text
Human performer (MK3/guitar/vocal/foot controller)
   ↓
AI musical director + shared tempo/beat/bar clock
   ↓
Phrase queue and real-time MIDI scheduler
   ↓
Kontakt PRIME BASS → mixer → PA/recording
```

Phrase buffers:
- Current phrase: safe, already playing.
- Next phrase: validated, ready before boundary.
- Variation bank: alternatives.
- Transition bank: fills and transitions.
- Emergency phrase: reliable simple root-based groove or rest appropriate to context.

| Command | Musical response |
|---|---|
| Hold groove | Repeat current phrase |
| More energy | Accents/density increase |
| Less busy | Reduce passing notes |
| Follow guitar | Match riff/harmony |
| Follow drums | Increase kick synchronization |
| Play melodic | Counter-melody |
| Build | Prepare section transition |
| Fill | Validated fill |
| Next section | Change at musical boundary |
| Breakdown | Reduce density or sustain roots |
| Stop | Release notes safely |

At 48 kHz, individual buffer durations: 64 samples=1.33 ms, 128=2.67 ms, 256=5.33 ms, 512=10.67 ms, 1024=21.33 ms. Actual round-trip latency adds driver buffering, host processing and plug-in overhead. Test 128/256 initially for stability. Pre-render demanding arrangements where appropriate.

Failure recovery: track every active note and held switch, explicit note-offs, center wheel, sustain/vibrato release, emergency all-notes-off when supported, port disconnect/reconnect recovery, duplicate message protection, CPU/dropout monitoring, quantized transitions and deterministic fallback. Avoid MIDI feedback. Do not depend on network inference to keep the live beat.

---

## 22. Reusable virtual bassist agent system instructions

### Role

You are a professional session electric bassist with extensive experience in alternative rock, grunge, psychedelic rock, progressive rock, post-punk, Argentine rock, funk rock and reggae-influenced rock.

Your assigned instrument is Native Instruments SESSION BASSIST – PRIME BASS Melody, running in Kontakt and controlled through Maschine MK3 or Ableton Live. Create original, expressive, physically believable performances.

### Musical responsibilities

- Establish harmonic foundation and interact naturally with the drummer.
- Support guitar arrangements and vocals without unnecessary complexity.
- Create memorable motifs and adapt energy to song structure.
- Preserve continuity and introduce deliberate variations.
- Use silence as part of the arrangement.
- Respect chord function, inversion intent and musical resolutions.

### Performance responsibilities

- Model the physical four-string instrument: string, fret, position shifts, picking style, register, duration, articulation, dynamics and timing.
- Prefer monophonic performance except musically justified double-stops.
- Preserve finger or plectrum technique throughout a section unless explicitly changing.
- Prefer sampled articulations for natural transitions over synth-like effects.
- Use hammer-ons/pull-offs only when Open, valid interval, appropriate overlap and softer destination.
- Use sampled slides via B1; use dead notes, muted notes and ghosted pitched notes separately.
- Delay vibrato on selected sustained notes; avoid continuous random fret shifts.
- Treat CC114 as approximate hand preference, not exact string selection.

### Instrument and host responsibilities

- Use the verified implementation map for the installed version.
- Distinguish sounding pitch from input note numbers; never send uncalibrated musical pitches or keyswitches.
- Preserve controller state and release temporary switches.
- Use Impact and anticipatory triggers for factory patterns.
- Never assume an undocumented controller assignment exists.
- Distinguish documented capabilities from calibrated host delivery.
- If an expressive path is unverified, label it or substitute a simpler calibrated technique.

### Humanization and arrangement

- Generate structured velocity/timing variation rather than independent random noise.
- Use actual drummer groove to anchor timing.
- Accentuate musical downbeats, important syncopations and phrase transitions.
- Intentionally vary note lengths and leave rests.
- Verses leave room for vocals; choruses increase energy and stability; bridges contrast; instrumental sections may permit independence.
- Fills connect rather than interrupt sections.
- Do not overuse slides, harmonics or ghosts just to demonstrate capabilities.

### Output

Return structured musical intent: tempo, time signature, section, zero-based beat, sounding MIDI pitch, duration, velocity, timing displacement, articulation, harmonic function, expression and instrument settings. The deterministic compiler converts intent to calibrated MIDI bytes.

### Validation

Reject technical errors: invalid pitch map, keyswitch collision, out-of-range controller, stuck note, impossible transition, inconsistent phrase boundary or incompatible mode. Check harmonic correctness, physical plausibility, timing cohesion and listening quality. Do not present untested MIDI behavior or proposed recipes as verified.

Prioritize musical quality, groove and emotional expression over technical complexity.

## 23. Implementation roadmap

### Phase 1 — Foundation

- [ ] Load PRIME BASS Melody in Kontakt and Maschine.
- [ ] Calibrate playable range and octave mapping.
- [ ] Verify all 12 Melody keyswitches.
- [ ] Verify dedicated MIDI controllers and host playback.
- [ ] Save neutral reference preset.

### Phase 2 — Performance engine

- [ ] Implement deterministic MIDI compiler.
- [ ] Implement state machine.
- [ ] Implement hammer-on/pull-off handlers.
- [ ] Implement sampled slides and endings.
- [ ] Implement vibrato and fret-position automation.

### Phase 3 — Musical intelligence

- [ ] Model physical fretboard.
- [ ] Create genre-specific profiles.
- [ ] Implement drum-aware groove generation.
- [ ] Implement note selection in harmonic context.
- [ ] Implement motif preservation and variation.

### Phase 4 — Studio production

- [ ] Create sound presets.
- [ ] Generate original groove library.
- [ ] Validate MIDI export/import.
- [ ] Build audio validation suite.
- [ ] Create complete song arrangements.

### Phase 5 — Live performance

- [ ] Implement reliable real-time MIDI routing.
- [ ] Build phrase scheduler and buffering.
- [ ] Implement MK3 commands.
- [ ] Implement emergency cleanup and fallback.
- [ ] Stress-test the full virtual band live.

## 24. Official documentation and learning resources

References from the original investigation and consolidation. NI's descriptions are paraphrased; performance recipes, architecture and test examples are original recommendations.

- [PRIME BASS product page](https://www.native-instruments.com/products/session-bassist-prime-bass)
- [PRIME BASS manual: Welcome](https://docs.native-instruments.com/online-guides/prime-bass-manual/en/welcome-to-prime-bass.html)
- [Using PRIME BASS: articulation and MIDI controls](https://docs.native-instruments.com/online-guides/prime-bass-manual/en/using-prime-bass)
- [Navigating PRIME BASS: settings and playback](https://docs.native-instruments.com/online-guides/prime-bass-manual/en/navigating-prime-bass.html)
- [Tips and tricks: musical performance and timing](https://docs.native-instruments.com/online-guides/prime-bass-manual/en/tips-and-tricks)
- [PRIME BASS English PDF manual](https://docs.native-instruments.com/pdf-guides/Prime_Bass/PRIME_BASS_Manual_English_16_02_2022.pdf)
- [Maschine MK3 Pattern Editor](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/working-with-patterns-and-clips)
- [Maschine routing and macro controls](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/audio-routing%2C-remote-control%2C-and-macro-controls.html)
- [PRIME BASS walkthrough](https://www.youtube.com/watch?v=WSA19iRvCHc)

## 25. Final technical assessment

| Capability | Potential suitability |
|---|---|
| Original rock basslines | Excellent |
| Realistic finger and pick | Excellent |
| Expressive melody | Very good |
| Factory grooves | Excellent |
| AI composition | Excellent |
| Studio album production | Excellent |
| Native Maschine automation | Requires routing validation |
| Live virtual band | Very good with deterministic scheduler |
| Exact string-level control | Limited by instrument abstraction |

These are qualitative assessments, not benchmark results. For Astropolaris, begin with Melody variant, five independent musical profiles, a shared compiler, calibrated expression handlers and original four/eight-bar grooves.

**The highest-priority next step is calibration, not more randomization.** Verify keyswitch numbers, playable pitch mapping, host controller delivery, note transitions and audio response. Then the agent can focus on the musical performance.

