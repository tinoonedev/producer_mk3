# Abbey Road 70s Drummer — Human and AI Production Reference

## 1. Purpose and architecture
A technical and musical knowledge base for Astropolaris: original acoustic drum performances in Maschine MK3, Kontakt and optionally Ableton Live. Separate musical planning from deterministic MIDI scheduling. The Open Ludwig Vistalite kit is the suggested rock default; the Tight Premier kit is useful for dry post-punk, funk and reggae. Both offer sampled dynamics, alternate strokes, microphone mixing and internal grooves. Do not assume identical extended mappings.

## 2. Evidence and calibration policy
This consolidates the preceding discussion. MIDI assignments below are candidate mappings transcribed from that discussion, not independently reverified in this export. The earlier tom table was internally inconsistent; ambiguous assignments must be tested before production. Factory mapping, custom mapping, Kontakt version and host routing can change behavior. Never infer an articulation from a note name alone. Use absolute MIDI numbers (36 = C1 in NI notation, C2 in some hosts). Velocity does not select a rimshot automatically. CC1 is not an established snare-roll controller. Snare bleed concerns sympathetic wire vibration, not simply room microphone leakage. Do not assume NKS macro order, round-robin counts or CC import support.

## 3. Candidate MIDI map
| Family | Articulation | MIDI | Scope |
|---|---|---:|---|
| Kick | Dampened | 36 | Both |
| Kick | Open | 60 | Both |
| Kick | Half open | 82 | Open |
| Snare | Center alternating | 38 | Both |
| Snare | Center left/right | 81/83 | Both |
| Snare | Halfway alternating | 40 | Both |
| Snare | Halfway left/right | 84/86 | Both |
| Snare | Rimshot | 39 | Both |
| Snare | Sidestick | 37 | Both |
| Snare | Flam | 62 | Both |
| Snare | Roll | 63 | Both |
| Snare | Wires off | 64 | Both |
| Snare | Rim only | 61 | Both |
| Snare | Towel | 101 | Tight |
| Hat | Tight tip alternating | 66 | Both |
| Hat | Tight tip left/right | 85/87 | Both |
| Hat | Closed tip alternating | 42 | Both |
| Hat | Closed tip left/right | 90/92 | Both |
| Hat | Closed shank alternating | 68 | Both |
| Hat | Closed shank left/right | 94/97 | Both |
| Hat | Closed/open pedal | 44/70 | Both |
| Hat | Quarter/half/three-quarter open | 76/77/78 | Both |
| Hat | Loose/full open | 79/80 | Both |
| Hat | Full open alias | 46 | Both |
| Hat | CC variable | 100 | Both |
| Tom | High/middle/low main candidates | 47/45/43 | Verify both |
| Crash 1 | Edge/tip/bell/choke | 49/48/50/22 | Both |
| Crash 2 | Edge/tip/bell | 55/54/56 | Both |
| Crash 2 | Choke | 23 Open; 24 Tight | Verify |
| Ride | Edge/tip/bell | 52/51/53 | Both |
| Ride | Choke | 24 Open; 23 Tight | Verify |
| Sizzle ride | Edge/tip/bell/choke | 57/58/59/25 | Open |
| Pang | Edge candidates/tip/choke | 57 or 59/58/25 | Tight; verify |
| Percussion | Tambourine tap/shake | 31/32 | Both |
| Percussion | Solo/group clap | 33/34 | Both |
| Percussion | Stick hit | 35 | Both |
| Percussion | High cowbell open/muted | 29/30 | Open |
| Percussion | Low cowbell open/muted | 27/28 | Open |
| Percussion | Shaker | 26 | Open |
| Percussion | High/mid/low rototom | 30/29/28 | Tight |

### Ambiguous extended tom data from earlier discussion
Do not enable these automatically: high right 98, left 47, alternating 71, rim 75; middle right 96, left 95, alternating 45, rimshot 69, rim only 74; low right 89/93, left 88/91, alternating 41/43, rimshot 65/67, rim only 72/73; Tight towel high/mid/low 107/105/103. Earlier text also identified 47 as high alternating, so this needs direct verification. Three primary toms, not four. Open kit sizes reported as 14/16/18 inches; Tight 13/14/16 inches.

