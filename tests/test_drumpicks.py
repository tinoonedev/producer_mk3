from collections import defaultdict

import pytest
from kit_fixture import kit_dir, kit_index  # noqa: F401  (fixtures)

from producer.authoring import Note, read_pattern, tidy
from producer.drumpicks import choose_fill, fill_bars, library_drum_notes, vary_library
from producer.feel import load_profile


def entry(index, entry_id):
    return next(e for e in index["entries"] if e["id"] == entry_id)


def bar_of(notes, bar, beats=4):
    return [n for n in notes if bar * beats <= n.start < (bar + 1) * beats]


def shape(notes, shift=0.0):
    return sorted((round(n.start - shift, 6), n.pitch, n.velocity) for n in notes)


def test_two_bar_groove_tiles_into_four_bars(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    notes = library_drum_notes(kit_dir, groove, None, bars=4, beats_per_bar=4)
    assert shape(bar_of(notes, 2), shift=8) == shape(bar_of(notes, 0))
    assert shape(bar_of(notes, 3), shift=8) == shape(bar_of(notes, 1))


def test_timing_is_kept_exactly(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    notes = library_drum_notes(kit_dir, groove, None, bars=2, beats_per_bar=4)
    source = read_pattern(kit_dir / groove["file"])
    assert shape(notes) == shape(source)


def test_three_bars_end_on_the_groove_first_bar(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    notes = library_drum_notes(kit_dir, groove, None, bars=3, beats_per_bar=4)
    assert shape(bar_of(notes, 2), shift=8) == shape(bar_of(notes, 0))
    assert max(n.start for n in notes) < 12


def test_fill_bars():
    assert fill_bars(4) == [3]
    assert fill_bars(8) == [7]
    assert fill_bars(12) == [7, 11]
    assert fill_bars(16) == [7, 15]


def test_twelve_bars_get_fills_on_bars_7_and_11(kit_dir, kit_index):
    groove, fill = entry(kit_index, "hard-rock-06-01"), entry(kit_index, "hard-rock-06-16")
    notes = library_drum_notes(kit_dir, groove, fill, bars=12, beats_per_bar=4)
    for bar in (7, 11):
        assert shape(bar_of(notes, bar), shift=bar * 4) == shape(read_pattern(kit_dir / fill["file"]))
    assert any(n.pitch == 36 for n in bar_of(notes, 6))
    assert any(n.pitch == 36 for n in bar_of(notes, 8))


def test_fill_replaces_its_bar(kit_dir, kit_index):
    groove, fill = entry(kit_index, "hard-rock-06-01"), entry(kit_index, "hard-rock-06-16")
    notes = library_drum_notes(kit_dir, groove, fill, bars=4, beats_per_bar=4)
    assert not any(n.pitch in (36, 42) for n in bar_of(notes, 3))  # no groove note in the fill bar
    assert any(n.pitch == 43 for n in bar_of(notes, 3))
    assert not any(n.pitch in (43, 45, 47) for n in notes if n.start < 12)


def test_no_fill_when_none(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    notes = library_drum_notes(kit_dir, groove, None, bars=4, beats_per_bar=4)
    assert any(n.pitch == 36 for n in bar_of(notes, 3))


def test_one_bar_section_is_refused(kit_dir, kit_index):
    with pytest.raises(ValueError, match="at least 2 bars"):
        library_drum_notes(kit_dir, entry(kit_index, "hard-rock-06-01"), None, bars=1, beats_per_bar=4)


def test_meter_mismatch_is_refused(kit_dir, kit_index):
    with pytest.raises(ValueError, match="3/4"):
        library_drum_notes(kit_dir, entry(kit_index, "hard-rock-06-01"), None, bars=4, beats_per_bar=3)


def test_overlapping_same_pitch_notes_are_tidied(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-03")  # ride 51 is struck again while still sounding
    notes = library_drum_notes(kit_dir, groove, None, bars=4, beats_per_bar=4)
    by_pitch = defaultdict(list)
    for n in notes:
        by_pitch[n.pitch].append(n)
    for same in by_pitch.values():
        same.sort(key=lambda n: n.start)
        for a, b in zip(same, same[1:]):
            assert a.start + a.length <= b.start + 1e-9


def test_choose_fill_is_stable_and_stays_in_the_set(kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    first = choose_fill(kit_index, groove, seed="s1", variant=0, extended=False)
    assert first == choose_fill(kit_index, groove, seed="s1", variant=0, extended=False)
    assert first["style"] == groove["style"] and first["set"] == groove["set"]
    assert first["kind"] == "fill" and first["bars"] == 1


def test_choose_fill_changes_with_the_variant(kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    zero = choose_fill(kit_index, groove, seed="s1", variant=0, extended=False)
    one = choose_fill(kit_index, groove, seed="s1", variant=1, extended=False)
    assert zero["id"] != one["id"]  # two pad-safe fills in the set


def test_choose_fill_skips_extended_fills_unless_allowed(kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    plain = {choose_fill(kit_index, groove, seed="s", variant=v, extended=False)["id"] for v in range(6)}
    assert plain == {"hard-rock-06-16", "hard-rock-06-17"}
    wide = {choose_fill(kit_index, groove, seed="s", variant=v, extended=True)["id"] for v in range(6)}
    assert "hard-rock-06-18" in wide


def test_choose_fill_is_none_when_the_set_has_no_fill(kit_index):
    assert choose_fill(kit_index, entry(kit_index, "progressive-rock-03-01"), seed="s", variant=0, extended=False) is None


# ---- variants -------------------------------------------------------------

def sample(bars=8):
    """A human-played style groove: backbone, hats, plus a pedal hat, a note outside the pads and a tom."""
    notes = []
    for bar in range(bars):
        b = bar * 4
        notes += [Note(b, 0.25, 36, 100), Note(b + 2, 0.25, 36, 100)]
        notes += [Note(b + 1, 0.25, 38, 100), Note(b + 3, 0.25, 38, 100)]
        notes += [Note(b + i / 2, 0.2, 42, 80) for i in range(8)]
        notes += [Note(b + 0.5, 0.2, 44, 70), Note(b + 2.5, 0.2, 60, 70), Note(b + 3.5, 0.2, 43, 90)]
    return tidy(notes, bars * 4)


def vary(variant, notes=None, seed="s"):
    return vary_library(
        sample() if notes is None else notes, bars=8, beats_per_bar=4, bpm=100,
        variant=variant, seed=seed, profile=load_profile(),
    )


def key_of(note):
    return (note.start, note.pitch)


def test_variant_zero_is_the_file_as_played():
    assert vary(0) == sample()


def test_same_inputs_give_identical_notes():
    assert vary(1) == vary(1)


def test_different_variants_differ():
    assert len({tuple(vary(v)) for v in range(1, 6)}) > 1


def test_first_bar_is_untouched():
    assert bar_of(vary(1), 0) == bar_of(sample(), 0)
    assert bar_of(vary(2), 0) == bar_of(sample(), 0)


def test_original_notes_never_move():
    original, out = sample(), vary(3)
    kept = {key_of(n) for n in out}
    for n in original:
        if key_of(n) not in kept:  # a removal: only an off-beat hat or ride
            assert n.pitch in (42, 51) and abs(n.start - round(n.start)) > 0.12


def test_other_notes_are_never_touched():
    original, out = sample(), vary(4)
    kept = {(n.start, n.pitch, n.velocity) for n in out}
    for n in original:
        if n.pitch in (44, 60, 43):
            assert (n.start, n.pitch, n.velocity) in kept


def test_kick_and_snare_on_the_beats_survive():
    original, out = sample(), vary(5)
    kept = {key_of(n) for n in out}
    assert all(key_of(n) in kept for n in original if n.pitch in (36, 38))


def test_at_most_two_changes_per_bar():
    for variant in range(1, 8):
        original, out = sample(), vary(variant)
        before, after = {key_of(n) for n in original}, {key_of(n) for n in out}
        for bar in range(8):
            gone = [k for k in before - after if bar * 4 <= k[0] < (bar + 1) * 4]
            new = [k for k in after - before if bar * 4 <= k[0] < (bar + 1) * 4]
            assert len(gone) + len(new) <= 2, (variant, bar)


def test_added_notes_sit_near_a_sixteenth():
    before = {key_of(n) for n in sample()}
    added = [n for v in range(1, 8) for n in vary(v) if key_of(n) not in before]
    assert added
    for n in added:
        assert abs(n.start - round(n.start * 4) / 4) <= 0.06 + 1e-6


def test_library_drum_notes_applies_the_variant(kit_dir, kit_index):
    groove = entry(kit_index, "hard-rock-06-01")
    plain = library_drum_notes(kit_dir, groove, None, bars=8, beats_per_bar=4)
    varied = [
        library_drum_notes(kit_dir, groove, None, bars=8, beats_per_bar=4, bpm=112, variant=v, seed="s")
        for v in range(1, 6)
    ]
    assert any(v != plain for v in varied)
    assert all(bar_of(v, 0) == bar_of(plain, 0) for v in varied)
