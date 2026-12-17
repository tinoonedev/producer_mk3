# Maschine layer (sub-project 3): design

Refines the "Maschine layer" of [2026-12-16-producer-mk3-design.md](2026-12-16-producer-mk3-design.md). Parts 1 (library) and 2 (engine) are done; this is part 3.

## Intent

The user only supervises. After `producer finalize`, a ready-to-play Maschine 3 project should exist: one Scene per song section, each instrument's pattern in its Group, every Pattern and Scene named after the engine's file names. The user watches, then judges by ear.

## Goals

- A named, scene-laid-out Maschine project per song, built from one approved template.
- The setup sheet stays the fallback: if driving Maschine fails, the user still has named files and `<slug>-setup.md`.
- Every claim about Maschine behaviour is backed by evidence from this machine (screenshot, file, or the user's ears), never assumed.

## Non-goals

- Controlling the MK3 hardware, or any Maschine scripting API (none exists).
- Writing `.mxprj` files directly. The format is proprietary binary; generating it risks corrupt projects and breaks on updates.
- Judging the mix. The template's sound and levels are the user's ears' call.

## Constraints

- macOS, Maschine 3.5.0 standalone, MK3. Maschine must stay open and visible while it is driven (the user confirmed).
- Standing sounds only: Abbey Road 70s Drummer, Prime Bass, Hypha, Session Guitarist Strummed Acoustic / Electric Storm / Electric Mint.
- Prior evidence (zenoband, 15 Dec 2026): dragging a drum file onto the Pattern Editor grid lands kick on pad 1, snare on pad 2, hat on pad 5 by pad number; a bass file onto Prime Bass lands in the low bass range and sounded right. Not verified: Abbey Road kit loading, guitar and keys import, name-setting.
- Actions outside the Maschine window, deletes, and edits to the user's template or existing projects are out of bounds. The driver works only on a Save As copy.

## Approaches

| | What | Verdict |
| --- | --- | --- |
| **1. UI driving** | Drive Maschine's window (mouse and keyboard) on a template copy: drag files in, rename Patterns and Scenes, build Scenes. Screenshot-check each step. | **Chosen.** The only route that also sets names. |
| 2. Live record over IAC | Play patterns over MIDI while Maschine records into the right slot. | Fallback if names can be set some other way, or UI driving proves too fragile. Real-time (about 20 min per song), no names. |
| 3. Write the project file | Reverse-engineer `.mxprj`. | Rejected: high risk, no safety net. |

The user chose by saying "i only supervise" and confirming Maschine stays visible.

## Design

### Step 0: the spike (before anything else is built)

On a copy of an existing project, prove in order, stopping at the first failure and reporting it:

1. I can see and control the Maschine window (screen capture and mouse/keyboard are actually available to me).
2. One drum file lands on the Abbey Road Sound's pads correctly (pad numbers, then ears).
3. One bass file lands on Prime Bass in range.
4. A Pattern and a Scene can be renamed through the UI, and the names survive Save.

If step 1 is not possible in this environment, the design falls back to approach 2 or the setup sheet, and the user decides.

### Template

Built once with the user from their best existing project (candidates in `~/Documents/Native Instruments/Maschine 3/Projects`): four Groups (Drums, Bass, Keys, Guitar) with the standing sounds, bus FX, levels. The user approves it by ear. It is never edited by the driver.

### Import plan

`producer` gains a command that writes `<slug>-import-plan.json` beside the finalize output: an ordered list of steps `{scene, scene_name, group, instrument, file, pattern_name}`, one per file, in scene order. The plan is pure data and fully testable offline.

### Driver

A supervised procedure (a Claude Code skill that reads the plan): Save As the template to `<slug>.mxprj`, then per step select the Group and Scene, import the file, rename the Pattern, rename the Scene. After each step a screenshot is compared with what the plan expects; any mismatch stops the run and asks the user. Save at the end.

### Verification

Offline tests cover the plan (names match files, order follows the structure). Maschine behaviour is covered only by the spike's screenshots and the user's ears, and the setup sheet's "not yet verified" note is updated only for what the spike proves.

## Left to the builder

Exact UI paths and shortcuts, how the driver detects a mismatch, and the plan file's final field names. Settle these in the spike and record them in the plan.