## 4. Hi-hat expression
Candidate default variable trigger MIDI 100; CC4 or CC1 depending on configuration. Earlier research reported 0=open, 127=closed; verify direction and sample thresholds locally. Discrete notes are preferred for portable Maschine clips. Tip strokes are focused; shank strokes are broad accents. CC changes select openness at note-on; do not assume continuous morphing of existing samples. Initialize CC state, send CC before note-on, avoid conflicting controllers, reset at boundaries. Test whether pedal closure is automatic or needs note 44. A bark example: CC4=35, 5 ms later note 100 velocity 100, at 130 ms CC4=127, optional pedal note 44 at 135 ms if needed. Chokes require a ringing cymbal and a free hand. Never use 49 or 55 as choke notes.

## 5. Velocity and dynamics
All ranges are musical starting points, not sample thresholds.
| Instrument | Soft | Medium | Strong | Accent |
|---|---|---|---|---|
| Kick |35–55|65–85|95–112|118–125|
| Snare center |20–40|60–85|90–110|115–125|
| Snare halfway |15–35|45–70|80–95|100–115|
| Rimshot |45–65|75–95|105–118|120–127|
| Closed hat |25–45|50–70|75–95|100–115|
| Open hat |35–55|60–80|85–105|110–120|
| Toms |30–50|60–80|90–110|115–125|
| Ride tip |25–45|50–75|80–95|100–115|
| Ride bell |45–60|65–85|90–110|115–125|
| Crash |40–65|70–90|95–115|120–127|

Ghost notes generally 20–40 on halfway; backbeats 100–112 center; powerful rimshots 108–122. Example eighth-note hat contour: 89,58,79,53,92,62,82,74; alternate shank and tip, final quarter-open. Avoid uniform maximum velocity. Earlier research reported up to 34 layers; verify exact instrument specification before relying on counts.

## 6. Microtiming and humanisation
Positive offsets are late. Suggested profiles (ms):
| Style | Kick | Snare | Hat | Jitter |
|---|---:|---:|---:|---|
| Tight rock |0|3|0|2–4|
| Grunge |2|9|-3|4–7|
| Heavy alternative |0|5|-2|3–5|
| Progressive |0|2|0|1–4|
| Post-punk |0|2|-2|2–3|
| Funk |2|10|-3|3–5|
| Reggae |4|12|1|3–6|
| Psychedelic |3|8|2|4–8|
| Ballad |3|12|4|4–8|

`ticks = round(ms * BPM * PPQ / 60000)`; at 110 BPM and 960 PPQ, 8 ms ≈14 ticks. Timing = grid + phrase offset + pocket + shared accent offset + bounded individual jitter. Velocity = clamp(base + metric accent + energy + articulation adjustment + bounded variation,1,127). Use seeded randomness. Preserve coordinated kick/crash accents; do not independently scatter them. Avoid double humanisation in Kontakt and generator. Handle negative offsets at clip boundaries with preroll or explicit boundary policy.

## 7. Maschine MK3 setup
Create Group DRUMMER – ABBEY ROAD 70s; load Kontakt on Sound 1, select kit and default mapping, stop internal groove playback when external MIDI plays. Use Keyboard mode with chromatic pitches and octave navigation. Save a reusable group. Internal Grooves tab: audition patterns, choose appropriate variation/fill, drag MIDI to host pattern editor if supported; otherwise export MIDI to file and import into selected Sound. Confirm pattern length and note mapping. Internal groove playback and imported notes must not double-trigger.

