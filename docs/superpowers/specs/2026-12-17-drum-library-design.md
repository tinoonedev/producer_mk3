# Drum library from the Abbey Road 70s Drummer kit: design

Date: 2026-12-17. Status: draft for Alvaro's approval. First of three instrument libraries (drums, then bass, then keys); bass and keys get their own designs afterwards. Calls marked **(my call)** are mine; everything else Alvaro decided in conversation.

## Intent

Alvaro builds a song in Maschine by making sections, giving each section a Scene, and putting one pattern per instrument in each Scene. He starts with drums. Today `producer write drums` can only retarget one of three pilot songs' patterns, so every song's drums come from three sources. This adds a library of real grooves and fills from the kit he already plays (Abbey Road 70s Drummer), so he can pick a drum pattern per section by name, as he already can for guitar, and ask for more variants of any pick.

## Goals

- List and choose drum grooves and fills from the kit's own MIDI (2,000 files on his Mac).
- Pick one groove per section: `producer write drums songs/x --section verse-a=<id>`. A section with no pick keeps today's behaviour.
- Ask for another variant of a pick (`--variant N`): the same groove with small seeded changes, so a second verse or chorus is "the same part with one change".
- Fills at phrase ends, taken from the same groove set as the groove.
- The output stays one file per section and instrument, so finalize, the import plan and the setup sheet do not change shape.
- Keep the kit's human feel. These files are already played by a human.

## Non-goals

- No MIDI from the kit, and nothing derived from it, is committed to the repo.
- No new drum notes, kits or sounds. The standing sound is Abbey Road 70s Drummer (Open Kit first).
- No bass or keys library here. They come next, one design each, and will reuse the kick and snare positions this index records.
- No mixed meter. Songs stay in one x/4 meter. 5/8 files are not indexed.
- No claim that any pattern works or sounds right in Maschine (rule 5).

## Anti-goals

- A pick that silently changes notes, or writes outside a new song folder.
- Reading the kit folder in tests, or writing into it.
- Files the engine writes that Maschine would place on pads nobody verified, without saying so.
- Publishing NI's content by pushing it (see "Copying the kit into the repo").

## Constraints

- Rule 3: take the feel and form, never songs. Several set names echo famous songs; the index keeps the kit's names as labels only and builds ids from style and numbers.
- Rule 6: never touch his Maschine projects, sounds or earlier exports. The kit folder is read-only.
- The kit folder is `/Users/Shared/Abbey Road 70s Drummer Library/MIDI Files` (already recorded in the engine design). The path is a setting with that default, not a literal in code.
- Engine MIDI is 480 ticks per beat. Kit files are 96.
- The validator currently allows drum notes 36, 38, 42, 49, 51 only (`DRUM_NOTES`, `NOTE_RANGES["drums"]` in `src/producer/validate.py`).
- The repo has a GitHub remote (`origin`, `tinoonedev/producer_mk3`). Whether it is public was not checked.
- Existing songs and the 216 passing tests must keep passing.

## What the kit contains (measured 2026-12-17, read-only)

- Two kits, `Open Kit` and `Tight Kit`. In a sample of 200 files, 182 were byte-identical across the kits. Index `Open Kit` only: 1,000 files, 750 grooves and 250 fills.
- Styles and sets: Funk 15, Hard Rock 15, Disco 10, Progressive Rock 5, Reggae-Ska 5. A set is one feel at one tempo, named like `06 Coopa 112BPM`. Each set has about 15 grooves and 5 fills.
- File names are `NN <subdivision> <voices>.mid`, for example `01 8th Hat Both.mid`, `14 8th Ride.mid`, `16 Fill.mid`.
- Grooves are 2 bars of 4/4; fills are 1 bar. Files end at the last note (grooves at 7.5 to 7.9 beats, fills at about 3.75), not on a bar line.
- Meters: 4/4 for nearly all; a few Prog Rock files are 7/4 and 5/4, and 16 are 5/8.
- No tempo event. The tempo is only in the folder name.
- Notes: kick 36, snare 38, closed hat 42, ride 51 are the most common, as the standing map says. The files also use many other notes: 44, 46 (pedal and open hat), 43, 45, 47 (toms), 53 (ride bell), and 60 to 68, 76 to 81, 87 to 101 and 27 to 34, which look like hat, ride and snare articulations. A `Hat Both` groove plays its hat on 92 and 97, not 42.
- **Only 111 of 750 grooves and 54 of 250 fills use notes 36 to 51 alone.** The rest need notes outside the 16-pad range, and where those land in Maschine is unverified.

