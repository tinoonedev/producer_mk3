"""Runs against the real Abbey Road kit when it is installed. Read-only."""

import pytest

from producer.drumkit import DEFAULT_KIT_DIR, build_index, list_entries

pytestmark = pytest.mark.skipif(not DEFAULT_KIT_DIR.is_dir(), reason="Abbey Road kit not installed")


def snapshot(root):
    return sorted((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


def test_real_kit_indexes():
    before = snapshot(DEFAULT_KIT_DIR)
    index = build_index(DEFAULT_KIT_DIR)
    entries = index["entries"]
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids))
    assert len(entries) + len(index["skipped"]) == 1000  # Open Kit: 750 grooves and 250 fills
    kinds = [e["kind"] for e in entries]
    assert kinds.count("groove") > 700 and kinds.count("fill") > 230
    assert snapshot(DEFAULT_KIT_DIR) == before  # the kit is untouched


def test_real_kit_has_pad_safe_grooves_for_a_rock_song():
    entries = build_index(DEFAULT_KIT_DIR)["entries"]
    index = {"kit": "Open Kit", "entries": entries, "skipped": []}
    found = list_entries(index, style="hard-rock", bpm=112, energy=3, kind="groove", meter=4)
    assert found and all(e["pad_safe"] and e["meter"] == 4 for e in found)
