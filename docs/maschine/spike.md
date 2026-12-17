# Maschine spike

Purpose: find out, on this Mac, whether the engine's finalized MIDI can be put into Maschine 3.5.0 by driving its window, before anything bigger is built. See [the design](../superpowers/specs/2026-12-17-maschine-layer-design.md).

## Rules

- Run with the user at the machine and Maschine open and visible. Ask before the first action that touches the Maschine window.
- Work only on a **Save As copy** of an existing project (name it `Spike - <date>.mxprj`). Never edit or save over the original.
- Do not leave the Maschine window, and do not delete anything.
- Do the checks in order. **Stop at the first failure**, record it, and report. Do not improvise past it.
- Record only what was observed. "Looks right" without evidence stays `not run` or `failed`.

## Test files

Use the Demo-Ballad output (`~/Music/Producer/Demo-Ballad`, or a fresh `producer finalize`): `demo-ballad-verse-a-drums.mid` and `demo-ballad-verse-a-bass.mid`.

## Checks

1. **Screen control.** Take a screenshot of the Maschine window; move the pointer over a named control and confirm by a second screenshot. Evidence: both screenshot paths. Fail if I cannot capture the screen or move the pointer here.
2. **Drum file on the Abbey Road Sound.** Load Abbey Road 70s Drummer in the Drums Group (Open Kit first). Drag the drum file onto the Pattern Editor grid. Evidence: screenshot with the notes on pads (earlier zenoband finding to compare against: kick pad 1, snare pad 2, closed hat pad 5), then the user's ear on the loop. Fail if the kit does not load, notes land on other pads, or it sounds wrong.
3. **Bass file on Prime Bass.** Load Prime Bass in the Bass Group. Drop the bass file on the Sound's name in the Sound list. Evidence: screenshot of the notes in Keyboard view in the low bass range, then the user's ear. Fail if pitches are out of range or the notes are missing.
4. **Names.** Rename the drum Pattern to `demo-ballad-verse-a-drums` and the Scene to `02 verse-a`; save; close and reopen the copy. Evidence: screenshots before closing and after reopening. Fail if either name is lost or cannot be set.

## Results

| Check | Status | Evidence | Verdict |
| --- | --- | --- | --- |
| 1. Screen control | **failed** | Tool search for computer-use tools returned none in this session; an earlier System Events probe via osascript hung on what looked like a permission prompt and was killed. No screenshot or pointer control obtained. | Cannot drive Maschine from this session. Checks 2 to 4 not attempted (stop rule). |
| 2. Drum file on Abbey Road | not run | | |
| 3. Bass file on Prime Bass | not run | | |
| 4. Pattern and Scene names survive Save | not run | | |

## After the spike

Report the table to the user. If all four pass, the next plan builds the template and the driver. If check 1 fails, the options are the live-record route over the IAC bus or the setup sheet only, and the user decides.
