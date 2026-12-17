# Drum Library Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Pick drum grooves and fills per section from the Abbey Road 70s Drummer kit's own MIDI, with seeded variants, without copying any kit MIDI into the repo.

**Architecture:** `drumkit.py` scans the kit folder into a metadata index and lists candidates. `drumpicks.py` turns a chosen kit file into a section (tile, fill, variant). `write_instrument` takes a `DrumChoices` and records the picks in `sheet.drum_patterns`. The validator accepts the 16-pad range, and finalize leaves library drums un-jittered while the bass still follows the real kick.

**Tech Stack:** Python 3.10+, `mido`, `pytest`, existing `producer` package (`authoring.Note`, `read_pattern`, `write_pattern`, `tidy`, `feel.humanize_notes`).

**Spec:** `docs/superpowers/specs/2026-12-17-drum-library-design.md`

## Global Constraints

- Run `source .venv/bin/activate` before `pytest` or `producer`. All 216 existing tests must pass at the end of every task.
- The kit folder (`/Users/Shared/Abbey Road 70s Drummer Library/MIDI Files`) is read-only. No test reads it. The default path is a constant, never a literal elsewhere.
- No kit MIDI, and nothing derived from it, is committed. Only `patterns/drums/index.json` (metadata) is.
- Engine MIDI is 480 ticks per beat; kit files are 96. `read_pattern` returns beats, so no manual tick math.
- Index `Open Kit` only. Keep only files with an x/4 time signature. Notes in 36 to 51 are `pad_safe`; others need `--extended`.
- Meter must match the song's. Grooves are 2 bars, fills 1 bar. A section of one bar is refused.
- Rule 5: no message, doc or test name says a part sounds good or works in Maschine.
- AGENTS rule 2: commit steps run only after Alvaro says yes. One yes at the start can cover all of them.
- Commit messages end with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Style: short plain sentences. Error messages name the fix.

## Review Focus

Failure modes the spec implies but a straight reading would miss. Each has a test in the task named.

1. The kit folder is missing when `write drums` runs: a clear error, no files written, `song.json` unchanged (Task 6).
2. The index names a file the kit no longer has: same outcome (Task 6).
3. Sections of 1, 3 and 12 bars: 1 is refused, 3 and 12 tile and end on the right bar (Task 4).
4. A 3/4 or 5/4 song with a 4/4 groove: refused with both meters in the message (Task 6).
5. A kit file with overlapping same-pitch notes still passes `producer check` (Task 4 and Task 6).

## File Structure

- Create `src/producer/drumkit.py`: index build, save, load, list.
- Create `src/producer/drumpicks.py`: `DrumChoices`, tiling, fills, variants.
- Modify `src/producer/validate.py`, `generate.py`, `finalize.py`, `cli.py`.
- Create `tests/kit_fixture.py` (fake kit builder), `tests/test_drumkit.py`, `tests/test_drumpicks.py`, `tests/test_drum_write.py`, `tests/test_drum_finalize.py`, `tests/test_drum_cli.py`. Modify `tests/test_validate.py`.
- Create `patterns/drums/index.json` (generated in Task 9). Update docs and skills (Task 9).

---

### Task 1: Validator accepts the 16-pad range and recorded extended notes

**Files:**
- Modify: `src/producer/validate.py` (`DRUM_NOTES`, `validate_song_dir`, `_check_midi`)
- Modify: `tests/test_validate.py:81` (the test uses note 40 as the bad drum note; use 60)

**Interfaces:**
- Produces: `DRUM_NOTES = frozenset(range(36, 52))`. `_check_midi(path, label, song, bars, inst, extended: bool = False)`. The sheet contract used by later tasks: `sheet["drum_patterns"][section_key] = {"groove": str, "fill": str | None, "variant": int, "extended": bool}`. A section whose record has `extended: true` may use any drum note.