## Approaches

| | What | Verdict |
| --- | --- | --- |
| **A. Index in place, generate variants at write time** | A command scans the kit folder and writes metadata only (`patterns/drums/index.json`). `write drums` reads the chosen file from the kit folder, applies the seeded variant, and writes the converted copy into the (git-ignored) song folder. | **Chosen.** Alvaro chose index-in-place; variants follow from it because they need only the source file and a seed. |
| B. Copy the kit into the repo, then derive variants | Portable and offline. | Not chosen. A variant of an NI groove is still NI-derived, so committing a bank is the same publishing risk as committing the originals. See below. |
| C. Re-author archetypes | Like the guitar library. | Rejected: loses the human performances he asked to work with. |

### Copying the kit into the repo

Variants do not need a copy in git: they are computed from the kit file and a seed each time, so the same inputs always give the same notes. The only gain from a copy is working without the kit installed, and the risk is publishing NI's patterns if the repo is pushed or public. If a browsable offline bank is wanted later, it goes in a git-ignored folder (`patterns/drums/bank/`, added to `.gitignore`), never in a commit. **(my call, for Alvaro to confirm)** The licence terms were not checked.

## Design

### The index (`patterns/drums/index.json`, committed)

Built by `producer drum-index [--kit-dir PATH] [--out patterns/drums/index.json]`. Refuses to overwrite an existing file; the old file is moved aside by hand. One entry per Open Kit file:

