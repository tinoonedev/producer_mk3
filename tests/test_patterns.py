import json
from pathlib import Path

import pytest

from producer.authoring import read_pattern
from producer.cli import main
from producer.generate import write_instrument
from producer.patterns import PatternError, guitar_notes, pattern_ids
from producer.sanity import check_song
from producer.theory import chord_root_pc
from producer.validate import NOTE_RANGES

from test_generate import library, sheet, start_song  # noqa: F401  (fixtures and helpers)

PATTERNS = Path(__file__).parent.parent / "patterns" / "guitar"
SAMPLE = ["Am", "F", "C", "G", "Am", "F", "G", "Am"]


def test_index_lists_every_pattern_once():
    ids = pattern_ids(PATTERNS)
    assert len(ids) == len(set(ids)) == 28
    assert {"forward-roll", "pop-rock", "gallop"} <= set(ids)


def test_notes_on_the_phrase_chords_match_the_file_exactly():
    got = guitar_notes(PATTERNS, "forward-roll", SAMPLE, 4, 8)
    assert got == read_pattern(PATTERNS / "arpeggios" / "8-bar" / "forward-roll.mid")


def test_four_bar_section_uses_the_four_bar_phrase():
    got = guitar_notes(PATTERNS, "pop-rock", SAMPLE[:4], 4, 4)
    assert got == read_pattern(PATTERNS / "strums" / "4-bar" / "pop-rock.mid")


def test_retargets_each_bar_onto_the_section_chords():
    chords = ["D", "Bm", "G", "A"]
    notes = guitar_notes(PATTERNS, "forward-roll", chords, 4, 4)
    for bar, chord in enumerate(chords):
        bar_notes = [n for n in notes if bar * 4 <= n.start < bar * 4 + 4]
        assert min(n.pitch for n in bar_notes) % 12 == chord_root_pc(chord)


def test_every_pattern_fits_the_guitar_range_on_awkward_chords():
    low, high = NOTE_RANGES["guitar"]
    chords = ["F#m", "Eb", "Bb", "C#"] * 2
    for pid in pattern_ids(PATTERNS):
        try:
            notes = guitar_notes(PATTERNS, pid, chords, 4, 8)
        except PatternError:
            continue  # the 3/4 patterns refuse a 4/4 song
        assert notes and all(low <= n.pitch <= high for n in notes), pid


def test_longer_sections_tile_the_phrase():
    chords = SAMPLE * 2  # 16 bars
    notes = guitar_notes(PATTERNS, "gallop", chords, 4, 16)
    assert max(n.start for n in notes) > 60
    first = [n for n in notes if n.start < 32]
    second = [n for n in notes if n.start >= 32]
    assert [(n.start + 32, n.pitch, n.velocity) for n in first] == [
        (n.start, n.pitch, n.velocity) for n in second
    ]


def test_twelve_bars_use_three_four_bar_phrases():
    notes = guitar_notes(PATTERNS, "pop-rock", ["Am", "F", "C", "G"] * 3, 4, 12)
    assert 40 < max(n.start for n in notes) < 48


def test_section_length_that_is_not_four_or_eight_is_refused():
    with pytest.raises(PatternError, match="4 or 8"):
        guitar_notes(PATTERNS, "pop-rock", ["Am"] * 6, 4, 6)


def test_meter_mismatch_is_refused():
    with pytest.raises(PatternError, match="3/4"):
        guitar_notes(PATTERNS, "waltz", SAMPLE[:4], 4, 4)
    with pytest.raises(PatternError, match="4/4"):
        guitar_notes(PATTERNS, "pop-rock", ["Am"] * 4, 3, 4)


def test_unknown_pattern_is_refused_and_names_the_choices():
    with pytest.raises(PatternError, match="forward-roll"):
        guitar_notes(PATTERNS, "no-such-pattern", SAMPLE[:4], 4, 4)


def test_missing_patterns_folder_is_a_clear_error(tmp_path):
    with pytest.raises(PatternError, match="patterns"):
        guitar_notes(tmp_path / "nope", "pop-rock", SAMPLE[:4], 4, 4)


