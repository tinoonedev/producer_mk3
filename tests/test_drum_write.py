import json

import pytest
from kit_fixture import kit_dir, kit_index  # noqa: F401  (fixtures)
from test_generate import library, sheet, start_song  # noqa: F401  (fixtures and helpers)

from producer.authoring import read_pattern
from producer.drumkit import save_index
from producer.drumpicks import DrumChoices
from producer.generate import write_instrument
from producer.sanity import check_song
from producer.validate import validate_song_dir

KICK = 36


def choices(tmp_path, kit_dir, kit_index, grooves, **more):  # noqa: F811
    index_path = tmp_path / "drum-index.json"
    if not index_path.exists():
        save_index(kit_index, index_path)
    return DrumChoices(grooves=grooves, kit_dir=kit_dir, index_path=index_path, **more)


def record(folder):
    return sheet(folder)["drum_patterns"]


def test_pick_writes_the_kit_groove_and_records_it(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    files, _ = write_instrument(folder, "drums", library, drums=ch)
    assert folder / "verse-a" / "drums.mid" in files
    notes = read_pattern(folder / "verse-a" / "drums.mid")
    assert [round(n.start, 3) for n in notes if n.pitch == KICK and n.start < 8] == [0.0, 2.0, 4.0, 6.0]
    entry = record(folder)["verse-a"]
    assert entry["groove"] == "hard-rock-06-01"
    assert entry["fill"] in ("hard-rock-06-16", "hard-rock-06-17")  # a 16-bar energy 2 section
    assert entry["variant"] == 0 and entry["extended"] is False
    assert validate_song_dir(folder) == []


def test_unpicked_sections_still_come_from_the_reference(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    picked = start_song(library, tmp_path, songs="picked")
    plain = start_song(library, tmp_path, songs="plain")
    write_instrument(plain, "drums", library)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    write_instrument(picked, "drums", library, drums=ch)
    assert (picked / "chorus-a" / "drums.mid").read_bytes() == (plain / "chorus-a" / "drums.mid").read_bytes()
    assert set(record(picked)) == {"verse-a"}


def test_second_use_of_a_groove_gets_the_next_variant(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"*": "hard-rock-06-01"}))
    found = record(folder)
    assert [found[k]["variant"] for k in ("verse-a", "chorus-a", "verse-b")] == [0, 1, 2]
    assert "intro-a" not in found  # the reference has no drums there, and "*" does not force them


def test_different_grooves_each_start_at_variant_zero(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01", "chorus-a": "hard-rock-06-03"})
    write_instrument(folder, "drums", library, drums=ch)
    assert record(folder)["verse-a"]["variant"] == 0 and record(folder)["chorus-a"]["variant"] == 0


def test_explicit_variant_wins_and_changes_the_notes(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    one = start_song(library, tmp_path, songs="one")
    two = start_song(library, tmp_path, songs="two")
    grooves = {"verse-a": "hard-rock-06-01"}
    write_instrument(one, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, grooves))
    write_instrument(two, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, grooves, variants={"verse-a": 4}))
    assert record(two)["verse-a"]["variant"] == 4
    assert (one / "verse-a" / "drums.mid").read_bytes() != (two / "verse-a" / "drums.mid").read_bytes()


def test_extended_pick_needs_the_flag_and_warns(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    plain = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-02"})
    with pytest.raises(ValueError, match="--extended"):
        write_instrument(folder, "drums", library, drums=plain)
    assert not list(folder.rglob("*.mid"))
    wide = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-02"}, extended=True)
    _, warnings = write_instrument(folder, "drums", library, drums=wide)
    assert any("verse-a" in w and "unverified" in w for w in warnings)
    assert record(folder)["verse-a"]["extended"] is True
    assert validate_song_dir(folder) == []


def test_written_song_passes_check(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    sparse, middle, dense = "hard-rock-06-03", "hard-rock-06-01", "funk-01-01"  # 8, 12 and 20 notes per bar
    grooves = {
        "verse-a": sparse, "verse-b": sparse, "bridge-a": middle,
        "chorus-a": dense, "chorus-b": dense, "chorus-c": dense,
    }
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, grooves))
    # sparse is the kit file that strikes a ride while it sounds; density follows energy
    assert check_song(folder) == []


def test_one_groove_everywhere_is_flagged_by_the_density_check(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"*": "hard-rock-06-03"}))
    assert any("denser than" in message for message in check_song(folder))


