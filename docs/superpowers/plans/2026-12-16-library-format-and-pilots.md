# Library Format and Pilot Fake Songs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Define the fake-song library format, a validator and exporter for it, and author three pilot entries that pass the validator and basic musical-sanity tests.

**Architecture:** A small Python package (`producer`) with a schema loader, a validator that cross-checks `song.json` against the MIDI files on disk, an authoring helper that writes MIDI, and a CLI (`validate`, `list`, `export`). Pilot songs are authored by deterministic scripts under `tools/pilots/` whose output (`library/<slug>/`) is committed. Sub-projects 2 (engine) and 3 (Maschine) consume this format later.

**Tech Stack:** Python 3.10+, mido, pytest.

**Spec:** `docs/superpowers/specs/2026-12-16-producer-mk3-design.md`

## Global Constraints

- Python 3.10 or later; macOS.
- Library entries are **analogues**: tempo, feel, structure, kick/bass interaction, density and chord-movement type of a reference lane; bass lines, riffs and melodies are original. No note-for-note transcriptions.
- Instruments are exactly `drums`, `bass`, `keys`, `guitar`.
- Drum notes use the Abbey Road 70s Drummer default keys: kick 36, snare 38, closed hat 42, ride 51, crash 49. Not yet verified in Maschine.
- MIDI files: 480 ticks per beat, tempo and time-signature meta messages present and equal to `song.json`, length exactly `bars × beats per bar` beats.
- Library directory layout: `library/<slug>/song.json` and `library/<slug>/<section>/<instrument>.mid`.
- Export names: `<slug>-<section>-<instrument>.mid`; exports never overwrite existing files.
- Do not commit unless the user says so (standing rule); commit steps below run only once the user has OK'd committing.
- Nothing is described as verified in Maschine until tested there; the user's ears are the final check.

## Review Focus

1. A pattern whose last note rings past the section's end: validator must flag it (Task 2).
2. A `.mid` file in a section folder that `song.json` does not list, or a listed one that is missing: both flagged (Task 2).
3. `structure` naming a section that is not defined, or a slug with spaces/uppercase: rejected at load (Task 1).
4. A broken or non-song folder inside `library/`: `validate` reports it, still checks the others, exits 1 (Task 3).
5. Export onto files that already exist: refuses and leaves them untouched (Task 3).

---

## File Structure

```
pyproject.toml                      package + pytest config, `producer` console script
src/producer/__init__.py
src/producer/schema.py              Song/Section dataclasses, load_song
src/producer/theory.py              chord root/bass pitch-class, scale pitch classes
src/producer/validate.py            validate_song_dir, validate_library
src/producer/authoring.py           Note, write_pattern, drum constants
src/producer/export.py              export_song
src/producer/cli.py                 main(argv) -> int
tests/conftest.py                   make_song helper (tmp library entries)
tests/test_schema.py test_validate.py test_authoring.py test_cli.py test_pilots.py
tools/pilots/slowburn_ballad.py driving_rock.py dark_hypnotic.py
library/<3 slugs>/...
docs/library-authoring.md
```

---

### Task 1: Project scaffold, schema and loader

**Files:**
- Create: `pyproject.toml`, `.gitignore`, `src/producer/__init__.py`, `src/producer/schema.py`, `src/producer/theory.py`, `tests/test_schema.py`

**Interfaces:**
- Produces (`schema.py`):
  - `INSTRUMENTS: tuple[str, ...] = ("drums", "bass", "keys", "guitar")`
  - `class SongError(ValueError)`
  - `@dataclass(frozen=True) class Section: name: str; bars: int; energy: int; chords: tuple[str, ...]; instruments: tuple[str, ...]`
  - `@dataclass(frozen=True) class Song: id: str; title: str; reference_lane: str; style_tags: tuple[str, ...]; bpm: int; time_sig: tuple[int, int]; key: str; mode: str; swing: float; push_pull_ms: dict[str, float]; sections: dict[str, Section]; structure: tuple[str, ...]` with property `total_bars: int` (sum of `bars` over `structure`) and `beats_per_bar: int`
  - `load_song(path: Path) -> Song` (path is a `song.json`)