- [ ] **Step 1: Write failing tests** in `tests/test_validate.py`: `test_drums_accept_the_whole_pad_range` (notes 37 and 43 pass), `test_drum_note_outside_the_pad_range_is_rejected_without_a_record` (note 60 gives an error containing `out of range`), `test_extended_record_allows_notes_outside_the_pad_range` (after writing `sheet.drum_patterns.verse = {"groove": "x", "fill": None, "variant": 0, "extended": True}` into `song.json`, note 60 passes), and `test_extended_record_only_covers_its_own_section`.
- [ ] **Step 2: Run** `pytest tests/test_validate.py -v`. Expect the four new tests to fail.
- [ ] **Step 3: Implement.** `validate_song_dir` reads the raw `song.json` and passes `extended=True` to `_check_midi` for drum files in sections whose record says so. In `_check_midi`, drums fail only when the pitch is not in `DRUM_NOTES` and `extended` is false.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass (216 plus the new ones).
- [ ] **Step 5: Commit** `feat: drum validator accepts the 16-pad range`.

### Task 2: Index the kit

**Files:**
- Create: `src/producer/drumkit.py`, `tests/kit_fixture.py`, `tests/test_drumkit.py`

**Interfaces:**
- Produces:
  - `class KitError(ValueError)`
  - `DEFAULT_KIT_DIR = Path("/Users/Shared/Abbey Road 70s Drummer Library/MIDI Files")`, `DEFAULT_INDEX = Path("patterns/drums/index.json")`
  - `build_index(kit_dir: Path, kit: str = "Open Kit") -> dict` returning `{"kit": str, "entries": list[dict], "skipped": list[{"file": str, "reason": str}]}`; entries sorted by id.
  - `save_index(index: dict, path: Path) -> None` (raises `FileExistsError` if `path` exists), `load_index(path: Path) -> dict` (raises `KitError` naming the path if unreadable or not an index).
  - Entry fields exactly: `id, kind, style, set, set_label, bpm, meter, bars, label, notes, pad_safe, density, kick_steps, snare_steps, file`.
  - `tests/kit_fixture.py`: `make_kit(root: Path) -> Path`.

The fixture builds this tree with `mido` at 96 ticks per beat, no tempo event, files ending at their last note, plus a `README.txt` that must be ignored:

| File (under `Open Kit/`) | Content |
| --- | --- |
| `02 Hard Rock/06 Coopa 112BPM/01 8th Hat Closed.mid` | 2 bars 4/4; kick on beats 0, 2, 4, 6; snare on 1, 3, 5, 7; hat 42 every half beat; last note 7.5 |
| `.../02 8th Hat Both.mid` | kick, snare, and hats on 92 and 97 |
| `.../03 8th Ride.mid` | kick, snare, ride 51 held 2 beats and struck again at beat 1 (same pitch overlap) |
| `.../16 Fill.mid`, `.../17 Fill.mid` | 1 bar: snare 38 and toms 43, 45, 47 up to beat 3.75 |
| `.../18 Fill.mid` | 1 bar with a note 60 |
| `01 Funk/01 Midtime 107BPM/01 16th Hat Closed.mid`, `.../16 Fill.mid` | 2 bars and 1 bar, standard notes |
| `04 Progressive Rock/03 Magma 123BPM 7-4/01 8th Hat Closed.mid` | 2 bars of 7/4 |
| `05 Reggae - Ska/01 Downbeat 78BPM/01 Bar.mid` | 5/8 signature (must be skipped) |

`Tight Kit/02 Hard Rock/06 Coopa 112BPM/01 8th Hat Closed.mid` is a copy and must be ignored.