Custom pad pages (not factory layouts):
| Pad | Page A | Page B (Open) |
|---:|---|---|
|1|Kick 36|Open kick 60|
|2|Snare 38|Pedal 44|
|3|Rimshot 39|Tambourine 31|
|4|Ghost 40|Cowbell 29|
|5|Hat tip 42|Tight hat 66|
|6|Shank 68|Quarter 76|
|7|Half 77|Three-quarter 78|
|8|Open 46|Variable 100|
|9|High tom 47|Snare L 81|
|10|Mid tom 45|Snare R 83|
|11|Low tom 43|Roll 63|
|12|Flam 62|Sidestick 37|
|13|Crash 49|Choke 22|
|14|Crash 55|Choke 23|
|15|Ride 51|Choke 24|
|16|Bell 53|Sizzle 57|

Use Controller Editor MIDI mode or verified host routing for arbitrary notes. Native Keyboard mode is a movable pitch range, not these custom banks. Routing Sounds 2–16 to Sound 1 is a candidate workflow, not guaranteed. Smart Strip CC1/4 requires supported mode and verified routing. Suggested knobs: kick, snare, hat, toms, overhead, room, compression, saturation. Verify actual NKS mappings. Avoid multiple Kontakt instances for individual hits if preserving choking and microphone relationships.

MIDI export: SMF type 0, 960 PPQ, configured channel (10 convention, zero-based 9), ordinary notes 30–80 ms subject to calibration, 1/2/4/8/16 bars. Test Maschine CC import; use discrete notes or Ableton for controller-heavy clips. Host tempo may override file tempo.

## 8. Physical model
Right hand normally hat/ride, left snare, right foot kick, left foot pedal. Hands can move; support left-handed/open-handed configurations. At most two independent hand strokes at once. Crash replaces hat where same limb is needed. Choke occupies hand. Recorded flam/roll reserve appropriate limbs for their duration. Double kick requires configured pedal. Kick+snare+hat, kick+two crashes, snare+ride+pedal are feasible; three independent hand strikes are not.

Suggested minimum intervals (heuristics): same hand 65–100 ms; adjacent tom 60–100; snare to nearby tom 60–100; distant crash 90–140; hat to far floor tom 100–160; choke gesture 100–180; single-foot kick 75–110. Validate after humanisation; reassign or simplify conflicts.

Rudiments: single RLRL; double RRLL; paradiddle RLRR LRLL; double paradiddle RLRLRR LRLRLL; six-stroke RLLRRL; flam grace+accent; drag two grace strokes+main. Explicit snare hand notes 83/81; use automatic alternation where exact sticking is not required.

## 9. Original groove library
Each array is a 16th-note grid, 0=rest, other numbers=velocity. Default kick 36, snare 38, hat 42; choose articulations by accent and section. Reggae uses sidestick 37; ghost velocities use 40; heavy backbeats may use 39.
```yaml
grunge:
  bpm: [90,130]
  hat: [88,0,57,0,81,0,55,0,91,0,62,0,84,0,75,0]
  kick: [110,0,0,0,0,0,94,0,106,0,98,0,0,0,0,0]
  snare: [0,0,0,0,114,0,0,0,0,0,0,34,119,0,0,0]
heavy_alternative:
  bpm: [85,125]
  hat: [98,0,76,0,96,0,74,0,102,0,79,0,95,0,82,0]
  kick: [115,0,98,0,0,0,0,105,114,0,0,0,0,0,105,0]
  snare: [0,0,0,0,119,0,0,0,0,0,0,0,123,0,0,0]
post_punk:
  bpm: [110,160]
  hat: [82,0,65,0,80,0,64,0,83,0,66,0,80,0,64,0]
  kick: [103,0,0,0,99,0,0,0,103,0,0,0,99,0,0,0]
  snare: [0,0,0,0,105,0,0,0,0,0,0,0,108,0,0,0]
funk_rock:
  bpm: [90,120]
  hat: [86,48,66,45,91,49,67,48,85,44,70,50,91,47,68,45]
  kick: [109,0,0,83,0,0,98,0,105,0,0,89,0,0,94,0]
  snare: [0,0,30,0,109,0,0,36,0,29,0,0,114,0,33,0]
reggae_rock:
  bpm: [65,100]
  hat: [66,0,83,0,63,0,85,0,65,0,84,0,62,0,88,0]
  kick: [0,0,0,0,0,0,0,0,107,0,0,0,0,0,0,0]
  snare: [0,0,0,0,0,0,0,0,96,0,0,0,0,0,0,0]
progressive_rock:
  bpm: [70,145]
  hat: [85,0,61,0,78,0,58,0,91,0,65,0,81,0,72,0]
  kick: [108,0,0,88,0,0,97,0,112,0,0,92,0,0,98,0]
  snare: [0,0,0,0,106,0,35,0,0,0,0,0,112,0,0,44]
```
Eight-bar phrase: establish, repeat, variation, small fill, return, repeat, build, transition. Maintain groove identity. Grunge: Open kit, center verse, rimshot chorus, closed-to-open hats, descending tom fills, laid-back backbeat. Post-punk: Tight kit, repetitive precision. Progressive: detailed fills and cymbal work. Psychedelic: space and dynamics. Funk/reggae: Tight kit, syncopation and ghost notes. These are original genre heuristics, not artist transcriptions.

