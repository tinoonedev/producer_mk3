---
name: maschine-setup
description: Get finalized MIDI into Maschine 3 / MK3: sounds to load, import steps, pattern and scene names, and the import plan. Use when finalizing a song, running `producer import-plan`, asking how to import, or when the user wants Maschine driven by screen control.
---

# Maschine setup

## Status first
Nothing is verified yet beyond screen control. `docs/maschine/spike.md` records it: check 1 (screen control) passed with caveats, and checks 2 to 4 (drum import, bass import, names surviving Save) are **not run**. Read that file before any Maschine step. Label every claim here as unverified until a check records evidence.

## Hand-off (no screen control needed)
1. `producer finalize songs/<name> --out ~/Music/Producer/<Name>`: a new folder each time.
2. `producer import-plan songs/<name> --finalized <that folder>` writes the ordered scene/group/file/pattern-name steps.
3. Give Alvaro: the sounds to load per instrument, the file names, and the scenes table in song order from `<song>-setup.md`.

Sounds: Abbey Road 70s Drummer (kick 36, snare 38, closed hat 42, ride 51; earlier zenoband finding: kick pad 1, snare pad 2, closed hat pad 5), Prime Bass, Hypha, Session Guitarist Strummed Acoustic 1 and 2, Electric Storm Deluxe, Electric Mint. Guitar engines ignore velocity.

## Rules
- A MIDI import onto a Sound replaces what was there. Say so before each import.
- Names come from the engine: `<song>-<section>-<instrument>`. Scenes are numbered in song order, for example `02 verse-a`.
- Never touch his projects, sounds or earlier exports.

## Driving Maschine (only if he asks, and he is at the machine)
Follow `docs/maschine/spike.md` exactly:
- Work only on a Save As copy named `Spike - <date>.mxprj`.
- Do checks in order, stop at the first failure, record only what was observed with screenshot evidence.
- Ask before the first action that touches the Maschine window. Keep hands off the mouse during full-screen steps.
- Click and screen-capture quirks found so far are in the caveats of `docs/maschine/spike.md`. They depend on the tool: a plain click failed once, and press-and-release worked.
- Maschine takes about 10 s to open, with a Welcome dialog to close first.
- Drag-and-drop is untested.
- If checks fail, the fallback options are live record over the IAC bus, or the setup sheet only. He decides.
