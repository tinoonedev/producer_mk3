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
| 2. Drum file on Abbey Road | **partly observed** | 2026-12-17, Pulse-Forward song (not the Demo-Ballad files): kit loaded, 10 drum files imported, pattern lengths seen. See "Pulse-Forward run" below. | Kit loads and files import as patterns of the right length. Pad mapping and the ear check were **not** done. Not a pass. |
| 3. Bass file on Prime Bass | **partly observed** | Same run: 10 bass files imported on a Prime Bass-labelled preset. | Files import and set pattern length. Keyboard view, pitch range and the ear check were **not** done. Not a pass. |
| 4. Pattern and Scene names survive Save | **partly observed** | Same run: scene names and pattern names set, project saved twice. | Scene names set (10 of 10) and pattern names set (30 of 30), both by background control. Names were read back in the open project only. Close and reopen was **not** done, so survival across reopen is unproven. Not a pass. |

An earlier attempt the same day, in a session with no computer-use tools, failed at check 1; it is in the git history (`35712c1`).

### Check 1 evidence (2026-12-17)

Screenshots are in the Claude session's tool-results folder, `/Users/tino/.claude/projects/-Users-tino-Desktop-producer-mk3/8715c882-76a4-46e9-b54d-8a686d8f7fc6/tool-results/`. That folder is not in this repo and may be cleaned up. File names:

- `mcp-computer-use-blob-1797503730649-fpdvj1.jpg`: Maschine window, background capture, Welcome dialog open.
- `mcp-computer-use-blob-1797503744777-nivtot.jpg`: full-screen capture, same state.
- `mcp-computer-use-blob-1797503750014-m9kjb4.jpg`: pointer moved onto the dialog's Close control; cursor readout (1032, 115) matched the target; no visible hover state.
- `mcp-computer-use-blob-1797503764947-lp1jz4.jpg`: after a plain `left_click` on Close; dialog still open.
- `mcp-computer-use-blob-1797503788597-78cnf7.jpg`: after `mouse_move`, then `left_mouse_down` and `left_mouse_up` on Close; dialog closed.
- `mcp-computer-use-blob-1797503796111-8inehy.jpg`: pointer over the metronome for 2 s; no tooltip appeared.

### Pulse-Forward run (2026-12-17)

Observed while driving Maschine 3 with the background `app_*` tools (the screenshot frame was 1512x809). Source: `~/Music/Producer/Pulse-Forward` (30 files from `producer finalize`). Nothing here was judged by ear.

- **Plain clicks worked** with the background `app_*` tools. The `mouse_move`, `left_mouse_down`, `left_mouse_up` pattern was not needed there.
- **Import:** double-clicking a `.mid` in the Files browser imports it as a new pattern on the selected Sound or Group, in the next free slot. No drag was needed. Clicking a lower empty slot still fills the first free slot, so pattern numbers in a Group follow import order. File names do not carry over: patterns stay "Pattern N".
- **Wrong target:** one double-click on a folder opened it and the second click imported a bass file onto the drum kit. Edit > Undo removed it.
- **Layout:** Abbey Road "AR70s Open Kit Full" loaded on Group A1. Group B1 got the Prime Bass "Alternative Bass (Melody)" preset and Group C1 the Electric Storm "Dark Empire (Melody)" preset. Both plugin labels are truncated ("Session..me Bass", "Session..Deluxe"), so which plugin they are is not confirmed. Group C1 holds the 10 guitar patterns.
- **Scenes:** selecting a scene and then importing sets which pattern each Group plays in that scene. Spot checks of scenes 3, 4 and 9 showed the expected patterns in all three Groups.
- **Pattern length:** outro bass and outro guitar imported as 7 bars (the files are 8 bars; their last note starts a few ms before bar 8). Typing 8 in the Length field fixed both. The drums were 8 bars.
- **Names:** a scene tab renames after a select click and two double-clicks (the first double-click did not open the field). Typing into a tab that is not in edit mode sends shortcuts: it started playback once and changed the editor grid label. Check the field is open before typing. Double-clicking a pattern slot did not open a name field, and a right-click is refused by the background tool. A pattern renames by selecting its slot, then double-clicking the pattern name in the Pattern Editor header (about x 470, y 421 in the 1512x809 frame); it opened on the first try each time. All 30 were set this way as `pulse-forward-<section>-<instrument>`. Slot labels in the grid are truncated, so check names in the header. Bass slot 7 holds the chorus (import order), and slot 7 read back correctly.
- **Saving:** File > Save As opens a sheet that blocks background clicks, because the target folder cannot be read. It needed full-screen control, and a held press (`left_mouse_down`) is refused while the sheet is open. A single `left_click` on the folder row worked on the second try. The sheet first opened in another folder, so check the folder pop-up before Save. Saved as `Pulse-Forward.mxprj` (8.6 MB) next to the MIDI files.
- **Not checked:** pad mapping, Keyboard view and bass pitches, keyswitch collisions, guitar sound, anything by ear, and reopening the saved project.

### Caveats for checks 2 to 4

- A plain `left_click` did not register once. `mouse_move` followed by `left_mouse_down` and `left_mouse_up` did. Use that pattern for clicks, and expect drag-and-drop to need it too (not yet tested).
- The pointer was displaced once between two actions, and the tool refused the next press. Cause unknown (the user or Maschine). Keep hands off the mouse during full-screen steps.
- Full-screen tools fail while a background hold exists: call `app_release` for Maschine first. Taking the screen hid VS Code, Chrome and Safari, which are not in the allowlist.
- Maschine 3 was not running at the start. After `open_application` it took about 10 s before its window appeared, as an empty "New Project" with a modal Welcome dialog. Close it first. "Don't show this again" was left unticked.

## After the spike

Report the table to the user. If all four pass, the next plan builds the template and the driver. If check 1 fails, the options are the live-record route over the IAC bus or the setup sheet only, and the user decides.
