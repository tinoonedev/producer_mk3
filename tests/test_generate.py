import json
import random
import shutil
import zlib
from pathlib import Path

import pytest

from producer.authoring import Note, read_pattern, tidy
from producer.catalog import Proposal, load_catalog
from producer.cli import main
from producer.generate import (
    ORDER,
    OrderError,
    pattern_seed,
    retarget,
    vary,
    write_instrument,
)
from producer.sanity import check_song
from producer.sheet import new_song
from producer.theory import transpose_key
from producer.validate import NOTE_RANGES

REPO_LIBRARY = Path(__file__).parent.parent / "library"
PILOTS = ["slowburn-ballad", "driving-rock", "dark-hypnotic"]


@pytest.fixture
def library(tmp_path):
    shutil.copytree(REPO_LIBRARY, tmp_path / "library")
    return tmp_path / "library"


def start_song(library, tmp_path, ref="slowburn-ballad", *, key=None, seed=0, slug="demo", songs="songs"):
    entry = next(e for e in load_catalog(library) if e.song.id == ref)
    proposal = Proposal(
        reference=entry, alternatives=(), bpm=entry.song.bpm,
        key=key or entry.song.key, mode=entry.song.mode, structure=(), reasons=(),
    )
    return new_song(proposal, tmp_path / songs, slug, seed=seed)


def sheet(folder):
    return json.loads((folder / "song.json").read_text())["sheet"]


def write_all(folder, library):
    for instrument in ORDER:
        write_instrument(folder, instrument, library)


# ---- retarget -------------------------------------------------------------

def test_retarget_moves_the_third_with_the_chord_quality():
    notes = [Note(0, 1, 64, 90), Note(0, 1, 67, 90), Note(0, 1, 71, 90)]  # E G B over Em
    out = retarget(notes, ["Em"], ["E"], "keys", bars=1, beats_per_bar=4)
    assert sorted(n.pitch for n in out) == [64, 68, 71]  # G -> G#, E and B stay


def test_retarget_pure_shift_moves_every_pitch():
    notes = [Note(0, 1, 40, 90), Note(4, 1, 36, 90)]
    out = retarget(notes, ["Em", "C"], ["F#m", "D"], "bass", bars=2, beats_per_bar=4)
    assert [n.pitch for n in out] == [42, 38]


def test_retarget_folds_bass_into_range():
    low = retarget([Note(0, 1, 30, 90)], ["C"], ["F#"], "bass", bars=1, beats_per_bar=4)
    assert [n.pitch for n in low] == [36]  # 30 - 6 = 24 is below 28, so up an octave
    high = retarget([Note(0, 1, 66, 90)], ["C"], ["F"], "bass", bars=1, beats_per_bar=4)
    assert [n.pitch for n in high] == [59]  # 66 + 5 = 71 is above 67, so down an octave
    lo, hi = NOTE_RANGES["bass"]
    assert all(lo <= n.pitch <= hi for n in low + high)


def test_retarget_bass_follows_slash_chord_bass_note():
    out = retarget([Note(0, 1, 38, 90)], ["D/F#"], ["E/G#"], "bass", bars=1, beats_per_bar=4)
    assert [n.pitch for n in out] == [40]


def test_retarget_leaves_drums_alone():
    notes = [Note(0, 0.5, 36, 100), Note(1, 0.5, 38, 100)]
    assert retarget(notes, ["Em"], ["F#m"], "drums", bars=1, beats_per_bar=4) == notes


# ---- vary -----------------------------------------------------------------

def drum_bars(bars):
    notes = []
    for bar in range(bars):
        b = bar * 4
        notes += [Note(b, 0.5, 36, 100), Note(b + 2, 0.5, 36, 100)]
        notes += [Note(b + 1, 0.5, 38, 100), Note(b + 3, 0.5, 38, 100)]
        notes += [Note(b + i * 0.5, 0.25, 42, 80) for i in range(8)]
    return tidy(notes, bars * 4)


def no_same_pitch_overlap(notes):
    for a in notes:
        for b in notes:
            if a is not b and a.pitch == b.pitch and a.start < b.start:
                assert a.start + a.length <= b.start + 1e-9