- [ ] **Step 1: Write failing tests** in `tests/test_drumkit.py`:
  - `test_ids_are_style_set_file` : ids include `hard-rock-06-01`, `hard-rock-06-16`, `funk-01-01`, `progressive-rock-03-01`; all unique; list sorted.
  - `test_fields_for_the_basic_groove`: for `hard-rock-06-01`: `kind == "groove"`, `bpm == 112`, `bars == 2`, `meter == 4`, `notes == [36, 38, 42]`, `pad_safe is True`, `label == "8th Hat Closed"`, `set_label == "Coopa"`, `kick_steps == [0, 8]`, `snare_steps == [4, 12]`, `file == "Open Kit/02 Hard Rock/06 Coopa 112BPM/01 8th Hat Closed.mid"`.
  - `test_extended_notes_are_not_pad_safe` (`hard-rock-06-02` has 92 and `pad_safe is False`; `hard-rock-06-18` too).
  - `test_fills_are_one_bar` (`hard-rock-06-16` has `kind == "fill"`, `bars == 1`).
  - `test_seven_four_is_kept_and_five_eight_is_skipped` (`progressive-rock-03-01` has `meter == 7`; the 5/8 file is in `skipped` with a reason containing `5/8`; no entry id starts with `reggae-ska`).
  - `test_tight_kit_is_ignored` (every `file` starts with `Open Kit/`).
  - `test_the_kit_folder_is_never_written` (file names and mtimes identical before and after `build_index`).
  - `test_missing_kit_folder_is_a_clear_error` (`KitError` containing `kit folder`).
  - `test_save_refuses_to_overwrite_and_load_names_the_path`.
- [ ] **Step 2: Run** `pytest tests/test_drumkit.py -v`. Expect import errors, then failures.
- [ ] **Step 3: Implement** `drumkit.py` and `kit_fixture.py`. Parse set folders with `^(\d+) (.+?) (\d+)BPM` and files with `^(\d+) (.+)\.mid$`. Style slug: lowercase, non-alphanumerics collapsed to `-` (`Reggae - Ska` becomes `reggae-ska`). `kind` is `fill` when the label starts with `Fill`. `bars = int(last_note_on_beat // meter) + 1`. `density` is note-ons per bar, one decimal. `kick_steps` and `snare_steps` are the sorted distinct `round(beat * 4) % (meter * 4)` of notes 36 and 38. Meter comes from the first time-signature event (4 when absent); a denominator other than 4 goes to `skipped`. An unreadable file goes to `skipped` with the error text.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: index the Abbey Road kit in place`.

### Task 3: List and rank candidates

**Files:**
- Modify: `src/producer/drumkit.py`, `tests/test_drumkit.py`

**Interfaces:**
- Consumes: `build_index` entries.
- Produces: `list_entries(index: dict, *, style: str | None = None, bpm: int | None = None, energy: int | None = None, kind: str | None = None, meter: int | None = None, extended: bool = False, any_tempo: bool = False) -> list[dict]`.

- [ ] **Step 1: Write failing tests**: `test_default_hides_extended_files` (`hard-rock-06-02` absent; present with `extended=True`); `test_filters_by_style_kind_and_meter`; `test_tempo_window_is_fifteen_percent` (`bpm=112` keeps 112 and drops 78; `any_tempo=True` keeps all); `test_closest_tempo_first` (with `bpm=110`, funk 107 sorts before progressive-rock 123); `test_energy_orders_by_density` (among same-tempo candidates, `energy=1` puts the lowest density first and `energy=5` the highest).
- [ ] **Step 2: Run** `pytest tests/test_drumkit.py -v`. Expect the new tests to fail.
- [ ] **Step 3: Implement.** Keep only `pad_safe` unless `extended`. Window applies only when `bpm` is given and not `any_tempo`. Sort key: tempo bucket `int(abs(bpm - e["bpm"]) / bpm / 0.05)`, then distance from the energy's target density, then id. The target is the density at index `round((energy - 1) / 4 * (n - 1))` of the candidates' sorted densities; without `energy` the second key is skipped.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: list and rank drum candidates`.

### Task 4: Turn a kit file into a section

**Files:**
- Create: `src/producer/drumpicks.py`, `tests/test_drumpicks.py`