# ---- through the engine and the CLI -------------------------------------


def prepare(library, tmp_path):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library)
    write_instrument(folder, "bass", library)
    return folder


def test_write_guitar_with_a_pattern_writes_the_pattern_and_records_it(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    files, warnings = write_instrument(
        folder, "guitar", library, guitar_patterns={"*": "pop-rock"}, patterns_dir=PATTERNS
    )
    assert files and not warnings
    assert sheet(folder)["guitar_patterns"] == {p.parent.name: "pop-rock" for p in files}
    low, high = NOTE_RANGES["guitar"]
    for path in files:
        notes = read_pattern(path)
        assert notes and all(low <= n.pitch <= high for n in notes)


ENERGY_LADDER = {  # lighter patterns on quieter sections, so density rises with energy
    "intro-a": "anthem-held", "outro-a": "anthem-held",
    "verse-a": "forward-roll", "verse-b": "forward-roll",
    "bridge-a": "push-offbeats",
    "chorus-a": "palm-mute-eighths", "chorus-b": "palm-mute-eighths", "chorus-c": "palm-mute-eighths",
}


def test_patterns_matched_to_energy_pass_the_whole_song_check(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    write_instrument(folder, "guitar", library, guitar_patterns=ENERGY_LADDER, patterns_dir=PATTERNS)
    assert check_song(folder) == []


def test_one_dense_pattern_on_every_section_is_flagged_by_the_check(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    write_instrument(folder, "guitar", library, guitar_patterns={"*": "pop-rock"}, patterns_dir=PATTERNS)
    assert any("is denser than" in failure for failure in check_song(folder))


def test_a_section_named_on_its_own_is_written_even_where_the_reference_has_no_guitar(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    files, _ = write_instrument(
        folder, "guitar", library, guitar_patterns={"bridge-a": "forward-roll"}, patterns_dir=PATTERNS
    )
    assert folder / "bridge-a" / "guitar.mid" in files
    listed = json.loads((folder / "song.json").read_text())["sections"]["bridge-a"]["instruments"]
    assert "guitar" in listed


def test_per_section_choice_overrides_the_default_and_others_stay_on_the_reference(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    files, _ = write_instrument(
        folder, "guitar", library, guitar_patterns={"verse-a": "forward-roll"}, patterns_dir=PATTERNS
    )
    assert sheet(folder)["guitar_patterns"] == {"verse-a": "forward-roll"}
    assert len(files) > 1  # the other guitar sections still came from the reference


def test_unknown_section_in_the_choice_is_refused_before_anything_is_written(library, tmp_path):  # noqa: F811
    folder = prepare(library, tmp_path)
    with pytest.raises(ValueError, match="no-such-section"):
        write_instrument(
            folder, "guitar", library,
            guitar_patterns={"no-such-section": "pop-rock"}, patterns_dir=PATTERNS,
        )
    assert not list(folder.glob("*/guitar.mid"))


def test_pattern_choice_is_only_for_guitar(library, tmp_path):  # noqa: F811
    folder = start_song(library, tmp_path)
    with pytest.raises(ValueError, match="guitar"):
        write_instrument(folder, "drums", library, guitar_patterns={"*": "pop-rock"})


def test_cli_write_guitar_with_pattern(library, tmp_path, capsys):  # noqa: F811
    folder = prepare(library, tmp_path)
    code = main([
        "write", "guitar", str(folder), "--library", str(library),
        "--pattern", "gallop", "--section", "intro-a=forward-roll",
        "--patterns-dir", str(PATTERNS),
    ])
    assert code == 0
    recorded = json.loads((folder / "song.json").read_text())["sheet"]["guitar_patterns"]
    assert recorded["intro-a"] == "forward-roll"


def test_cli_rejects_a_bad_section_flag(library, tmp_path, capsys):  # noqa: F811
    folder = prepare(library, tmp_path)
    code = main([
        "write", "guitar", str(folder), "--library", str(library),
        "--section", "intro-a", "--patterns-dir", str(PATTERNS),
    ])
    assert code == 1
    assert "KEY=ID" in capsys.readouterr().err