| Field | Meaning |
| --- | --- |
| `id` | `<style-slug>-<set number>-<file number>`, for example `hard-rock-06-01`. Stable: built from folder and file numbers only. |
| `kind` | `groove` or `fill` (file name contains `Fill`). |
| `style`, `set`, `set_label` | The style folder, the set number, and the kit's own set name, used only for display. |
| `bpm` | From the set folder name (the kit's tempo). |
| `meter` | Beats per bar from the file's time signature; files that are not x/4 are left out. |
| `bars` | Whole bars: the bar that holds the last note-on, counting from 1. |
| `label` | The file name without the number, for example `8th Hat Both`. |
| `notes` | Sorted list of notes used. |
| `pad_safe` | True when every note is in 36 to 51. |
| `density` | Note-ons per bar. |
| `kick_steps`, `snare_steps` | Sixteenth positions (0 to 15 per bar) holding a kick or snare, for later use by the bass and keys libraries. |
| `file` | Path relative to the kit folder, so the index works on any machine that has the kit. |

The index file holds file and set names and numbers taken from the kit and no MIDI. **(my call)** It is committed so skills and tests can browse it without the kit installed.

### Looking and picking

- `producer drums list [--style S] [--bpm N] [--energy N] [--kind groove|fill] [--extended]` prints candidates: id, set label, tempo, label, density. Sorted by closeness to `--bpm` (default: within 15%, `--any-tempo` shows all) and, with `--energy`, by density against the energy. Writes nothing.
- `producer write drums songs/x --section KEY=ID` (repeatable) and `--pattern ID` for every section, mirroring guitar. `--fill KEY=ID` overrides the fill; otherwise the fill is chosen from the same set as the groove, by the song seed.
- **Only `pad_safe` files are listed and accepted by default.** `--extended` allows files with notes outside 36 to 51 and prints a warning that their placement in Maschine is unverified. **(my call)** This follows from the spike: check 2 (drum file onto the Abbey Road Sound) has not been run. Once it passes, the default can widen. At first, 165 of the 1,000 files are available.
- A section with no pick is written as today (retarget and vary from the reference song). A pick on a song whose meter is not the file's meter is refused with the meter in the message.
- A pick is only accepted for `drums`; guitar picks keep their own option.

### Variants

- `--variant KEY=N` (or `--variant N` for every picked section). `0` is the kit's file as played. `1` and up are the same groove with small seeded changes. Unlimited: any N works, and the same song seed, id and N always give the same notes.
- The changes, all small and none touching the kick/snare backbone on beats 1 and 3 or 2 and 4 **(my call)**: drop one hat or ride hit that is not on a beat; add one soft ghost snare on a free sixteenth; add a kick pickup on the last eighth; swap the fill for another from the same set. At most two per bar, never in the section's first bar, so the groove is still recognisably itself. Only the kick (36), snare (38), closed hat (42) and ride (51) are touched; every other note, including any extended articulation, is left exactly as played. This reuses the rules in `_vary_drums` in `src/producer/generate.py`, applied to the converted notes.
- Added notes take a small off-grid offset drawn from the learned feel profile, so they sit with the human notes around them. Existing kit notes are never moved.
- **(my call)** A second occurrence of a section (`verse-b` after `verse-a`) takes the next variant number by default, which gives the arrangement rule "second occurrences change one thing". With no `--variant`, a section's default is the number of earlier sections in the song that use the same groove id (0 for the first). An explicit `--variant` always wins.
- The pick and variant numbers are recorded in the song sheet.

### Turning a kit file into a section

1. Read the file (96 ticks per beat), convert to 480 and keep every note's start, length and velocity unchanged. Keep the human timing.
2. The groove's own bar count is the index `bars`. Tile it to fill the section; an odd final bar plays the groove's first bar. A section of one bar is refused.
3. **Fills (my call):** replace the last bar of the section with a fill, and the last bar of every 8 bars inside a longer section. A section of fewer than 4 bars, or of energy 1, gets no fill (restraint). `--no-fill` turns them off. The fill file is one bar; its end is padded to the bar line.
4. Apply the variant, then tidy overlapping same-pitch notes with the existing `tidy`.
5. The section's file is written by the existing `write_pattern` with the song's tempo and meter, so the validator's length, tempo and meter checks hold.
6. The chosen ids, variant numbers and whether `--extended` was used are recorded in the song sheet under `sheet.drum_patterns` (section key to groove id, fill id, variant, extended), as guitar does with `guitar_patterns`.

### Validator and checks

- Drums accept the whole pad range 36 to 51 (not only 36, 38, 42, 49, 51). **(my call)** This is needed even for `pad_safe` files, which use 37, 39 to 41, 43 to 48, 50.
- With `--extended`, notes outside 36 to 51 are allowed only in sections whose drums were picked with it (recorded in `sheet.drum_patterns`). A song with such notes and no record of them still fails validation.
- The existing sanity checks run unchanged. Bass still locks to the kick (note 36 is the kick in every kit file).

### Feel at finalize

- Sections whose drums came from the library are not humanized again: finalize writes their drums with looseness 0, so only the song's push or pull is applied. **(my call)**
- The bass must still follow the kick. For those sections the "kick offsets" the bass copies must be the kick's real deviation in the file, not zero. The builder decides how to measure it (against the sixteenth grid is the obvious way). Test: with a library groove whose kick is late, a bass note on that kick moves with it.
- Keys and guitar are unchanged.

### Docs and skills

Update `README.md` (commands), `docs/workflow.md` (the drums step: list, pick, write), the `producer` and `rock-arranger` skills (how to suggest and read a pick, never saying it sounds good), `docs/library-authoring.md` if it lists drum notes, and the spike so check 2 also covers extended notes.

## Tests

Offline and fast, using a small fake kit built in `tmp_path` with the real folder layout and names. No test reads `/Users/Shared`, and one test asserts the kit folder is never written. Cover:

- Index: ids stable and unique; `kind`, `bpm`, `bars`, `pad_safe`, `kick_steps` right; 5/8 and non-x/4 files left out; Tight Kit ignored; refuses to overwrite.
- Pick: converts 96 to 480 ticks; keeps timing; tiles 2-bar grooves into 4, 8, 12 and 3-bar sections; fill placement and `--no-fill`; unknown id, wrong meter, one-bar section and non-`pad_safe` without `--extended` each give a clear error.
- Variants: variant 0 equals the source notes; the same inputs give identical bytes; different N differ; the first bar and the backbone are untouched; kit notes keep their timing.
- Sheet: `drum_patterns` recorded; `--redo` re-reads the picks.
- Validator: pad range widened; extended notes rejected without a record.
- Finalize: library drums are not jittered; push still applies; bass follows the real kick.
- CLI: missing kit folder, unreadable index, bad `KEY=ID`.
- One optional smoke test that runs `drum-index` on the real kit and is skipped when the folder is missing.

The 216 existing tests must still pass, and `producer check` must still pass on `songs/demo-ballad`.

## Left to the builder

The exact index schema names; how the kit's kick deviation is measured; the ranking formula in `drums list`; how the seed for fill choice and variants is drawn so it stays stable per section; the wording of errors and warnings.

## Open for Alvaro

- Default to `pad_safe` files only until check 2 of the Maschine spike has been run and passed. If you would rather have all 1,000 files from day one and judge by ear, say so and `--extended` becomes the default.
- Variants are generated, not stored. Say if you want an offline bank in a git-ignored folder as well.