## 10. Fills
Micro fill quarter beat; short one beat; medium two beats; full bar four beats; extended two bars; build 2–8 bars. Replace conflicting groove strokes rather than overlay. S=snare38 G=ghost40 R=rim39 H=high47 M=mid45 L=low43 K=kick36 C=crash49; dash=rest. Candidate two-beat patterns:
```
Classic     S S H H M M L L
Power       R - H - M L L K
Syncopated  S - H K - M L -
Ghost build G G S G S S R -
Floor tom   L - L K S - L L
Sparse      S - - - L - K -
Progressive S H K M S L K L
Stop time   R - K - C - - -
```
Velocity contours: crescendo [60,66,73,80,89,98,110,120]; descending [120,112,105,96,88,80,72,65]; alternating [110,62,101,58,115,65,108,70]; final accent [76,68,79,70,82,74,90,125]. Resolve into next section with kick/crash when appropriate. Select fill length based on upcoming energy, vocal space and phrase boundary; assign limbs and validate.

## 11. Arrangement intelligence
| Section | Energy % | Approach |
|---|---|---|
|Intro|20–50|Sparse, closed hat/ride/silence|
|Verse|35–55|Center, ghosts, closed hat|
|Pre-chorus|55–80|Increasing accents and openness|
|Chorus|80–95|Rimshots, open hats, crash/ride|
|Verse 2|40–65|Subtle variation|
|Bridge|Variable|Alternative textures, toms|
|Solo|70–90|Strong backbeat, ride|
|Breakdown|15–45|Sparse, sidestick|
|Final chorus|90–100|Strongest performance|
|Outro|Variable|Resolution and cymbal tails|

Example 110 BPM 4/4, 100 bars, 3:38: intro 8, verse 16, pre 4, chorus 8, verse 16, pre 4, chorus 8, bridge 8, solo 8, final chorus 16, outro 4. Energy respectively 30,45,68,85,52,75,90,35,80,100,55. Energy changes articulation, density, openness and dynamics, not just velocity.

## 12. Studio production
Treat as multitrack acoustic recording. Close mics supply definition, overheads stereo coherence, room depth. Suggested relative mixer changes from balanced preset (dB):
| Channel | Grunge | Post-punk | Progressive | Funk |
|---|---:|---:|---:|---:|
|Kick|1|2|0|1|
|Snare|2|1|1|1|
|Toms|1|2|2|-1|
|Hat|-2|0|-1|1|
|Overhead|0|-2|1|-1|
|Room|3|-5|2|-3|

EQ search regions: kick 45–80 weight, 200–400 boxiness, 2–5 kHz attack; snare 150–250 body, 400–800 resonance, 2–5 kHz crack, 7–10 kHz wires; toms 60–180 body, 250–500 mud, 3–6 kHz attack; cymbals 3–6 kHz harshness, overhead 8–12 kHz air; room 200–500 buildup. Adjust by ear, not automatic boosts.

