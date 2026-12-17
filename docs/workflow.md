# Producer workflow

How a song goes from an idea to named patterns in Maschine. One person (Alvaro) decides, the producer (an AI assistant, any provider) proposes and builds, and nothing moves forward without his OK at a gate.

Rules that apply to every step are in `AGENTS.md`. Commands are in `README.md`. This file is the order of work.

## At a glance

```
0 Brief ─▶ 1 Structure ─▶ 2 Song sheet ─▶ 3 Drums ─▶ 4 Bass ─▶ 5 Keys ─▶ 6 Guitar ─▶ 7 Whole-song check ─▶ 8 Finalize ─▶ 9 Maschine ─▶ 10 Listen
              GATE A        GATE B        └────── each: write ▶ check ▶ review ▶ present ▶ GATE ──────┘     GATE G      (new folder)    GATE H      notes loop
```

Gates (he must say yes before the next step):

| Gate | After | He approves |
|---|---|---|
| A | Structure | Which structure, BPM, bars, section order |
| B | Song sheet | Key, mode, chords per bar, title |
| C to F | Drums, bass, keys, guitar | That instrument, listened to |
| G | Whole-song check | The full song, before it is finalized |
| H | Maschine hand-off | Each import, before it replaces anything |

## Who does what

| Who | Does | Never does |
|---|---|---|
| Alvaro | Decides at every gate, listens, imports in Maschine, gives notes | |
| `producer` skill | Runs the session and talks to him | Claims a part sounds good |
| `lane-scout` role | Reads the structures library, proposes two structures | Writes files |
| `rock-arranger` skill | Craft per instrument, turns his words into fixes | |
| `song-check` skill | Runs and interprets `producer check` | Edits MIDI by hand or loosens thresholds |
| `song-reviewer` role | Audits a part against the arrangement rules | Writes files |
| `maschine-setup` skill | Finalize, import plan, Maschine steps | Drives Maschine unless he asks |
| `producer` CLI | Generates, checks, humanizes and exports | Overwrites existing files |

## Step by step

### 0. Brief
- **Goal:** know what the song is, without over-asking.
- **Do:** ask only the intake questions the brief has not answered, at most four (`structures/_shared/selection-guide.md`): mood and energy, length and tempo, the voice, references.
- **Output:** a one-paragraph brief in his words.
- **Exit:** the producer can name a lane. If the brief is vague, offer two lanes and let him pick.

### 1. Structure (Gate A)
- **Do:** call `lane-scout` with the brief. It returns two structures and a recommendation. Optionally `producer propose <style> --key <key>` (writes nothing).
- **Show him, for each:** BPM with the reason, meter, total bars, length, energy curve, which sections carry the peak, and why it fits.
- **Limits to say out loud:** x/4 meters only, no section-level meter or key shift. A structure that needs those is written in one meter and key.
- **Exit:** he picks one and may adjust bar counts, section order, a solo, a longer intro. At most two lanes are blended.

### 2. Song sheet (Gate B)
- **Do:** pick key and mode for the singer's range, then BPM inside the structure's range. One original chord per bar for every section. Create the song:

```sh
producer new <name> --style <style> --key <key> --seed <n>
```

- **Output:** `songs/<name>/song.json`. `songs/` is git-ignored and his.
- **Exit:** he approves key, chords and BPM. Chords are fixed from here: no instrument invents harmony.

### 3 to 6. One instrument at a time
Order is enforced by the engine: **drums, bass, keys, guitar**. Out of order is refused, and the message names what to write first. An instrument the structure never plays is skipped.

For each instrument, run this loop:

1. **Write.** `producer write <instrument> songs/<name>` (all sections at once).
2. **Check.** `producer check songs/<name>`, interpreted with the `song-check` skill.
3. **Review.** `song-reviewer` audits against `structures/_shared/arrangement-rules.md`. Fix anything serious before he hears it.
4. **Present.** In a few lines: what the part is meant to do, what was left out, and anything the checks could not cover. Never say it sounds good.
5. **Gate.** He listens and approves, or gives notes. Notes change only the bars named, and keep what he liked (`rock-arranger` has the translation table).
6. **Redo, if asked.** `producer write <instrument> songs/<name> --redo` makes a new take (use `--seed` for a different one). It warns which later instruments were written against the old take: tell him, and redo those in order.