def test_a_section_named_on_its_own_is_written_where_the_reference_has_no_drums(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"intro-a": "hard-rock-06-01"}))
    assert (folder / "intro-a" / "drums.mid").exists()
    assert "drums" in json.loads((folder / "song.json").read_text())["sections"]["intro-a"]["instruments"]
    assert record(folder)["intro-a"]["fill"] is None  # energy 1: no fill


def test_no_fill_flag(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"}, no_fill=True)
    write_instrument(folder, "drums", library, drums=ch)
    assert record(folder)["verse-a"]["fill"] is None


def test_unknown_id_and_unknown_section_are_refused(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    with pytest.raises(ValueError, match="unknown drum pattern"):
        write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-99"}))
    with pytest.raises(ValueError, match="no section"):
        write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"nope": "hard-rock-06-01"}))
    assert not list(folder.rglob("*.mid"))


def test_missing_kit_folder_writes_nothing(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    before = (folder / "song.json").read_bytes()
    ch = choices(tmp_path, tmp_path / "no-kit", kit_index, {"verse-a": "hard-rock-06-01"})
    with pytest.raises(ValueError, match="kit folder"):
        write_instrument(folder, "drums", library, drums=ch)
    assert (folder / "song.json").read_bytes() == before
    assert not list(folder.rglob("*.mid"))


def test_index_names_a_file_the_kit_lost(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    before = (folder / "song.json").read_bytes()
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    (kit_dir / "Open Kit" / "02 Hard Rock" / "06 Coopa 112BPM" / "01 8th Hat Closed.mid").unlink()
    with pytest.raises(FileNotFoundError, match="01 8th Hat Closed"):
        write_instrument(folder, "drums", library, drums=ch)
    assert (folder / "song.json").read_bytes() == before
    assert not list(folder.rglob("*.mid"))


def test_meter_mismatch_names_both_meters(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    data = json.loads((folder / "song.json").read_text())
    data["time_sig"] = [3, 4]
    (folder / "song.json").write_text(json.dumps(data))
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    with pytest.raises(ValueError, match=r"4/4 but the song is 3/4"):
        write_instrument(folder, "drums", library, drums=ch)
    assert not list(folder.rglob("*.mid"))


def test_redo_reuses_the_recorded_picks_and_bumps_the_take(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    write_instrument(folder, "drums", library, drums=ch)
    write_instrument(folder, "bass", library)
    again = DrumChoices(grooves={}, kit_dir=kit_dir, index_path=tmp_path / "drum-index.json")
    _, warnings = write_instrument(folder, "drums", library, redo=True, drums=again)
    assert sheet(folder)["takes"] == {"drums": 1}
    assert record(folder)["verse-a"]["groove"] == "hard-rock-06-01"
    assert len(warnings) == 1 and "bass" in warnings[0]


def test_picks_are_refused_for_other_instruments(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library)
    ch = choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"})
    with pytest.raises(ValueError, match="only for drums"):
        write_instrument(folder, "bass", library, drums=ch)


def test_redo_with_a_new_pick_keeps_the_other_recorded_sections(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"verse-a": "hard-rock-06-01"}))
    more = DrumChoices(grooves={"chorus-a": "funk-01-01"}, kit_dir=kit_dir, index_path=tmp_path / "drum-index.json")
    write_instrument(folder, "drums", library, redo=True, drums=more)
    found = record(folder)
    assert found["verse-a"]["groove"] == "hard-rock-06-01"  # still his earlier pick
    assert found["chorus-a"]["groove"] == "funk-01-01"


def test_redo_can_replace_one_recorded_pick(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    first = {"verse-a": "hard-rock-06-01", "chorus-a": "funk-01-01"}
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, first))
    swap = DrumChoices(grooves={"chorus-a": "hard-rock-06-03"}, kit_dir=kit_dir, index_path=tmp_path / "drum-index.json")
    write_instrument(folder, "drums", library, redo=True, drums=swap)
    found = record(folder)
    assert found["verse-a"]["groove"] == "hard-rock-06-01"
    assert found["chorus-a"]["groove"] == "hard-rock-06-03"


def test_redo_with_a_star_pick_replaces_every_recorded_pick(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library, drums=choices(tmp_path, kit_dir, kit_index, {"verse-a": "funk-01-01"}))
    everywhere = DrumChoices(grooves={"*": "hard-rock-06-01"}, kit_dir=kit_dir, index_path=tmp_path / "drum-index.json")
    write_instrument(folder, "drums", library, redo=True, drums=everywhere)
    assert {v["groove"] for v in record(folder).values()} == {"hard-rock-06-01"}