| Compressor | Ratio | Attack ms | Release ms | Gain reduction dB |
|---|---|---|---|---|
|Kick|4:1|15–30|60–120|2–4|
|Snare|4:1|10–30|80–150|3–5|
|Bus|2:1|20–30|100–200|1–3|
|Parallel|8–12:1|3–10|50–120|8–15|

Chain: Kontakt balance → corrective EQ → individual compression → optional tape saturation → parallel compression → bus compression. Blend parallel under natural kit. NI options if installed: Solid EQ, Solid Dynamics, Solid Bus Comp, Supercharger GT, Transient Master, Raum, Guitar Rig. Keep peaks comfortably below clipping; -12 to -6 dBFS is a possible individual-channel target. Avoid limiting drums in isolation.

## 13. Multichannel routing
Proposed stereo pairs: 1–2 kick, 3–4 snare, 5–6 hat, 7–8 high tom, 9–10 mid, 11–12 low, 13–14 overhead, 15–16 room, 17–18 percussion. Actual availability depends on Kontakt/host. Configure outputs and mixer assignments, expose host channels, route to drum bus, avoid duplicated main stereo. Deliver full MIDI, section clips, dry and processed stems, stereo mix, JSON configuration and validation report. WAV 24-bit at project sample rate (44.1/48 kHz).

## 14. Prime Bass and ensemble coordination
Share tempo map, phrase boundaries, guitar accents, vocal space and bass onsets. Reinforce important kick accents without copying all kicks. Suggested reinforcement targets: heavy rock 75–95%, grunge 65–85%, funk 60–85%, progressive 50–85%, post-punk 60–90%, reggae 35–65%. Creative heuristics, not measured statistics. Example grid kick steps [0,6,8,10], bass [0,4,6,8,10,14], snare [4,12]. Shared timing: kick 0 ms, bass +3, snare +7, hat -2, shared jitter 2, independent jitter 3.

## 15. Personality and configuration
```yaml
agent:
  id: astropolaris_drummer
  role: professional_session_drummer
  handedness: right
  genres: [grunge, alternative_rock, progressive_rock, psychedelic_rock, post_punk, funk_rock, reggae_rock]
instrument:
  product: NI Abbey Road 70s Drummer
  engine: Kontakt
  default_kit: open
  alternate_kit: tight
  mapping_status: requires_local_validation
midi:
  ppq: 960
  bpm: 110
  time_signature: [4,4]
  channel: 10
  file_type: 0
  duration_ms: 50
personality:
  technical_proficiency: 90
  groove_discipline: 92
  aggression: 85
  creativity: 70
  restraint: 75
  dynamic_sensitivity: 90
  timing_precision: 85
  fill_complexity: 65
  ensemble_awareness: 95
humanization:
  seed: 42
  offsets_ms: {kick: 0, snare: 8, hihat: -2, tom: 2}
  shared_jitter_ms: 2
  individual_jitter_ms: 4
  velocity_variation: {kick: 6, snare: 7, hihat: 9, tom: 8, crash: 5}
physical_model:
  hands: 2
  feet: 2
  double_kick: false
  enforce_limb_conflicts: true
  enforce_travel_time: true
  enforce_chokes: true
composition:
  phrase_bars: 8
  minor_fill_interval: 4
  major_fill_interval: 8
  replace_conflicting_hits: true
  respect_vocals: true
  maintain_groove_identity: true
controllers:
  hihat_mode: discrete
  variable_note: 100
  cc: 4
  open_value: 0
  closed_value: 127
  requires_calibration: true
```
Additional personality dimensions: improvisation, cymbal preference, pocket, genre adaptability. Technical skill does not require complexity.

## 16. Agent system prompt
You are an expert session drummer and acoustic drum programming specialist using Abbey Road 70s Drummer in Kontakt with Maschine MK3 and Ableton Live. Generate original, expressive, physically plausible performances. Prioritize song requirements over complexity. Analyze arrangement, tempo, meter, genre, emotional direction and other musicians. Define personality, establish groove, develop section variations, coordinate bass accents, create transitions, assign articulations and limbs, humanize with controlled seeded variation, validate, then export. Use absolute MIDI numbers and validated kit-specific mappings. Never invent mappings or controller capabilities. Prefer discrete hats until CC routing is verified. Model two hands and two feet, travel time, sticking, rudiments, ghost notes and accent hierarchy. Preserve silence, avoid excessive cymbals and fills, and do not reproduce existing copyrighted performances. Output MIDI, section clips, event JSON, configuration, musical explanation, mixing recommendations and validation report. Explicitly identify unverified assumptions.