**Interfaces:**
- Consumes: index entries (`file`, `bars`, `meter`), `read_pattern`, `tidy`.
- Produces:
  - `fill_bars(bars: int) -> list[int]`: 0-based bar numbers that take a fill: the last bar, plus every bar `i` where `(i + 1) % 8 == 0` and `i + 1 < bars`.
  - `choose_fill(index: dict, groove: dict, *, seed: str, variant: int, extended: bool) -> dict | None`: fills of the same style and set, `bars == 1`, same meter, pad-safe unless `extended`; sorted by id; picks position `(zlib.crc32(seed.encode()) + variant) % n`; `None` when there are none.
  - `library_drum_notes(kit_dir: Path, groove: dict, fill: dict | None, *, bars: int, beats_per_bar: int, bpm: int = 120, variant: int = 0, seed: str = "", profile: dict | None = None) -> list[Note]`. In this task `variant != 0` raises `NotImplementedError`.

- [ ] **Step 1: Write failing tests** (fake kit from `make_kit`, index from `build_index`): `test_two_bar_groove_tiles_into_four_bars` (notes of bar 2 equal bar 0 shifted by 8 beats, timing unchanged); `test_timing_is_kept_exactly` (note starts equal the file's, in beats); `test_three_bars_end_on_the_groove_first_bar`; `test_twelve_bars_get_fills_on_bars_7_and_11` and `test_fill_bars` (`fill_bars(8) == [7]`, `fill_bars(16) == [7, 15]`, `fill_bars(12) == [7, 11]`, `fill_bars(4) == [3]`); `test_fill_replaces_its_bar` (no groove note in a fill bar; the fill's notes are there); `test_no_fill_when_none`; `test_one_bar_section_is_refused` (`ValueError` containing `at least 2 bars`); `test_meter_mismatch_is_refused`; `test_overlapping_same_pitch_notes_are_tidied` (using `hard-rock-06-03`, no two same-pitch notes overlap in the output); `test_choose_fill_is_stable_and_stays_in_the_set` and `test_choose_fill_changes_with_the_variant`; `test_choose_fill_skips_extended_fills_unless_allowed`.
- [ ] **Step 2: Run** `pytest tests/test_drumpicks.py -v`. Expect failures.
- [ ] **Step 3: Implement.** Tile by `bar % groove["bars"]`, take fill bars out of the tiled result and add the fill shifted to that bar, then `tidy(notes, bars * beats_per_bar)`. A section shorter than 2 bars or a `groove["meter"] != beats_per_bar` raises `ValueError`; the meter message names both meters.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: build a drum section from a kit file`.

### Task 5: Seeded variants

**Files:**
- Modify: `src/producer/drumpicks.py`, `tests/test_drumpicks.py`

**Interfaces:**
- Produces: `vary_library(notes: list[Note], *, bars: int, beats_per_bar: int, bpm: int, variant: int, seed: str, profile: dict) -> list[Note]`. `library_drum_notes` calls it for `variant >= 1` (remove the `NotImplementedError`).

- [ ] **Step 1: Write failing tests** on an 8-bar section: `test_variant_zero_is_the_file_as_played`; `test_same_inputs_give_identical_notes`; `test_different_variants_differ`; `test_first_bar_is_untouched`; `test_original_notes_never_move` (every output note that was in the input keeps its exact start; the only removals are hat 42 or ride 51 notes that were off the beat); `test_other_notes_are_never_touched` (notes 44, 46, 60 and the toms survive); `test_at_most_two_changes_per_bar`; `test_added_notes_sit_near_a_sixteenth` (each added note is within 0.06 beats of a sixteenth position); `test_kick_and_snare_on_the_beats_survive`.
- [ ] **Step 2: Run** `pytest tests/test_drumpicks.py -v`. Expect the new tests to fail.
- [ ] **Step 3: Implement.** `variant == 0` returns the input. Otherwise seed `random.Random(f"{seed}/v{variant}")`, draw a fixed number of values per bar (as `_vary_drums` in `generate.py` does) and, for bars 1 and up, apply at most two of: drop one hat (42) or ride (51) note that is more than 0.12 beats from a whole beat; add a soft snare (velocity 40, length 0.25) at 1.75 or 3.75 when no kick or snare is within 0.125 beats; add a kick (velocity 90) at beat 3.5 when `beats_per_bar > 3.5` and no kick is within 0.125. Collect the added notes, pass only those through `feel.humanize_notes(..., instrument="drums", push_ms=0, looseness=1.0)`, merge with the originals and `tidy`.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: seeded variants of kit grooves`.

