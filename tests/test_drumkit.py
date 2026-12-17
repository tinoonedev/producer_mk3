import pytest
from kit_fixture import kit_dir, kit_index  # noqa: F401  (fixtures)

from producer.drumkit import KitError, build_index, list_entries, load_index, save_index


def by_id(index):
    return {entry["id"]: entry for entry in index["entries"]}


def test_ids_are_style_set_file(kit_index):
    ids = [e["id"] for e in kit_index["entries"]]
    assert {"hard-rock-06-01", "hard-rock-06-16", "funk-01-01", "progressive-rock-03-01"} <= set(ids)
    assert len(ids) == len(set(ids))
    assert ids == sorted(ids)


def test_fields_for_the_basic_groove(kit_index):
    entry = by_id(kit_index)["hard-rock-06-01"]
    assert entry["kind"] == "groove"
    assert entry["bpm"] == 112
    assert entry["bars"] == 2
    assert entry["meter"] == 4
    assert entry["notes"] == [36, 38, 42]
    assert entry["pad_safe"] is True
    assert entry["label"] == "8th Hat Closed"
    assert entry["set_label"] == "Coopa"
    assert entry["style"] == "hard-rock"
    assert entry["kick_steps"] == [0, 8]
    assert entry["snare_steps"] == [4, 12]
    assert entry["file"] == "Open Kit/02 Hard Rock/06 Coopa 112BPM/01 8th Hat Closed.mid"
    assert set(entry) == {
        "id", "kind", "style", "set", "set_label", "bpm", "meter", "bars", "label",
        "notes", "pad_safe", "density", "kick_steps", "snare_steps", "file",
    }


def test_extended_notes_are_not_pad_safe(kit_index):
    found = by_id(kit_index)
    assert found["hard-rock-06-02"]["pad_safe"] is False
    assert 92 in found["hard-rock-06-02"]["notes"]
    assert found["hard-rock-06-18"]["pad_safe"] is False
    assert found["hard-rock-06-03"]["pad_safe"] is True


def test_fills_are_one_bar(kit_index):
    entry = by_id(kit_index)["hard-rock-06-16"]
    assert entry["kind"] == "fill"
    assert entry["bars"] == 1


def test_seven_four_is_kept_and_five_eight_is_skipped(kit_index):
    assert by_id(kit_index)["progressive-rock-03-01"]["meter"] == 7
    assert any("5/8" in item["reason"] for item in kit_index["skipped"])
    assert not any(e["id"].startswith("reggae-ska") for e in kit_index["entries"])


def test_tight_kit_is_ignored(kit_index):
    assert all(e["file"].startswith("Open Kit/") for e in kit_index["entries"])


def test_the_kit_folder_is_never_written(kit_dir):
    def snapshot():
        return sorted((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in kit_dir.rglob("*"))

    before = snapshot()
    build_index(kit_dir)
    assert snapshot() == before


def test_missing_kit_folder_is_a_clear_error(tmp_path):
    with pytest.raises(KitError, match="kit folder"):
        build_index(tmp_path / "nope")


def test_save_refuses_to_overwrite_and_load_names_the_path(kit_index, tmp_path):
    path = tmp_path / "out" / "index.json"
    save_index(kit_index, path)
    assert load_index(path) == kit_index
    with pytest.raises(FileExistsError):
        save_index(kit_index, path)
    missing = tmp_path / "missing.json"
    with pytest.raises(KitError, match="missing.json"):
        load_index(missing)
    bad = tmp_path / "bad.json"
    bad.write_text("{}")
    with pytest.raises(KitError, match="bad.json"):
        load_index(bad)


def ids_of(entries):
    return [e["id"] for e in entries]


def test_default_hides_extended_files(kit_index):
    shown = ids_of(list_entries(kit_index))
    assert "hard-rock-06-01" in shown
    assert "hard-rock-06-02" not in shown and "hard-rock-06-18" not in shown
    assert "hard-rock-06-02" in ids_of(list_entries(kit_index, extended=True))


def test_filters_by_style_kind_and_meter(kit_index):
    assert set(ids_of(list_entries(kit_index, style="funk"))) == {"funk-01-01", "funk-01-16"}
    assert {e["kind"] for e in list_entries(kit_index, kind="fill")} == {"fill"}
    assert ids_of(list_entries(kit_index, meter=7)) == ["progressive-rock-03-01"]


def test_tempo_window_is_fifteen_percent(kit_index):
    near = ids_of(list_entries(kit_index, bpm=100))  # window 85 to 115
    assert "hard-rock-06-01" in near and "funk-01-01" in near
    assert "progressive-rock-03-01" not in near  # 123 BPM
    assert "progressive-rock-03-01" in ids_of(list_entries(kit_index, bpm=100, any_tempo=True))


def test_closest_tempo_first(kit_index):
    order = ids_of(list_entries(kit_index, bpm=110, any_tempo=True))
    assert order.index("funk-01-01") < order.index("progressive-rock-03-01")  # 107 before 123
    assert order.index("hard-rock-06-01") < order.index("progressive-rock-03-01")


def test_energy_orders_by_density(kit_index):
    grooves = list_entries(kit_index, kind="groove", energy=1)
    assert grooves[0]["id"] == "hard-rock-06-03"  # the sparsest pad-safe groove
    assert list_entries(kit_index, kind="groove", energy=5)[0]["id"] == "funk-01-01"  # the densest


def test_two_files_with_one_number_get_distinct_ids(tmp_path):
    # the real kit has "14 16th Cym Ghost" and "14 16th Cym Multi" in one set
    from kit_fixture import _backbone, _midi, make_kit

    kit = make_kit(tmp_path)
    rock = kit / "Open Kit" / "02 Hard Rock" / "06 Coopa 112BPM"
    _midi(rock / "01 8th Hat Open.mid", _backbone(2))
    index = build_index(kit)
    ids = [e["id"] for e in index["entries"] if e["set"] == 6 and e["style"] == "hard-rock"]
    assert "hard-rock-06-01" in ids and "hard-rock-06-01b" in ids
    by_id = {e["id"]: e["label"] for e in index["entries"]}
    assert by_id["hard-rock-06-01"] == "8th Hat Closed"  # filename order decides who keeps the plain id
    assert by_id["hard-rock-06-01b"] == "8th Hat Open"