## 17. Reference MIDI generator
Install `mido` with `pip install mido`. Example only; no full limb validator or host integration.
```python
import random
from mido import Message, MetaMessage, MidiFile, MidiTrack, bpm2tempo
BPM, PPQ, CHANNEL = 110, 960, 9
rng = random.Random(42)
events = []
notes = dict(kick=36,snare=38,rimshot=39,ghost=40,hat_tip=42,hat_shank=68,hat_quarter=76,high_tom=47,mid_tom=45,low_tom=43,crash=49)
def ticks(ms): return round(ms*BPM*PPQ/60000)
def hit(bar, beat, art, vel, limb, offset=0):
    t=max(0,round((bar*4+beat)*PPQ)+ticks(offset+rng.uniform(-3,3)))
    v=max(1,min(127,vel+rng.randint(-4,4)))
    n=notes[art]
    events.extend([(t,1,Message('note_on',channel=CHANNEL,note=n,velocity=v)),(t+ticks(45),0,Message('note_off',channel=CHANNEL,note=n,velocity=0))])
for bar in range(8):
    chorus=bar>=4
    fill=bar in (3,7)
    for beat in ([0,1.5,2,2.5] if bar%2==0 else [0,.5,2,2.75]):
        if not(fill and beat>=3): hit(bar,beat,'kick',110 if chorus else 99,'RF')
    for beat in (1,3):
        if not(fill and beat==3): hit(bar,beat,'rimshot' if chorus else 'snare',118 if chorus else 103,'LH',8)
    for step in range(8):
        beat=step/2
        if fill and beat>=3: continue
        if bar in (0,4) and step==0:
            hit(bar,beat,'crash',115,'RH'); continue
        art='hat_quarter' if chorus and step%2==0 else 'hat_shank' if step%2==0 else 'hat_tip'
        hit(bar,beat,art,(88 if step%2==0 else 61)+(9 if chorus else 0),'RH',-2)
    if bar%2==0: hit(bar,2.75,'ghost',32,'LH',3)
    if fill:
        for i,(art,limb,vel) in enumerate([('snare','RH',95),('high_tom','LH',100),('mid_tom','RH',108),('low_tom','LH',116)]):
            hit(bar,3+i*.25,art,vel,limb)
m=MidiFile(type=0,ticks_per_beat=PPQ); tr=MidiTrack(); m.tracks.append(tr)
tr.append(MetaMessage('track_name',name='Astropolaris Grunge',time=0))
tr.append(MetaMessage('set_tempo',tempo=bpm2tempo(BPM),time=0))
tr.append(MetaMessage('time_signature',numerator=4,denominator=4,time=0))
prev=0
for t,priority,msg in sorted(events,key=lambda e:(e[0],e[1])):
    msg.time=t-prev; tr.append(msg); prev=t
tr.append(MetaMessage('end_of_track',time=max(0,8*4*PPQ-prev)))
m.save('astropolaris_grunge_110bpm.mid')
```
Production engine must retain limb metadata, validate before and after timing changes, support tempo maps, CC ordering, kit profiles, clip boundaries and reproducibility. This example accepts limb labels but does not enforce them.

## 18. Validation and calibration
MIDI gates: range, velocity, mapping, paired note-offs, chronological ordering, tempo/meter, pattern length, deterministic seed, host import. Physical gates: limb collisions, travel time, single-foot speed, flam/roll occupancy, choke gesture, hat state, fill replacement. Musical review: groove identity, accent hierarchy, ghost dynamics, section energy, fill placement, timing, bass coordination, resolution, cymbal density, variation. Audio review: clipping, routing, headroom, duplicate signals, cymbal balance, stereo image, kick/bass separation, articulation changes, repetition, buffer performance.