def test_vary_is_deterministic_and_tidy():
    notes = drum_bars(32)
    one = vary(notes, "drums", energy=4, bars=32, beats_per_bar=4, rng=random.Random(5), kicks=[])
    two = vary(notes, "drums", energy=4, bars=32, beats_per_bar=4, rng=random.Random(5), kicks=[])
    assert one == two != notes
    assert all(0 <= n.start < 128 and n.start + n.length <= 128 + 1e-9 for n in one)
    no_same_pitch_overlap(one)


def test_vary_drums_adds_quiet_ghost_snares_and_never_in_the_first_bar():
    notes = drum_bars(64)
    out = vary(notes, "drums", energy=5, bars=64, beats_per_bar=4, rng=random.Random(1), kicks=[])
    ghosts = [n for n in out if n.pitch == 38 and n.velocity == 40]
    assert ghosts
    assert all(n.length == 0.25 and n.start % 4 in (1.75, 3.75) and n.start >= 4 for n in ghosts)


def test_vary_bass_pickups_land_on_kicks_and_keep_beat_one():
    bass = []
    for bar in range(64):
        bass += [Note(bar * 4, 1.0, 40, 90), Note(bar * 4 + 2, 1.0, 43, 90)]
    kicks = [bar * 4 + 3.5 for bar in range(64)] + [bar * 4 for bar in range(64)]
    out = vary(bass, "bass", energy=3, bars=64, beats_per_bar=4, rng=random.Random(2), kicks=kicks)
    pickups = [n for n in out if n.length == 0.4 and n.velocity == 80]
    assert pickups and all(n.start % 4 == 3.5 for n in pickups)
    assert all(any(n.start == bar * 4 for n in out) for bar in range(64))  # beat one always plays


def test_vary_bass_never_drops_a_note_that_locks_to_a_kick():
    bass = [Note(bar * 4 + 2, 1.0, 43, 90) for bar in range(64)] + [Note(bar * 4, 1.0, 40, 90) for bar in range(64)]
    kicks = [n.start for n in bass]
    out = vary(bass, "bass", energy=3, bars=64, beats_per_bar=4, rng=random.Random(3), kicks=kicks)
    assert {(n.start, n.pitch) for n in bass} <= {(n.start, n.pitch) for n in out}


@pytest.mark.parametrize("instrument", ["keys", "guitar"])
def test_vary_pitched_keeps_pitch_classes_and_range(instrument):
    notes = [Note(bar * 4, 4.0, p, 80) for bar in range(64) for p in (48, 55, 64)]
    out = vary(notes, instrument, energy=3, bars=64, beats_per_bar=4, rng=random.Random(4), kicks=[])
    assert len(out) == len(notes)
    assert sorted(n.pitch % 12 for n in out) == sorted(n.pitch % 12 for n in notes)
    assert any(n.pitch not in (48, 55, 64) for n in out)
    lo, hi = NOTE_RANGES[instrument]
    assert all(lo <= n.pitch <= hi for n in out)


def test_pattern_seed_is_stable_and_distinct():
    base = pattern_seed(3, "demo", "verse-a", "drums", 0)
    assert base == zlib.crc32(b"demo|verse-a|drums|0") + 3
    assert base == pattern_seed(3, "demo", "verse-a", "drums", 0)
    others = {
        pattern_seed(3, "demo", "verse-b", "drums", 0),
        pattern_seed(3, "demo", "verse-a", "bass", 0),
        pattern_seed(3, "demo", "verse-a", "drums", 1),
        pattern_seed(4, "demo", "verse-a", "drums", 0),
    }
    assert base not in others and len(others) == 4


# ---- write_instrument -----------------------------------------------------

def test_order_error_names_missing_instrument(library, tmp_path):
    folder = start_song(library, tmp_path)
    with pytest.raises(OrderError, match="drums"):
        write_instrument(folder, "bass", library)
    with pytest.raises(OrderError, match="bass"):
        write_instrument(folder, "keys", library)
    with pytest.raises(OrderError, match="bass"):
        write_instrument(folder, "guitar", library)
    assert not (folder / "verse-a").exists()  # a refused write leaves nothing behind


def test_write_drums_creates_files_and_updates_sheet(library, tmp_path):
    folder = start_song(library, tmp_path)
    files, warnings = write_instrument(folder, "drums", library)
    assert warnings == []
    assert all(f.exists() and f.suffix == ".mid" for f in files)
    assert (folder / "verse-a" / "drums.mid") in files
    data = json.loads((folder / "song.json").read_text())
    assert "drums" in data["sections"]["verse-a"]["instruments"]
    assert "drums" not in data["sections"]["intro-a"]["instruments"]  # the ballad intro has no drums
    assert data["sheet"]["written"] == ["drums"]
    assert not (folder / "intro-a" / "drums.mid").exists()