### Task 6: Write drums from picks

**Files:**
- Modify: `src/producer/generate.py` (`write_instrument`)
- Modify: `src/producer/drumpicks.py` (add `DrumChoices`)
- Create: `tests/test_drum_write.py`

**Interfaces:**
- Consumes: Tasks 2 to 5, `feel.load_profile`, `pattern_seed`.
- Produces:
  - `@dataclass(frozen=True) class DrumChoices: grooves: dict[str, str]; fills: dict[str, str] = {}; variants: dict[str, int] = {}; no_fill: bool = False; extended: bool = False; kit_dir: Path | None = None; index_path: Path | None = None`. In every dict the key `"*"` means every section; a section key wins over `"*"`.
  - `write_instrument(..., drums: DrumChoices | None = None)`. Passing `drums` for any instrument but drums, or `guitar_patterns` for any instrument but guitar, raises `ValueError` containing `only for guitar` / `only for drums`.
  - Sheet record `sheet["drum_patterns"]` as in Task 1. On a later `--redo` without picks, the recorded picks are reused. **(my call)**

Behaviour for a picked section: refuse unknown ids (`unknown drum pattern`, listing a few close ids), non-pad-safe ids without `extended` (message names `--extended`), a missing kit folder (`kit folder`) or missing file (names the file), meter mismatch, and sections under 2 bars. Do all checks before writing any file. A fill is used when `no_fill` is false, the section is at least 4 bars and its energy is at least 2. The default variant is the number of earlier sections (in song order) that use the same groove id. The seed string is `str(pattern_seed(sheet["seed"], song.id, key, "drums", take))`. Sections without a pick are written as today. With `extended` used by a section, add a warning naming it and saying placement in Maschine is unverified.

- [ ] **Step 1: Write failing tests** (using `library`, `start_song` and the fake kit; `kit_dir` and `index_path` in `DrumChoices`): `test_pick_writes_the_kit_groove_and_records_it`; `test_unpicked_sections_still_come_from_the_reference`; `test_second_use_of_a_groove_gets_the_next_variant`; `test_explicit_variant_wins`; `test_extended_pick_needs_the_flag_and_warns`; `test_written_song_passes_check` (including the overlap file `hard-rock-06-03`); `test_missing_kit_folder_writes_nothing` and `test_index_names_a_file_the_kit_lost` (both leave `song.json` byte-identical and create no `.mid`); `test_meter_mismatch_names_both_meters` (a 3/4 song); `test_redo_reuses_the_recorded_picks_and_bumps_the_take`; `test_picks_are_refused_for_other_instruments`; `test_a_section_named_on_its_own_is_written_where_the_reference_has_no_drums`.
- [ ] **Step 2: Run** `pytest tests/test_drum_write.py -v`. Expect failures.
- [ ] **Step 3: Implement** in the section loop of `write_instrument`, mirroring the guitar branch. Load the profile once per call.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass, including `tests/test_patterns.py::test_pattern_choice_is_only_for_guitar` (update its message match if the text changed).
- [ ] **Step 5: Commit** `feat: write drums from kit picks`.

### Task 7: Finalize keeps kit drums and lets the bass follow the real kick

**Files:**
- Modify: `src/producer/finalize.py` (`finalize_song`)
- Create: `tests/test_drum_finalize.py`

**Interfaces:**
- Produces: `library_kick_offsets(notes: list[Note], push_ms: float, bpm: int) -> dict[float, float]` in `finalize.py`: for each kick (36), key `round(start * 4) / 4`, value `(start - key) + push_ms * bpm / 60000`.

For sections with an entry in `sheet.drum_patterns`, call `humanize_notes` for drums with `looseness=0` and take `kick_offsets` from `library_kick_offsets` instead of the value `humanize_notes` returns. Other sections and instruments are unchanged.