**Drums from the kit (optional).** To work from the Abbey Road grooves and fills, once per machine run `producer drum-index`. Then per song: `producer drums list --bpm <bpm> --energy <n>` for each kind of section, pick one groove per section, and write with `--section KEY=ID` (repeat for each section). Repeat sections of one groove get the next variant on their own; `--variant KEY=N` overrides, `--no-fill` drops fills. Files that use notes outside pads 36 to 51 appear only with `--extended`, and where they land in Maschine is unverified: say so when you suggest one. Sections you do not name still come from the reference song. Check as usual: picking one groove everywhere fails the density check.

What each instrument must satisfy:

| Instrument | Must satisfy | Checked by |
|---|---|---|
| Drums | Density follows energy. Fills only at phrase ends. A clear kick for the bass to lock to. | density check, reviewer |
| Bass | Chord bass note on beat 1 in at least 80% of bars. At least 40% of onsets within a sixteenth of a kick. | bass-on-root, bass-locks-to-kick |
| Keys | Above MIDI 48 when bass plays. Never doubles the bass root an octave up. | pitch check, reviewer |
| Guitar | Not in the same rhythm as the keys. Dynamics through keyswitches, pitch wheel and CC, not velocity. | reviewer |

Across all four: at least 90% of pitched notes in the key and mode, and no two different sections identical on paper.

### 7. Whole-song check (Gate G)
- **Do:** `producer check songs/<name>` on the finished song, then `song-reviewer` on the full arrangement: each section differs from the previous one in a named way, one lead per section, second occurrences change one thing, the final chorus differs from earlier ones in two ways, entrances are on section starts or marked pickups.
- **Exit:** he approves the whole song. Anything he does not like is fixed with the redo loop above, earliest cause first.

### 8. Finalize
- **Do:** into a **new** folder each time:

```sh
producer finalize songs/<name> --out ~/Music/Producer/<Name>
```

- **What it does:** moves the grid-perfect patterns off the grid using feel measured from human drum performances (default looseness 0.6, `--looseness 0` for grid plus push only), applies the song's push/pull, and makes the bass follow the kick's timing. Keys, guitar and bass use the drum statistics scaled down, which is an assumption.
- **Output:** `<name>-<section>-<instrument>.mid` per pattern, `<name>-song-sheet.json`, `<name>-setup.md` (sounds, scenes table in song order, import hints). Finalize never overwrites.

### 9. Maschine hand-off (Gate H)
With the `maschine-setup` skill:

```sh
producer import-plan songs/<name> --finalized ~/Music/Producer/<Name>
```

- **Output:** `<name>-import-plan.json`, the ordered scene, group, file and pattern-name steps.
- **Give him:** the sound to load per instrument, the file names, and the scene order.
- **Sounds:** Abbey Road 70s Drummer (kick 36, snare 38, closed hat 42, ride 51), Prime Bass, Hypha, Session Guitarist Strummed Acoustic 1 and 2, Electric Storm Deluxe, Electric Mint.
- **He imports.** A MIDI import onto a Sound replaces what was there, so say so before each one.
- **Status:** only screen control is verified. Drum import, bass import and names surviving Save are not yet run (`docs/maschine/spike.md`). Driving Maschine by screen control happens only if he asks and is at the machine, on a Save As copy.

### 10. Listen and iterate
- **He listens in Maschine and gives notes.** Quote his words, name the section and bars.
- **Change only what he names.** Redo the earliest affected instrument, then everything after it, then finalize into a **new** folder (for example `<Name>-r2`) and repeat from step 9.
- Save lasting preferences to memory only when he confirms them.

## When something goes wrong

| Problem | Do |
|---|---|
| Validator error | Fix it first. Nothing else runs until it passes. |
| A sanity check fails | Use the `song-check` table. Fix the earliest cause: drums, then bass, then keys, then guitar. |
| Wrong chords or key | Back to Gate B. Everything written after is out of date: redo in order. |
| He wants a new structure | Back to Gate A. Start a new song folder rather than reshaping the old one. |
| Structure needs mixed meter or a key shift | Say the engine cannot do it yet. Write one meter and key, or ask whether he wants the engine extended. |
| A part starts to resemble a known song | Change it. Feel and form may be borrowed, never notes. |
| Maschine step fails | Stop at the first failure, record what was observed, and report. Fallbacks: live record over the IAC bus, or the setup sheet only. He decides. |

## Definition of done
- Every instrument approved at its gate and the whole song approved at Gate G.
- `producer check` passes, and the reviewer has no serious findings.
- Finalized files exist in a new folder with the setup sheet and import plan.
- Alvaro has imported the patterns in Maschine and heard them. Until then the status is "files ready, Maschine behaviour unverified".
