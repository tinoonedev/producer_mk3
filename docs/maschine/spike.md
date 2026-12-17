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
2. **Drum file on the Abbey Road Sound.** Load Abbey Road 70s Drummer in the Drums Group (Open Kit first). Drag the drum file onto the Pattern Editor grid. Evidence: screenshot with the notes on pads (earlier zenoband finding to compare against: kick pad 1, snare pad 2, closed hat pad 5), then the user's ear on the loop. Fail if the kit does not load, notes land on other pads, or it sounds wrong. Then repeat once with a kit groove written with `producer write drums ... --section verse-a=<id>`, and once more with one `--extended` file (pick it from `producer drums list --extended`, marked `extended`). Evidence for the extended file: which notes the file uses (`notes` in `patterns/drums/index.json`), and the pad or articulation each lands on. Record only what was observed.
3. **Bass file on Prime Bass.** Load Prime Bass in the Bass Group. Drop the bass file on the Sound's name in the Sound list. Evidence: screenshot of the notes in Keyboard view in the low bass range, then the user's ear. Fail if pitches are out of range or the notes are missing.
4. **Names.** Rename the drum Pattern to `demo-ballad-verse-a-drums` and the Scene to `02 verse-a`; save; close and reopen the copy. Evidence: screenshots before closing and after reopening. Fail if either name is lost or cannot be set.

## Results

| Check | Status | Evidence | Verdict |
| --- | --- | --- | --- |
| 1. Screen control | **passed, with caveats** | Screenshots and pointer readouts from 2026-12-17, listed under "Check 1 evidence" below. | Screen capture and clicking work on this Mac (computer use, Maschine 3 granted at tier full). Pointer position was confirmed by the cursor readout and by the click's effect, not by a visible cursor or hover state in a screenshot. Caveats below. |
| 2. Drum file on Abbey Road | not run | | |
| 3. Bass file on Prime Bass | not run | | |
| 4. Pattern and Scene names survive Save | not run | | |

An earlier attempt the same day, in a session with no computer-use tools, failed at check 1; it is in the git history (`35712c1`).

### Check 1 evidence (2026-12-17)

Screenshots are in the Claude session's tool-results folder, `/Users/tino/.claude/projects/-Users-tino-Desktop-producer-mk3/8715c882-76a4-46e9-b54d-8a686d8f7fc6/tool-results/`. That folder is not in this repo and may be cleaned up. File names:

- `mcp-computer-use-blob-1797503730649-fpdvj1.jpg`: Maschine window, background capture, Welcome dialog open.
- `mcp-computer-use-blob-1797503744777-nivtot.jpg`: full-screen capture, same state.
- `mcp-computer-use-blob-1797503750014-m9kjb4.jpg`: pointer moved onto the dialog's Close control; cursor readout (1032, 115) matched the target; no visible hover state.
- `mcp-computer-use-blob-1797503764947-lp1jz4.jpg`: after a plain `left_click` on Close; dialog still open.
- `mcp-computer-use-blob-1797503788597-78cnf7.jpg`: after `mouse_move`, then `left_mouse_down` and `left_mouse_up` on Close; dialog closed.
- `mcp-computer-use-blob-1797503796111-8inehy.jpg`: pointer over the metronome for 2 s; no tooltip appeared.

### Caveats for checks 2 to 4

- A plain `left_click` did not register once. `mouse_move` followed by `left_mouse_down` and `left_mouse_up` did. Use that pattern for clicks, and expect drag-and-drop to need it too (not yet tested).
- The pointer was displaced once between two actions, and the tool refused the next press. Cause unknown (the user or Maschine). Keep hands off the mouse during full-screen steps.
- Full-screen tools fail while a background hold exists: call `app_release` for Maschine first. Taking the screen hid VS Code, Chrome and Safari, which are not in the allowlist.
- Maschine 3 was not running at the start. After `open_application` it took about 10 s before its window appeared, as an empty "New Project" with a modal Welcome dialog. Close it first. "Don't show this again" was left unticked.

## After the spike

Report the table to the user. If all four pass, the next plan builds the template and the driver. If check 1 fails, the options are the live-record route over the IAC bus or the setup sheet only, and the user decides.
