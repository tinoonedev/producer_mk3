# Rhythm guitar in Maschine MK3: Session Guitarist Strummed Acoustic and Strummed Acoustic 2

**A practical, agent-ready production and MIDI reference**  
Research date: 17 December 2026. Based principally on the Native Instruments instrument manuals and Maschine documentation. Practical production settings are starting points, not factory requirements. Exact menus can differ between Maschine 2, Maschine 3, Kontakt versions, and plug-in formats; verify the installed UI. This guide has not been tested against your particular project.

## 1. The essential idea

Both products are **pattern-based accompaniment instruments** running inside Kontakt. A musical performance is created by combining:

1. A selected instrument and an NI **Song**, which loads a set of related strumming patterns.
2. A low MIDI keyswitch that selects one of those patterns.
3. A chord input in the blue zone, either as individual chord tones or a single Auto Chords trigger.
4. Controls such as Accent and Voicing, plus optional endings, pickups and, in Acoustic 2, open strings.
5. A Maschine arrangement that sends those events at the intended times.

The samples already contain real strumming performances. Generally you do **not** enter a separate MIDI note for each upstroke and downstroke. The Kontakt pattern engine chooses and plays the strums. Select a different pattern, adjust its playback, or insert endings/pickups for a different performance. For unrestricted individual-note guitar playing or exact hand-programmed strums, consider another instrument that explicitly supports that workflow.

**Naming:** “Maschine pattern” means the host MIDI container. “Guitar pattern” means the recorded strum phrase inside Kontakt. “Song” means an NI instrument preset/set of guitar patterns, not necessarily your entire track. A snapshot is a Kontakt/instrument preset; a Sound Preset concerns sound settings. These can affect different settings; check locks and “Link to Song.”

## 2. Two libraries compared

| Feature | Strummed Acoustic (original) | Strummed Acoustic 2 |
|---|---|---|
| Guitar | Sampled Martin D-35 six-string. | Separate sampled 1934 Martin O-17 six-string and 1960s Guild F-412 12-string instruments. |
| Sound direction | Full, clear steel-string rhythm; assess actual presets in the mix. | Six-string is a contrasting smaller-bodied vintage instrument; 12-string provides octave-rich shimmer. These are starting impressions, not fixed EQ rules. |
| Pattern selection | Eight possible keyswitch slots, which can be populated with patterns. | Same general eight-slot concept; pattern availability depends on loaded instrument/Song. NI specifies 112 patterns for its six-string and 51 for its 12-string. |
| Separate bass patterns | Do not assume the Acoustic 2 feature is present. | Some patterns, marked with a bass clef, support a separately played bass note. |
| Green controls | C♯2–D♯2: three pickups. | C♯2 and D2: pickups; D♯2 is the orange open-strings transition. |
| Expressive pattern dynamics | Accent slider / pitch bend. | Accent slider / pitch bend. |
| Voicings | CC1 / modulation wheel blends low and high recorded voicings. | Same concept; actual voicings depend on instrument and chord. |

Confirm the installed instrument version, visible keyboard and labels. The product’s feature set and supported Kontakt versions can change; consult the current product page/Native Access for compatibility. Avoid assuming that a feature in a newer Session Guitarist product exists in these libraries.

## 3. MIDI note map: both instruments

**Octave convention:** MIDI numbers below are definitive, using scientific pitch notation where C4 = MIDI 60. Kontakt’s own labels in the supplied manuals use C1 = MIDI 24. A host or controller might display a different octave name for the same MIDI number. Confirm by watching the colored keys in Kontakt, rather than relying on the label alone.