def test_refuses_second_write_without_redo(library, tmp_path):
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library)
    before = (folder / "verse-a" / "drums.mid").read_bytes()
    with pytest.raises(FileExistsError):
        write_instrument(folder, "drums", library)
    assert (folder / "verse-a" / "drums.mid").read_bytes() == before


def test_redo_bumps_take_and_warns_about_dependents(library, tmp_path):
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library)
    write_instrument(folder, "bass", library)
    before = (folder / "verse-a" / "drums.mid").read_bytes()
    files, warnings = write_instrument(folder, "drums", library, redo=True)
    assert sheet(folder)["takes"] == {"drums": 1}
    assert sheet(folder)["written"] == ["drums", "bass"]
    assert len(warnings) == 1 and "bass" in warnings[0]
    assert (folder / "verse-a" / "drums.mid").read_bytes() != before
    assert files


def test_same_seed_identical_bytes(library, tmp_path):
    one = start_song(library, tmp_path, seed=7, songs="a")
    two = start_song(library, tmp_path, seed=7, songs="b")
    write_all(one, library)
    write_all(two, library)
    for path in sorted(one.rglob("*.mid")):
        assert path.read_bytes() == (two / path.relative_to(one)).read_bytes()


def test_different_seed_changes_something(library, tmp_path):
    one = start_song(library, tmp_path, seed=1, songs="a")
    two = start_song(library, tmp_path, seed=2, songs="b")
    write_all(one, library)
    write_all(two, library)
    assert any(
        path.read_bytes() != (two / path.relative_to(one)).read_bytes() for path in one.rglob("*.mid")
    )


def test_variants_of_same_section_differ(library, tmp_path):
    folder = start_song(library, tmp_path, "driving-rock")
    write_instrument(folder, "drums", library)
    a = (folder / "chorus-a" / "drums.mid").read_bytes()
    b = (folder / "chorus-b" / "drums.mid").read_bytes()
    assert a != b


def test_instrument_absent_from_reference_section_is_skipped(library, tmp_path):
    folder = start_song(library, tmp_path, "dark-hypnotic")
    write_instrument(folder, "drums", library)  # the intro is bass only
    write_instrument(folder, "bass", library)
    assert not (folder / "intro-a" / "drums.mid").exists()
    assert (folder / "intro-a" / "bass.mid").exists()


def test_instrument_missing_from_the_whole_reference_raises(library, tmp_path):
    folder = start_song(library, tmp_path)
    ref = library / "slowburn-ballad" / "song.json"
    data = json.loads(ref.read_text())
    for section in data["sections"].values():
        section["instruments"] = [i for i in section["instruments"] if i != "keys"]
    ref.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="keys"):
        write_instrument(folder, "keys", library)


def test_writing_never_touches_the_library(library, tmp_path):
    def snapshot():
        return {p: p.read_bytes() for p in library.rglob("*") if p.is_file()}

    before = snapshot()
    write_all(start_song(library, tmp_path), library)
    assert snapshot() == before


@pytest.mark.parametrize("ref", PILOTS)
@pytest.mark.parametrize("far", [False, True])
@pytest.mark.parametrize("seed", range(5))
def test_all_four_instruments_pass_check_song(library, tmp_path, ref, far, seed):
    entry = next(e for e in load_catalog(library) if e.song.id == ref)
    key = transpose_key(entry.song.key, 6) if far else entry.song.key
    folder = start_song(library, tmp_path, ref, key=key, seed=seed)
    write_all(folder, library)
    assert check_song(folder) == []
    assert list(sheet(folder)["written"]) == list(ORDER)
    for midi in folder.rglob("*.mid"):
        assert read_pattern(midi)


def test_cli_write_order_error_exit_1(library, tmp_path, capsys):
    folder = start_song(library, tmp_path)
    assert main(["write", "bass", str(folder), "--library", str(library)]) == 1
    assert "drums" in capsys.readouterr().err
    assert main(["write", "drums", str(folder), "--library", str(library)]) == 0
    assert "verse-a/drums.mid" in capsys.readouterr().out
    assert main(["write", "drums", str(folder), "--library", str(library)]) == 1
