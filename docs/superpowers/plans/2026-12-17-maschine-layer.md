# Maschine Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the engine's finalized output an import plan that a supervised driver can follow into Maschine, and prove by a spike on the user's machine whether driving Maschine's window can work.

**Architecture:** Offline, testable data comes first (`importplan.py`: one ordered step per file, scene and pattern names from the engine's file names). The Maschine behaviour itself is not testable offline, so it is a written spike procedure run with the user, whose recorded results decide whether the driver and template get a follow-up plan.

**Tech Stack:** Python 3.12, existing `producer` package, pytest.

**Spec:** `docs/superpowers/specs/2026-12-17-maschine-layer-design.md`

## Global Constraints

- Local commits on `dev` only; never push.
- Standing sounds only: Abbey Road 70s Drummer, Prime Bass, Hypha, Session Guitarist Strummed Acoustic / Electric Storm / Electric Mint.
- Never claim Maschine behaviour is verified without a screenshot, file or the user's ears. The spike's results table may say only what was observed.
- The driver never edits the user's template or existing projects; it works on a Save As copy only (spike included).
- Scope of this plan stops at the spike. The template build and the driver skill get their own plan after the spike results are in.

## Review Focus

- A section repeated in the structure (verse twice): each occurrence is its own Scene; files are not duplicated.
- A finalized folder with a file missing or extra: the plan refuses (missing) or ignores nothing silently (extra files are listed in an error).
- Songs where an instrument is absent in a section: no step for it, and no empty slot invented.
- Running the plan command twice: second run refuses and keeps the first file.
- Spike step order: it stops at the first failed check and reports, never improvises past it.

---

### Task 1: Import plan

**Files:**
- Create: `src/producer/importplan.py`, `tests/test_importplan.py`
- Modify: `src/producer/cli.py`, `README.md` (one line under Producer workflow)

**Interfaces:**
- Consumes: `load_song`, `ORDER` (generate), the finalize output folder layout `<slug>-<section>-<instrument>.mid`.
- Produces: `class ImportPlanError(RuntimeError)`; `GROUPS = {"drums": "Drums", "bass": "Bass", "keys": "Keys", "guitar": "Guitar"}`; `build_plan(song_dir: Path, finalized_dir: Path) -> dict` returning `{"slug": str, "bpm": int, "key": str, "steps": [{"scene": int, "scene_name": str, "group": str, "instrument": str, "file": str, "pattern_name": str}]}`; `write_plan(plan: dict, path: Path) -> None` (refuses an existing path with `FileExistsError`). CLI: `producer import-plan SONG_DIR --finalized DIR` writes `DIR/<slug>-import-plan.json`.

- [ ] **Step 1: Write failing tests** in `tests/test_importplan.py`, using the `library`/`start_song`/`write_all` helpers from `tests/test_generate.py` and `finalize_song` with the committed profile: `test_plan_follows_structure_and_names` (scenes numbered 1..N in structure order; `scene_name == f"{n:02d} {section_key}"`; `pattern_name` equals the file stem; `group` from `GROUPS`; `file` exists in the finalized folder), `test_repeated_section_gets_own_scene` (use a structure that repeats a section key and check two scenes point at one file), `test_absent_instrument_has_no_step` (ballad intro has no drums or bass), `test_missing_file_raises_naming_it`, `test_extra_midi_file_raises_naming_it`, `test_every_finalized_midi_appears_in_plan`, `test_write_plan_refuses_overwrite`, `test_cli_import_plan` (exit 0 then exit 1 on rerun).
- [ ] **Step 2:** `pytest tests/test_importplan.py -v`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `build_plan`, `write_plan` and the CLI command as specified; steps in scene order, instruments in `ORDER` within a scene.
- [ ] **Step 4:** `pytest -q`. Expected: PASS.
- [ ] **Step 5:** Add the README line, then commit `feat: maschine import plan`.

### Task 2: Spike procedure and results record

**Files:**
- Create: `docs/maschine/spike.md`

**Interfaces:**
- Consumes: the Demo-Ballad output in `~/Music/Producer/Demo-Ballad` (or a fresh `finalize`), the user's existing Maschine projects.
- Produces: a results table other tasks read; nothing in code.

- [ ] **Step 1: Write `docs/maschine/spike.md`**: purpose, the four ordered checks from the spec (screen control; drum file onto the Abbey Road Sound; bass file onto Prime Bass; rename a Pattern and a Scene and survive Save), for each: what to do, what evidence to capture (screenshot path, pad numbers, the user's ear verdict), and the stop rule. Include a results table with every row marked `not run`. State that the spike works on a Save As copy and never touches the original project.
- [ ] **Step 2: Commit** `docs: maschine spike procedure`.
- [ ] **Step 3: Run the spike with the user present** (this step needs them at the machine and Maschine open and visible). Ask before the first action that touches the Maschine window. Record each result in the table with its evidence; stop at the first failure.
- [ ] **Step 4:** Update the setup sheet's "not yet verified" wording in `finalize.py` only for what step 3 proved (add a test that the text still says "not yet verified" for anything unproven), then commit `docs: maschine spike results`.
- [ ] **Step 5:** Report the results and the recommended next plan (template and driver, or the fallback) to the user and wait.