| MIDI note | NI label | Original | Acoustic 2 |
|---:|---|---|---|
| 24 | C1 | Pattern slot 1 | Pattern slot 1 |
| 25 | C♯1 | Pattern slot 2 | Pattern slot 2 |
| 26 | D1 | Pattern slot 3 | Pattern slot 3 |
| 27 | D♯1 | Pattern slot 4 | Pattern slot 4 |
| 28 | E1 | Pattern slot 5 | Pattern slot 5 |
| 29 | F1 | Pattern slot 6 | Pattern slot 6 |
| 30 | F♯1 | Pattern slot 7 | Pattern slot 7 |
| 31 | G1 | Pattern slot 8 | Pattern slot 8 |
| 32–36 | G♯1–C2 | Five endings; velocity controls their level. | Same. |
| 37 | C♯2 | Pickup; velocity controls level. | Pickup; velocity controls level. |
| 38 | D2 | Pickup; velocity controls level. | Pickup; velocity controls level. |
| 39 | D♯2 | Pickup; velocity controls level. | Open-string transition, velocity-sensitive. |
| Blue range | Visible in Kontakt | Chord input; use UI to confirm actual boundary. | Same. |

The names, musical content, and availability of patterns change when you load or edit a Song. Red selects a **slot**, not a universal fixed rhythm. Endings and pickups can also differ with the chosen guitar pattern. Audition each one. An ending stops the current pattern. To end on a different chord, select that chord just before triggering the ending. See [original manual, pp. 8–10](https://docs.native-instruments.com/pdf-guides/Session_Guitarist_-_Strummed_Acoustic_1.1_Manual_English.pdf) and [Acoustic 2 manual, pp. 8–12](https://docs.native-instruments.com/pdf-guides/SESSION_GUITARIST_-_STRUMMED_ACOUSTIC_2_Manual_English.pdf).

### Control events

| Input | Meaning | Practical warning |
|---|---|---|
| MIDI CC1 | Modulation wheel controls low/high Voicing blend. | A middle position blends sources and may suggest two players; it is not necessarily a simple filter or smooth fretboard slide. |
| Pitch bend | Bipolar Accent: lower values = softer; higher = more intense. | Pitch bend is its own MIDI message, **not CC1**, not note velocity, and not necessarily a volume fader. |
| Note velocity | Controls level of the relevant pickups/endings; Acoustic 2's open-string key is also velocity-sensitive. | Loop pattern dynamics do not respond to the triggering chord's velocity as normal multisampled piano notes would. |
| CC64 sustain | In “Stop within…” mode can temporarily provide latch-like behavior during transitions. | Test pedal release and loop boundaries. |
| CC111 | Global transport offset for signature/phase correction. | It is not a generic timing-humanization or “reset every bar” controller. Reset explicitly as needed. |

**Pitch-bend numbers:** Standard 14-bit raw range is 0–16383, center 8192; some APIs expose a signed range, typically −8192 to +8191. This is separate from MIDI CC values 0–127. Map only once and verify direction in the instrument.

## 4. Set up a reliable first project

1. Install and activate the libraries and a compatible Kontakt or Kontakt Player using Native Access. Ensure the corresponding Kontakt plug-in is available and scanned in Maschine. Use the same computer that runs Maschine: the MK3 is its controller.
2. Open Maschine and save a new project. Set **110 BPM**, **4/4** for a test consistent with your grunge project. Create a Group named `Guitar Rhythm`.
3. Select Sound 1, name it `Acoustic 6`, and load Kontakt as its first instrument plug-in. Open Kontakt and load the original instrument, or the Acoustic 2 six-string `.nki`. If necessary use Kontakt's Library/browser interface to find it. Don't confuse Kontakt's browser with Maschine's browser.
4. Open the Patterns page. Load a Song with a straight 4/4 feel and audition the slots. Write down its actual name and loaded slot names; do not assume everyone has the same default snapshot.
5. Open **Playback**: set **Sync to host**, **1:1 tempo**, Swing 0%, and a neutral Timing Offset initially. Set Humanize/Performance near the original performed end; the manual says the rightmost setting preserves original timing and the leftmost fully quantizes it. Select a non-latching **Stop within…** option for the first test, so released notes stop playback. Later, experiment with **Keep playing** for comfortable chord changes.
6. Enable **Auto Chords** with its power icon, open its panel, choose D minor, and verify chord labels. Its panel visibility button and its on/off power control are different things.
7. On the controller select Sound 1 and use **KEYBOARD** mode. Disable Scale/Chord assistance or choose chromatic so every MIDI note remains accessible; turn off Fixed Velocity when testing velocity-responsive endings. Octave-shift until the pad/keyboard triggers a blue-zone white key in Kontakt. An external MIDI keyboard or Maschine's software piano roll can be easier for chords.
8. Press Play; trigger a labeled Auto Chords key. Hear a pattern? Release it and check that it stops according to the latch setting. Then select a red keyswitch and trigger the chord again. Audition a yellow ending. Observe the chord name and pattern highlight in Kontakt.
9. Save the project. Make a short recording, stop, return to its start, and replay it; visual feedback and sound must match. Only then build the full arrangement.

**Controller note:** Keyboard mode plays pitches of the selected Sound across the pads. Group/pad mode addresses Sound slots. Simply saying “set Root C1” is insufficient to guarantee that all pads map consecutively from C1: layout, root, scale mode, octave and software version affect the notes. Press each pad and verify Kontakt's illuminated note. Use chromatic rather than a scale that omits keyswitches. Octave +/- normally changes by 12 semitones, not a fully verified two-zone split.

## 5. Maschine recording, quantization and routing

### Straightforward two-pass method

1. Select the Kontakt Sound and open its **Keyboard** view/piano roll in the software. Create a Maschine pattern long enough for the musical passage, e.g. four or eight bars.
2. In Kontakt, choose the desired first guitar pattern and disable latch for an initial test. With Auto Chords enabled, record your chord-trigger notes in the blue range. Play/enter their actual trigger notes, not the notes of the heard guitar voicing.
3. Overdub pattern keyswitches on the **same Kontakt Sound** at the appropriate moments. Access low notes by changing the controller octave or edit the piano roll. Keep the chord notes and keyswitches as separate events.
4. If switching in time is difficult, program notes with the mouse at a fine grid and audition. Do not blanket-quantize all events after adding anticipations.
5. Record an ending just before a deliberate break, then stop or provide the next chord as the arrangement needs. An ending is an action, not merely a different guitar pattern.

Input Quantize can be disabled in Maschine Preferences > General > Input > Quantize; the MK3 manual also describes **SHIFT + GRID** to show recording settings, with Quantize Mode available there. Labels may differ by version. The current MK3 documentation distinguishes input quantize from applying quantize later. Record freely first; use grid editing for corrections. See [MK3 pattern documentation](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/working-with-patterns-and-clips).

### Optional: a second MIDI source Sound

Maschine documents routing the MIDI output of one Sound to a multitimbral plug-in on another Sound **in the same Group**. With Kontakt on Sound 1, try an empty Sound 2 > Channel/Sound properties > Output > MIDI > Dest. > the Kontakt Sound, and select the MIDI channel matching the loaded Kontakt instrument. With no plug-in on the source Sound, incoming notes can be forwarded. Record/edit low control notes on Sound 2 and chords on Sound 1; test that each reaches the same Kontakt instrument, including on playback.

**This is an optional routing, not a fixed split of physical pads.** Selecting another Sound typically changes focus; it does not itself put the two note ranges on pads simultaneously. Keyboard mode, note pitch, destination availability, live monitoring, MIDI channel, recording, and Smart Strip routing need verification in the specific setup. Avoid MIDI feedback loops. If the destination is missing or playback fails, use the same-Sound two-pass method. [NI routing documentation](https://docs.native-instruments.com/online-guides/maschine-software-manual/en/audio-routing,-remote-control,-and-macro-controls) and [plug-in routing](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/working-with-plug-ins.html).

### Beginning, looping and note chase

- Sync to host follows the host timeline. The Acoustic 2 manual says its patterns are two bars and recommends starting songs on odd-numbered bars (1, 3, 5…). Test the original instrument's chosen pattern too; do not assume all phrases restart on each bar.
- If a chord starts just before a loop boundary, it might not be heard on the first pass, or its note-on can be missed when playback jumps into the middle. Chasing held notes can help **if supported and enabled by the host**; do not assume Maschine offers a particular chase switch. The manuals recommend it where available.
- Robust workaround: use a pre-roll bar and start playback before the first guitar entry, or explicitly retrigger the required pattern and chord at each intended section/loop entry. Check whether a retrigger affects phase, latch, or causes a reattack.
- Test from song start, section start, and after a loop jump. An apparently correct linear pass is not enough.

## 6. Chords and voicings

### Auto Chords

Enable Auto Chords; select key and mode in its panel; observe its labels. White-key triggers map diatonic chords; labeled black keys are held to apply options/suspensions. B♭ is an additional mapped trigger. Release an option to remove it. Exactly what each black key does is shown by the instrument; do not assume each black key independently plays a complete extended chord. Auto Chords sacrifices some direct control over register, because the instrument chooses a default register for extensions.

**Critical D-minor trap:** In minor mode the tonic is mapped to the original **A key**, not the physical D key. The on-screen Auto Chords panel is authoritative after selecting D minor. For a common progression Dm–B♭–F–C, check each trigger against the shown chord name before recording. Do not derive the trigger by playing the note name of the desired chord. Octave labels should be checked against Kontakt's blue range. The original and Acoustic 2 manuals both describe this transposition.

### Standard chord mode

Turn Auto Chords off and send a held combination of chord tones in the blue zone. Examples, using conventional MIDI numbers:

| Chord | Example MIDI notes | Note numbers |
|---|---|---|
| D minor | D4 F4 A4 | 62, 65, 69 |
| B♭ major | B♭3 D4 F4 | 58, 62, 65 |
| F major | F3 A3 C4 | 53, 57, 60 |
| C major | C4 E4 G4 | 60, 64, 67 |

These are examples, not guaranteed final guitar voicings. First ensure every note lies within the instrument's blue input range; move the whole chord by an octave if required, and look at the chord recognition display. Chord recognizers can interpret inversions, omissions or overlapping notes differently. Hear and verify each one. The MIDI notes describe the chord request, not the exact pitches on all guitar strings.

**Transition discipline:** for standard chords, stagger or overlap carefully: old and new chord tones occurring together can briefly be recognized as an unintended combined chord. A slight early chord entry is useful, but listen for unwanted intermediate harmony. Shorten/reposition old note-offs and test legato/latch behavior; there is no universal safe overlap duration.

Acoustic 2's bass-clef patterns support a separate bass note; the split is dynamic, not fixed. Avoid overlapping separate bass notes, as NI explicitly advises. If Prime Bass is also playing, choose whether the guitar's bass movement reinforces or competes with it.

## 7. A concrete 110 BPM D-minor arrangement

**Musical objective:** an intimate grunge/alternative-rock rhythm guitar that grows into a wide chorus, while leaving space for the vocal, Abbey Road drums and Prime Bass.

1. Use four bars of Dm | B♭ | F | C, one chord per bar, in 4/4. The following is an artistic example, not a factory preset mapping.
2. In Acoustic 2, start with the six-string. Pick an actual quiet, straight eighth-note or muted guitar pattern from its browser. Assign it to C1/MIDI 24 if it is not already there; record the actual Song, slot, and guitar pattern name. Use host sync and 1:1 tempo.
3. With Auto Chords enabled in D minor, enter one verified trigger per bar. For each bar, check the plugin's chord display reads the intended chord. Give each a roughly bar-long duration, adapting overlap to the latch and harmony behavior. Start at the grid for the first test.
4. After confirming the baseline, try moving the *next chord's trigger* slightly before the next downbeat, starting at **one 32nd note** early and adjusting by ear. At 110 BPM a quarter is about 545 ms, and a 32nd is about **68 ms**. This is a starting point, not NI's prescribed value or a guarantee: the pattern's last/next strum and engine scheduling determine the result. If the chord changes too early, reduce anticipation.
5. For a second phrase, select a related but more active slot just before the transition. Verify that the switch falls musically, since the engine changes at a suitable position and the selected phrase may contain anticipatory strums.
6. At the final break, choose the final chord just before a yellow ending (MIDI 32–36), choose the ending by ear, and set its velocity to suit. Add a pickup only if it serves the entry.
7. Make the verse quieter with a modest negative Accent and perhaps a relatively low Voicing blend; gradually move Accent toward center or positive into the chorus. For a lift, experiment with higher Voicing or an additional separately arranged 12-string, not a random boost to every note.
8. Program bass to support the kick and chords, leaving room when the guitar is busy. Check it with the drum groove; render a rough mix and listen for masking.

For a standalone MIDI test with standard chords, place C1/MIDI 24 just before or at the first chord, then use the four explicit triads above. Maintain the selected pattern through section changes. Provide a one-bar pre-roll if anticipating the first chord before bar 1. Do not represent an assumed Auto Chords trigger as a verified MIDI event until the live panel confirms its label.

### Suggested section palette

| Section | Rhythm choice | Production |
|---|---|---|
| Intro | Sparse or single ending/strum, with silence around it. | Six-string, modest room sound. |
| Verse | Muted or restrained 8ths; leave space between vocal phrases. | Narrower and softer; Accent below center if appropriate. |
| Pre-chorus | Gradually increase rhythmic activity or intensity. | Automate Accent smoothly; avoid a large volume jump. |
| Chorus | Open, confident 8ths or stronger pattern. | Optional second performance or 12-string; check mono and vocal presence. |
| Bridge | Strip back or change rhythmic subdivision. | Use a deliberate stop and a different voicing. |
| Final chorus/outro | Strong variation, then a deliberate ending. | Build progressively and let the last chord ring. |

## 8. Timing: anticipation, sync, swing, offset and CC111

These controls solve different problems:

- **Early input:** Tell the instrument about an upcoming chord/pattern before its intended musical transition. NI recommends changing a little early so it can schedule smooth transitions and fret noises. Early input is not the same as shifting the whole instrument early.
- **Start Shift:** On the Info panel, changes the selected pattern's entry position. It changes phrase alignment/content rather than simply moving all host MIDI.
- **End Step:** Shortens the selected guitar pattern's loop; e.g., from 32 to 16 steps only when that length and musical effect suit the selected pattern. It doesn't create freely editable individual strums.
- **Timing Offset:** Playback page shifts performance timing globally; positive is laid back, negative is early. Experiment subtly, e.g. 5–15 ms, as a creative starting point. Verify the current display and units. Do not use it to fix a missed chord event.
- **Swing:** Start 0%. Add the 8th/16th swing appropriate to the music, and match the actual drums by listening. Triplet patterns and the selected swing subdivision affect the result. Maschine swing and Kontakt swing may interact; change one at a time.
- **Humanize/Performance:** Start near the unaltered original performance; avoid adding random timing to already human-recorded strums. Increase quantization only if the arrangement needs it.
- **Tempo:** Global 1/2, 1:1, ×2. Acoustic 2's individual pattern tempo factors multiply the global factor. The manual warns half time at slow host tempos can fall below its approximately 60 BPM limit; 110 × 1/2 = 55, so test before relying on it.
- **CC111 transport phase:** For a mid-song time-signature change or half-bar insertion in Acoustic 2, the manual defines each unit as 80 internal ticks, 12 units per quarter; e.g. 0 = no offset, 12 = one quarter, 24 = two quarters, 48 = one 4/4 bar, 96 = two bars / same two-bar phase. Confirm the original manual for its implementation and whether Maschine can deliver/record this CC in your setup. Automate the required persistent value at the change and explicitly restore 0 when needed; test seeking and looping. This is not a momentary trigger.

## 9. Acoustic 2 open strings and pickups

To simulate the player releasing the fretting hand briefly during a chord transition, send D♯2/MIDI 39 just before the last strum of the first chord, then send the new chord at the desired time. The engine substitutes an open-string strum at the appropriate position; it is **not** a pitched slide and need not be triggered on every chord. Adjust velocity and audition for dissonance. In the original instrument the same note is instead its third pickup, so never reuse that event blindly across versions.

C♯2 and D2 are pickups in both instruments; original also includes D♯2. The actual sound can vary with the chosen pattern. A pickup is a brief intentional gesture, not a means to make a chord change automatically realistic. Five G♯1–C2 ending keys stop playback; their actual gestures depend on context.

## 10. Smart Strip and macro controls

The instrument manuals establish MIDI **pitch bend → Accent** and **CC1 → Voicing**, but actual MK3 Smart Strip output, instrument routing, and recording of those messages depend on mode and host implementation. Do not assume simply pressing PITCH or MOD guarantees recording or routing.

1. Select the Kontakt Sound; select the appropriate Smart Strip mode available in your MK3/Maschine version.
2. Move the strip while watching the Kontakt Accent or Voicing slider. If nothing moves, check the mode, selected Sound, MIDI routing and instrument channel. A spring-back pitch-strip behavior, if present, must return Accent to neutral as intended; do not assume touching or releasing the strip automatically sets center.
3. Record a short automation test and replay it from the start. Verify both visible parameter movement and audio. If it is not captured, use a supported host/plugin automation mapping or an external MIDI controller. A MIDI CC, pitch bend, Kontakt host parameter and Maschine modulation are different event types; verify which one was actually recorded.
4. Maschine macros map to **exposed automatable parameters**. They are not inherently arbitrary MIDI CC or pitch-bend generators. In Kontakt, expose/assign the desired control to an automation parameter if supported; then map that parameter to a Maschine Macro and test. Some controls or libraries may not expose every proposed function. Do not promise eight usable controls without checking.

A useful **candidate** macro page after confirming availability: Accent, Voicing, pattern swing, timing offset, a guitar tone/EQ control, doubling/width, an external Maschine compressor mix or output, and a reverb send/mix. Plugin controls and external effects are separate targets; “fret noise” or discrete sound presets may not be automatable. Label each with its actual parameter, range and routing. No mapping is complete until replay and project reload succeed.

## 11. Make it convincing

- **Arrange as one player first.** Choose a coherent right-hand pattern, sensible changes, and space. Realism comes more from a believable musical part than random fluctuations.
- **Use a few related patterns.** Audition a quiet A and a stronger B variation; change at phrase boundaries and preserve groove continuity. A new pattern every bar sounds assembled unless intentional.
- **Use consistent harmony.** Watch chord recognition, especially on overlapping input notes. If a voicing sounds too high, use Voicing or try a different valid input register; avoid pretending the virtual fretboard is freely programmable.
- **Shape the performance.** Use modest Accent movements across phrases; avoid moving every beat mechanically. CC1 is a recorded voicing blend, so extreme fast changes can sound like morphing between takes.
- **Allow imperfect consistency.** The original recorded performance already includes timing and string noise. Avoid randomizing chord triggers so far that changes drift or the instrument misreads the chord.
- **Use open transitions sparingly.** Acoustic 2’s D♯2 can be expressive, but an open-string chord might clash with the key. Audition with the bass and melody.
- **Control fret noise in context.** The provided material does not establish a universal dedicated fret-noise knob. If noises distract, try another pattern, transition or sound setup before making broad EQ cuts.
- **Avoid fake doubling.** Copying the same MIDI and settings to two identical instances can sound correlated, louder or phasey rather than like two guitarists. Try a genuinely different instrument, voicing, pattern or newly performed timing; check mono and CPU. Two related but different takes should support the same arrangement.
- **12-string restraint.** Its shimmer can occupy vocal and cymbal space; reserve it for a chorus or a contrasting part. It is not mandatory to double it.

## 12. Mixing starting points

Mix in context and level-match. Numbers are exploratory ranges, not mandatory processing:

1. Balance before processing; leave space for the vocal. High-pass around **70–120 Hz**, adjusted by ear and arrangement, to reduce unnecessary rumble without thinning the guitar.
2. If the full arrangement sounds congested, try a modest, broad cut around **200–400 Hz**; identify the actual problem frequency first. Harsh pick/transient energy often lies higher; use a gentle dynamic EQ only if necessary.
3. Light compression, perhaps **2:1–3:1** and a few dB of gain reduction on stronger strums, can control peaks. Avoid flattening the natural rhythm. Attack/release should follow the material.
4. Use a short room or plate reverb as a send; less in a dense chorus. Reverb pre-delay and mix are taste and arrangement dependent.
5. Pan one guitar modestly or use a true complementary second part on the opposite side. Check mono, bass/vocal audibility and the stereo image. Widening cannot create an independent performance.
6. Check a full-band section at low volume and on headphones and speakers. Compare bypassed at matched loudness.

## 13. Save and recall a working rig

Save the full Maschine project first; it is the safest documented record of the arrangement, routing and plugin state. You can also use the Kontakt plug-in slot menu **Save As…** to create a user plug-in preset in the Maschine Browser. A plug-in preset and a whole project/Group are not equivalent: a plug-in preset may not include separate source Sounds, group routing, Maschine patterns or project tempo. If saving a Sound/Group using version-specific commands, verify exactly which dependencies are retained.

Name suggestions: `Guitar_Acoustic2_6str_Dm_110_Project` and `Acoustic2_6str_Neutral_Kontakt_Preset`. Close and reopen a copy, then confirm the instrument, sample paths, song/slot assignments, chord mode, latch/sync, routing, macros and saved automation. Keep separate original and Acoustic 2 rigs to avoid D♯2 conflicts.

## 14. Troubleshooting

| Symptom | Check / remedy |
|---|---|
| No sound | Correct Sound selected, Kontakt instrument loaded, audio output and channel, blue chord note present, transport moving for host sync, instrument not muted. Select a populated red slot first. |
| Red key changes selection but plays nothing | Pattern selection alone isn't necessarily a chord trigger; also send a chord. Check latch/host transport. |
| Wrong chord | Auto Chords key/mode/power; displayed chord; trigger mapping (minor tonic on A); standard-mode mixed overlaps; notes within blue range. |
| Pattern starts halfway through | Host sync follows current phase; try from odd bar, reset/start position or Start on key, and test two-bar phrase. |
| Missed change | Event may be too late relative to a strum or quantized to the wrong side; move slightly early, test at fine resolution, and check note-off and next chord. |
| Nothing on the first loop pass | Anticipated note lies before the loop or no note chase; pre-roll/retrigger and test. |
| Guitar keeps strumming after note release | Keep playing latch active; switch to Stop within… or trigger an ending. Check sustain CC64. |
| Velocity edits do not change pattern intensity | Expected for looped patterns; use Accent/pitch bend. Velocity applies to endings/pickups as described. |
| Unexpected open-string sound | Check D♯2/MIDI 39 and which library is loaded. |
| Pattern/sound changes unexpectedly when browsing | Song/snapshot may replace settings; review relevant lock icons and Link to Song. Retest; don't assume a lock applies to every parameter. |
| Controls do not record | Verify physical output, selected Sound/channel and Kontakt slider response; determine whether the host records MIDI or exposed host automation; replay and reload. |
| Second Sound makes no sound | Verify internal MIDI destination, same Group, destination Kontakt MIDI channel and source note output. Use same-Sound method if uncertain. |
| Bass clashes | Audit the detected chord, guitar bass-clef pattern and Prime Bass movement; simplify one part. |
| Chorus is washy | Reduce doubling/reverb or 12-string level, use complementary parts, and check mono. |

## 15. Agent contract and implementation checklist

### Known state required before generating or editing MIDI

```yaml
host: {name: Maschine, version: unknown, transport_mode: standalone_or_plugin, bpm: 110, meter: '4/4'}
controller: {model: MK3, pad_layout_verified: false, octave_convention_verified: false}
instrument: {product: strummed_acoustic_or_2, kontakt_version: unknown, nki: unknown, midi_channel: unknown}
playback: {latch: unknown, sync: unknown, tempo_ratio: '1:1', phase: unknown}
chord_mode: {type: auto_or_standard, key: D, mode: minor, auto_mapping_verified: false}
selection: {song: unknown, slot_24_pattern: unknown, additional_slots: unknown}
input: {quantize: unknown, initial_cc1: unknown, initial_pitch_bend: 8192, cc111: 0}
```

This is a planning schema, not a claim that those are current machine settings. Detect capabilities and populate observed values. Standard MIDI pitch-bend center is 8192, but APIs may use signed 0. Do not overwrite actual settings without authorization in a live project.

### Event model and deterministic checks

Use MIDI note numbers and explicit channel. Record event time in beats or ticks with the project PPQ, its note-on and note-off, velocity, absolute/relative time, and intended musical action. Keep pitch bend distinct from CC. For example, with 960 ticks/quarter at 110 BPM, a 32nd note is 120 ticks (~68 ms), not 80 ticks; the manual's 80-tick number describes **its own internal 32nd-triplet-based CC111 transport units**, not automatically the host project PPQ.

```text
Event 1: channel = target; note_on = 24; purpose = select verified populated slot
Event 2: channel = target; chord = verified Auto Chords trigger OR standard triad
Event 3: note_off events according to tested latch behavior
Event 4: optional pattern switch just before intended transition
Event 5: optional ending, MIDI 32–36, with meaningful velocity
```

For generated MIDI, store pattern selection, actual chord events, initial controller state, duration and exit behavior. Do not fabricate a mapped D-minor Auto Chords note other than the documented tonic-A relationship; inspect the visible panel for every target. Remember that controller notes are semantic instructions; they do not represent individual strums or the audio pitches. An event on D♯2 must branch by instrument version.

Acceptance checks: (1) correct Kontakt instance/channel receives events; (2) visible pattern and chord match specification; (3) transition tested with no unintended chord; (4) playback tested from song start and loop/section entry; (5) ending stops as intended; (6) CC1/pitch-bend controls and automation replay are proven; (7) no feedback loop; (8) save/reopen restores state; (9) audio is assessed in context. If any capability cannot be observed, flag **unverified**, give a human test, and avoid claiming completion. No fixed pad numbering or generic macro mapping without verification.

## 16. Sources and further reading

1. [Native Instruments: Strummed Acoustic 1.1 manual](https://docs.native-instruments.com/pdf-guides/Session_Guitarist_-_Strummed_Acoustic_1.1_Manual_English.pdf) — playback, keyswitches, Auto Chords, controls, sound, timing, browser and performance tips.
2. [Native Instruments: Strummed Acoustic 2 manual](https://docs.native-instruments.com/pdf-guides/SESSION_GUITARIST_-_STRUMMED_ACOUSTIC_2_Manual_English.pdf) — separate instruments and bass patterns, open strings, pitch/mod wheels, CC111, pattern editing, latch, sync and tempo.
3. [NI: Strummed Acoustic 2 product page](https://www.native-instruments.com/products/session-guitarist-strummed-acoustic-2) — product overview and current access to specifications.
4. [NI: Maschine MK3 patterns and clips](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/working-with-patterns-and-clips) — pattern editing, quantization and recording.
5. [NI: Maschine audio routing, remote control and macros](https://docs.native-instruments.com/online-guides/maschine-software-manual/en/audio-routing,-remote-control,-and-macro-controls) — MIDI input/output and routing.
6. [NI: Maschine MK3 plug-ins](https://docs.native-instruments.com/online-guides/maschine-mk3-manual/en/working-with-plug-ins.html) — loading, preset saving and multitimbral routing.

The instrument manuals are the authority for the documented behavior of their versions; production advice, suggested timings, levels, arrangements and routing tests in this guide are recommendations, not NI factory specifications.