- [ ] **Step 1: Write failing tests**: `test_library_drums_get_only_the_push` (output drum notes equal the written ones moved by the song's drum push; velocities unchanged); `test_bass_follows_a_late_kick` (a hand-made drum file with its beat-2 kick at 2.03 beats and a grid-perfect bass note at 2.0: in the finalized files the bass onset is within 0.01 beats of the kick's onset); `test_other_sections_are_still_humanized`; `test_library_kick_offsets_values`.
- [ ] **Step 2: Run** `pytest tests/test_drum_finalize.py -v`. Expect failures.
- [ ] **Step 3: Implement** as described above.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: finalize keeps kit drum timing`.

### Task 8: CLI

**Files:**
- Modify: `src/producer/cli.py`
- Create: `tests/test_drum_cli.py`

**Interfaces:**
- Produces: `producer drum-index [--kit-dir PATH] [--out PATH]` (refuses an existing `--out`; prints entry, pad-safe and skipped counts). `producer drums list [--index PATH] [--style S] [--bpm N] [--energy N] [--kind groove|fill] [--meter N] [--extended] [--any-tempo]` printing `id`, set label, bpm, label and density per line. `producer write drums` gains `--pattern ID`, `--section KEY=ID`, `--fill KEY=ID`, `--variant [KEY=]N`, `--no-fill`, `--extended`, `--kit-dir`, `--drum-index`; `--pattern` and `--section` serve guitar or drums by instrument. Errors print `error: ...` and return 1.

- [ ] **Step 1: Write failing tests**: `test_drum_index_writes_the_file_and_counts`; `test_drum_index_refuses_to_overwrite`; `test_drum_index_missing_kit_folder`; `test_drums_list_prints_ids_and_hides_extended`; `test_drums_list_unreadable_index`; `test_write_drums_with_picks_end_to_end` (index, write, check exits 0); `test_bad_section_pair_and_bad_variant_are_errors`.
- [ ] **Step 2: Run** `pytest tests/test_drum_cli.py -v`. Expect failures.
- [ ] **Step 3: Implement.** Add the subcommands next to the existing ones; reuse the `KEY=ID` parsing in `_cmd_write`.
- [ ] **Step 4: Run** `pytest -q`. Expect all pass.
- [ ] **Step 5: Commit** `feat: drum-index, drums list and drum picks on write`.

### Task 9: Real index, docs, skills

**Files:**
- Create: `patterns/drums/index.json` (generated)
- Modify: `README.md`, `docs/workflow.md`, `docs/maschine/spike.md`, `.agents/skills/producer/SKILL.md`, `.agents/skills/rock-arranger/SKILL.md`, and `docs/library-authoring.md` only if it lists drum notes
- Create: `tests/test_drum_smoke.py`

- [ ] **Step 1: Write the smoke test** `test_real_kit_indexes`: skipped unless `DEFAULT_KIT_DIR` exists; asserts 1,000 entries (750 grooves, 250 fills, less any skipped), ids unique, and that the kit folder is unchanged.
- [ ] **Step 2: Generate the index** from the repo root: `producer drum-index`. Expect the counts. Read-only on the kit.
- [ ] **Step 3: Update docs.** README: new commands. Workflow step 3: list, pick, variant, write. Both skills: how to suggest picks from section energy, never saying a part sounds good. Spike check 2: also test one `--extended` file. Edit the files in `.agents/`, never the `.claude/` stubs.
- [ ] **Step 4: Run** `pytest -q` and `producer check songs/demo-ballad`. Expect all pass and `ok`.
- [ ] **Step 5: Commit** `docs: drum library commands and skills`.

---

## Self-review

- **Spec coverage:** index (Task 2), list and ranking (3), pick and tiling and fills (4, 6), variants (5), sheet record and redo (6), validator (1), finalize (7), CLI (8), docs, skills and smoke test (9). Copying nothing into the repo is enforced by Tasks 2 and 9 tests.
- **Types:** `DrumChoices`, `library_drum_notes`, `vary_library`, `choose_fill`, `fill_bars`, `library_kick_offsets`, and the sheet record keep one name and shape across tasks.
- **Left to the builder (spec):** exact variant probabilities, error wording, and the ranking details beyond the key order given in Task 3.