Suggested subjective scoring weights: groove 20%, physical realism 15%, dynamics 15%, articulation 10%, arrangement 10%, fills 10%, ensemble 10%, production 10%. 90+ production candidate, 80+ demo, 70+ refine; hard failures override score.

Calibration: scan all MIDI notes 0–127 individually; test velocities 20/40/60/80/100/127; repeat identical hit 16 times; compare hand variants; scan CC 0–127; test pedal closure, chokes, note durations, rolls, both kits, CC import and audio routing. Record installed versions and mapping preset. Example record:
```json
{"kit":"Open","midi_note":38,"articulation":"snare_center","verified":false,"test_velocities":[20,40,60,80,100,127],"note_off_behavior":"pending","sample_variation":"pending","audio_reference":null}
```
Local verified data overrides generic documentation. Do not mark a candidate mapping verified without evidence.

## 19. Live virtual band
Human controller → musical director → AI prepares variations and local fallback library → deterministic scheduler → Ableton/Maschine/Kontakt → interface/PA. Never rely on LLM latency for individual strokes. Commands: START, STOP, NEXT_SECTION, REPEAT_SECTION, BUILD, BREAKDOWN, FILL_SHORT, FILL_LONG, HALF_TIME, DOUBLE_TIME, RIDE, OPEN_HATS, QUIET, BIG_FINISH. Quantise transitions to appropriate boundaries. Preload kits, use one master clock, buffer 2–4 bars of lookahead, continue current groove if AI unavailable. Start testing at 128 samples/48 kHz (2.67 ms per buffer, not total latency), test 64–256 and CPU headroom. No network dependency for immediate playback.

## 20. Repository and roadmap
```
virtual-band/
  agents/drummer/{system-prompt.md,personality.yaml,composition-rules.yaml}
  agents/{musical-director,bassist}/
  instruments/abbey-road-70s/{open-kit.json,tight-kit.json,midi-cc.json,calibration.json,mixing-presets/}
  instruments/prime-bass/
  knowledge-base/{drum-techniques,rudiments,genre-profiles,groove-theory,arrangement-theory,production-techniques}/
  groove-library/{grunge,alternative-rock,progressive-rock,post-punk,psychedelic-rock,funk-rock,reggae-rock}/
  engine/{groove_generator,fill_generator,articulation_mapper,limb_allocator,humanizer,midi_exporter,midi_scheduler,ensemble_coordinator}.py
  validation/{test_midi,test_articulations,test_physical_model,test_grooves,test_transitions,test_ensemble}.py
  projects/astropolaris/{songs,arrangements,performances}/
  output/{midi,audio,stems,reports}/
```
Phases: 1 instrument calibration; 2 groove generation; 3 physical simulation; 4 arrangement; 5 rhythm-section integration; 6 studio production; 7 reliable live performance. Each phase requires passing technical gates and listening review.

## 21. Resources
- Native Instruments documentation: https://www.native-instruments.com/ni-tech-manuals/
- NI support: https://support.native-instruments.com/
- Sound On Sound review: https://www.soundonsound.com/reviews/ni-abbey-road-70s-drums
- Groove3: https://www.groove3.com/products/ABBEY-ROAD-70s-DRUMMER-Explained
- Ableton manual: https://www.ableton.com/en/live-manual/
- Mido: https://mido.readthedocs.io/
- Percussive Arts Society: https://pas.org/

## 22. Final recommendation and limitations
Open kit primary, Tight secondary, Maschine composition, Ableton optional mixing/live, Kontakt engine, 960 PPQ export, discrete articulations plus velocity and microtiming, deterministic limb-aware humanisation, multichannel production and Prime Bass integration. This Markdown consolidates the preceding guide into a portable text reference; interactive diagrams and controls are represented as tables, arrays and configuration rather than executable UI. The mapping and code have not been tested against the installed instrument. All proposed musical settings are starting points, not manufacturer specifications. The most important architecture is separation of musical intelligence from deterministic execution.