- Produces (`theory.py`): `chord_root_pc(chord: str) -> int`, `chord_bass_pc(chord: str) -> int` (slash chords return the note after `/`), `scale_pcs(key: str, mode: str) -> frozenset[int]` (mode `major` or `minor` natural).
- `song.json` shape: `{"id","title","reference_lane","style_tags":[..],"bpm","time_sig":[4,4],"key":"D","mode":"major","feel":{"swing":0.0,"push_pull_ms":{"drums":10,...}},"sections":{"verse":{"bars":16,"energy":2,"chords":[one per bar],"instruments":[..]}},"structure":["intro","verse",...]}`

- [ ] **Step 1: Write failing tests** in `tests/test_schema.py` (use a `write_json(tmp_path, overrides)` local helper over a minimal valid dict):
  - `test_loads_valid_song`: loads; `song.total_bars` equals the sum over `structure`; `song.beats_per_bar == 4`
  - `test_structure_unknown_section_raises`, `test_unknown_instrument_raises`, `test_chord_count_must_equal_bars`, `test_energy_out_of_range_raises` (valid 1..5), `test_bpm_out_of_range_raises` (valid 40..220), `test_bad_json_raises_songerror`, `test_slug_with_space_or_uppercase_raises` (valid `^[a-z0-9-]+$`), `test_missing_feel_defaults_to_zero_swing` (`swing == 0.0`, `push_pull_ms == {}`)
  - theory: `chord_root_pc("D") == 2`, `chord_root_pc("F#m7") == 6`, `chord_bass_pc("A/C#") == 1`, `chord_bass_pc("Bm") == 11`, `scale_pcs("D","major")` has 7 members including 1 (C#) and excludes 0
- [ ] **Step 2:** Run `pytest tests/test_schema.py -v`. Expected: FAIL (module not found).
- [ ] **Step 3: Implement** `schema.py` and `theory.py` per the signatures; every violation raises `SongError` with a message naming the field. `pyproject.toml`: package `producer` under `src/`, dependency `mido`, dev dependency `pytest`, console script `producer = producer.cli:main`. Create a venv and `pip install -e '.[dev]'`.
- [ ] **Step 4:** Run `pytest tests/test_schema.py -v`. Expected: PASS.
- [ ] **Step 5: Commit** `feat: library schema and loader`

### Task 2: Validator

**Files:**
- Create: `src/producer/validate.py`, `tests/conftest.py`, `tests/test_validate.py`

**Interfaces:**
- Consumes: `load_song`, `Song`, `SongError`, `INSTRUMENTS`.
- Produces: `NOTE_RANGES: dict[str, tuple[int, int]]` = drums `(36, 51)` restricted additionally to the set `{36, 38, 42, 49, 51}`, bass `(28, 67)`, keys `(36, 96)`, guitar `(40, 88)`; `validate_song_dir(song_dir: Path) -> list[str]` (empty list = valid; each error is a one-line string starting with the section/instrument it concerns); `validate_library(library_dir: Path) -> dict[str, list[str]]` (key = folder name).
- Produces (`conftest.py`): fixture `make_song(tmp_path)` returning a callable `make(slug="t", *, bpm=100, bars=2, chords=None, notes=None, **overrides) -> Path` that writes a one-section song folder with valid MIDI for drums and bass at 480 tpb; tests then break one thing at a time.

- [ ] **Step 1: Write failing tests**: `test_valid_song_has_no_errors`; `test_missing_listed_file_is_reported` (error contains "missing"); `test_unlisted_midi_is_reported` ("unlisted"); `test_tempo_mismatch_reported` ("tempo"); `test_time_signature_mismatch_reported` ("time signature"); `test_wrong_length_reported` ("length"); `test_note_past_section_end_reported` ("past end"); `test_empty_pattern_reported` ("no notes"); `test_out_of_range_note_reported` ("range"); `test_drum_note_not_in_map_reported` ("range"); `test_wrong_ticks_per_beat_reported` ("ticks"); `test_validate_library_collects_per_folder` (one good, one broken, one folder without `song.json` → entry with an error, others unaffected).
- [ ] **Step 2:** Run `pytest tests/test_validate.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** with mido. Length is the absolute time of the end-of-track message (all tracks merged); a note's end is its note-off (a note-on without note-off counts as ending at end of track and is reported as "past end"). `SongError` from loading becomes a single error string.
- [ ] **Step 4:** Run the file. Expected: PASS.
- [ ] **Step 5: Commit** `feat: library validator`

### Task 3: Authoring helper, export and CLI

**Files:**
- Create: `src/producer/authoring.py`, `src/producer/export.py`, `src/producer/cli.py`, `tests/test_authoring.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes: `load_song`, `validate_library`.
- Produces (`authoring.py`): `KICK, SNARE, HAT, RIDE, CRASH = 36, 38, 42, 51, 49`; `@dataclass(frozen=True) class Note: start: float; length: float; pitch: int; velocity: int` (start/length in beats); `write_pattern(path: Path, *, bpm: int, time_sig: tuple[int, int], bars: int, notes: list[Note]) -> None` writes a type-0 file, 480 tpb, tempo and time-signature meta, end-of-track at exactly `bars × beats_per_bar` beats; notes whose end exceeds that are clipped to it.
- Produces (`export.py`): `export_song(song_dir: Path, out_dir: Path) -> list[Path]` copies each section/instrument file to `out_dir/<slug>-<section>-<instrument>.mid`; raises `FileExistsError` before writing anything if any target exists.
- Produces (`cli.py`): `main(argv: list[str] | None = None) -> int` with `validate [LIBRARY]` (default `library`), `list [LIBRARY]`, `export SLUG --out DIR [--library LIBRARY]`.

- [ ] **Step 1: Write failing tests**: `test_write_pattern_round_trips_through_validator` (author with `write_pattern`, `validate_song_dir` is empty); `test_write_pattern_clips_overlong_note`; `test_export_names_files_slug_section_instrument`; `test_export_refuses_to_overwrite_and_writes_nothing` (pre-create one target; assert the other targets were not created and the existing file's bytes are unchanged); `test_cli_validate_exit_0_on_good_library`; `test_cli_validate_reports_broken_folder_continues_and_exits_1` (capsys shows both folder names); `test_cli_list_prints_id_bpm_key_total_bars_and_lane`.
- [ ] **Step 2:** Run `pytest tests/test_authoring.py tests/test_cli.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** the three modules per the signatures.
- [ ] **Step 4:** Run the two files. Expected: PASS; then `pytest -q` PASS overall.
- [ ] **Step 5: Commit** `feat: authoring helper, export and cli`

### Task 4: Musical-sanity tests (shared by all pilots)

**Files:**
- Create: `tests/test_pilots.py`

**Interfaces:**
- Consumes: every folder in `library/` via `validate_library`, `load_song`, `theory`, `mido`.
- Produces: parametrised tests over every library song, so every later pilot is checked automatically.

- [ ] **Step 1: Write the tests** (they pass vacuously with an empty `library/`, then bite as pilots land):
  - `test_library_validates`: `validate_library` returns no errors for any song.
  - `test_density_follows_energy`: for any two sections with energy a < b, notes per bar (all instruments) of a ≤ that of b.
  - `test_bass_plays_chord_bass_note_on_first_beat`: in ≥ 80% of bars with bass, the lowest note starting in beat 1 has pitch class `chord_bass_pc(chord)`.
  - `test_bass_locks_to_kick`: in sections with drums and bass, ≥ 40% of bass onsets fall within a 16th note of a kick onset.
  - `test_pitched_notes_are_diatonic`: ≥ 90% of bass/keys/guitar notes have a pitch class in `scale_pcs(key, mode)`.
  - `test_sections_are_not_clones`: no two different sections have identical (instruments, energy, chords).
- [ ] **Step 2:** Run `pytest tests/test_pilots.py -v`. Expected: PASS (nothing to check yet) or "no songs" skip.
- [ ] **Step 3: Commit** `test: musical-sanity checks for library songs`

### Task 5: Pilot 1, slow-burn alt-rock ballad

**Files:**
- Create: `tools/pilots/slowburn_ballad.py`, then generated `library/slowburn-ballad/**`

**Interfaces:**
- Consumes: `write_pattern`, `Note`, drum constants. Running `python tools/pilots/slowburn_ballad.py` writes the whole `library/slowburn-ballad/` folder (song.json + MIDI), overwriting only that folder's own generated files.

Fixed values (from the user's example): `reference_lane` = "lane of Black by Pearl Jam"; style tags `alt-rock`, `90s`, `ballad`, `slow-burn`; 80 BPM, 4/4, D major; feel: swing 0.0, push/pull ms drums +10, bass +6, keys +4, guitar +2 (behind the beat). Sections (bars, energy): intro 4 (1), verse 16 (2), chorus 16 (4), bridge 8 (3), outro 8 (1). Structure: intro, verse, chorus, verse, chorus, bridge, chorus, outro. Verse loop `D | Bm | G | A` repeated; chorus and bridge chords are the author's choice and original. Instruments: intro keys+guitar; verse drums (sparse), bass, guitar; chorus all four; bridge drums, bass, keys; outro keys.

- [ ] **Step 1:** Write the script's section builders (one function per section/instrument returning `list[Note]`) and run `python tools/pilots/slowburn_ballad.py && producer validate`. Expected first run: errors listed; fix until none.
- [ ] **Step 2:** Run `pytest tests/test_pilots.py -v`. Expected: PASS for this song. If a sanity test fails, fix the music, not the threshold.
- [ ] **Step 3:** Read `producer list` output and the generated `song.json`; confirm every melodic line is original, not a recognisable transcription of the reference.
- [ ] **Step 4: Commit** `feat: pilot slowburn-ballad`

### Task 6: Pilot 2, mid-tempo driving rock

**Files:** Create `tools/pilots/driving_rock.py`, generated `library/driving-rock/**`

Proposed values (**confirm with the user before authoring; they are my proposal**): reference lane "lane of Even Flow by Pearl Jam"; tags `rock`, `90s`, `driving`, `mid-tempo`; 112 BPM, 4/4, E minor; straight eighths; drums on the grid (+0), bass -4 ms, guitar -2 ms. Sections: intro 8 (2), verse 16 (3), prechorus 8 (4), chorus 16 (5), bridge 8 (3). Structure: intro, verse, prechorus, chorus, verse, prechorus, chorus, bridge, chorus.

- [ ] **Step 1:** Ask the user to confirm or change the lane and values above.
- [ ] **Step 2:** Author the script as in Task 5; run `python tools/pilots/driving_rock.py && producer validate`. Expected: no errors.
- [ ] **Step 3:** Run `pytest tests/test_pilots.py -v`. Expected: PASS for all songs.
- [ ] **Step 4:** Review originality as in Task 5 step 3.
- [ ] **Step 5: Commit** `feat: pilot driving-rock`

### Task 7: Pilot 3, dark hypnotic groove

**Files:** Create `tools/pilots/dark_hypnotic.py`, generated `library/dark-hypnotic/**`

Proposed values (**confirm with the user first**): reference lane "lane of She's Lost Control by Joy Division" (fits the user's dark, bass-forward, repetitive direction); tags `post-punk`, `dark`, `hypnotic`, `bass-forward`; 118 BPM, 4/4, A minor; sparse keys, bass carries the loop (one figure repeated, one surprise note per section); drums on the grid with slight push (+3 ms). Sections: intro 8 (1), verse 16 (3), break 8 (2), outro 8 (1). Structure: intro, verse, break, verse, outro.

- [ ] **Step 1:** Ask the user to confirm or change the lane and values.
- [ ] **Step 2:** Author, run and validate as in Task 6 steps 2-3. The bass-lock threshold is not relaxed for this song; if the hypnotic figure fails it, rewrite the figure.
- [ ] **Step 3:** Originality review.
- [ ] **Step 4: Commit** `feat: pilot dark-hypnotic`

### Task 8: Authoring guide and listening gate

**Files:** Create `docs/library-authoring.md`; modify `README.md`

- [ ] **Step 1:** Write `docs/library-authoring.md`: the analogue rule (what is copied, what must be original), the file layout and `song.json` fields, the authoring checklist (choose lane → fix tempo/feel/structure → write chords → write drums, then bass, then keys/guitar → run validate and tests → originality and listening review), and the drum map caveat. Update `README.md` with install, `producer validate|list|export` usage.
- [ ] **Step 2:** Run `producer export slowburn-ballad --out ~/Music/Producer/Pilots` and tell the user the files are ready to drag into Maschine for listening, naming what is unverified (kit loading, drum mapping, Kontakt behaviour).
- [ ] **Step 3:** Collect the user's listening feedback; amend pilots or format before sub-project 2 starts.
- [ ] **Step 4: Commit** `docs: library authoring guide`

---

## Self-review

- **Spec coverage:** library format and validator (Tasks 1-2), per-instrument per-section MIDI (3, 5-7), analogue rule and originality review (5-8), naming convention (3), standing drum map (Global Constraints), pilot trio including the user's Black-lane example (5-7), listening gate and unverified Maschine caveats (8). Sub-projects 2 and 3 are deliberately out of this plan.
- **Types:** `Song`, `Section`, `Note`, `write_pattern`, `validate_song_dir`, `export_song` are used with the same names across tasks.
- **Proportion:** the plan is a little longer than the spec section it implements because of the pilot values; code bodies are left to the implementer.
