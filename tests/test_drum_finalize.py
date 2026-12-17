import pytest
from kit_fixture import kit_dir, kit_index  # noqa: F401  (fixtures)
from test_generate import library, start_song  # noqa: F401  (fixtures and helpers)

from producer.authoring import Note, read_pattern, write_pattern
from producer.drumkit import save_index
from producer.drumpicks import DrumChoices
from producer.feel import load_profile
from producer.finalize import finalize_song, library_kick_offsets
from producer.generate import write_instrument

SLOWBURN_BPM = 80
PUSH_BEATS = 10 * SLOWBURN_BPM / 60000  # the pilot's drum push, 10 ms


@pytest.fixture
def song(library, tmp_path, kit_dir, kit_index):  # noqa: F811
    """A slowburn song with kit drums in verse-a only, then bass."""
    folder = start_song(library, tmp_path)
    index_path = tmp_path / "drum-index.json"
    save_index(kit_index, index_path)
    picks = DrumChoices(grooves={"verse-a": "hard-rock-06-01"}, no_fill=True, kit_dir=kit_dir, index_path=index_path)
    write_instrument(folder, "drums", library, drums=picks)
    write_instrument(folder, "bass", library)
    return folder


def by_pitch(notes):
    return sorted(notes, key=lambda n: (n.pitch, n.start))


def finalized(out, section, instrument):
    return read_pattern(next(out.glob(f"*-{section}-{instrument}.mid")))


def test_library_kick_offsets_values():
    notes = [Note(2.03, 0.25, 36, 100), Note(1.0, 0.25, 38, 100), Note(0.0, 0.25, 36, 100)]
    got = library_kick_offsets(notes, push_ms=10, bpm=80)
    assert set(got) == {0.0, 2.0}  # kicks only, keyed by the sixteenth they belong to
    assert got[2.0] == pytest.approx(0.03 + PUSH_BEATS)
    assert got[0.0] == pytest.approx(PUSH_BEATS)


def test_library_drums_get_only_the_push(song, tmp_path):
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    written = by_pitch(read_pattern(song / "verse-a" / "drums.mid"))
    final = by_pitch(finalized(out, "verse-a", "drums"))
    assert len(final) == len(written)
    for before, after in zip(written, final):
        assert after.pitch == before.pitch
        assert after.velocity == before.velocity
        assert after.start == pytest.approx(before.start + PUSH_BEATS, abs=0.003)


def test_other_sections_are_still_humanized(song, tmp_path):
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    written = by_pitch(read_pattern(song / "chorus-a" / "drums.mid"))
    final = by_pitch(finalized(out, "chorus-a", "drums"))
    moved = [abs(a.start - (b.start + PUSH_BEATS)) for b, a in zip(written, final)]
    assert max(moved) > 0.004  # jitter on top of the push


def test_bass_follows_a_late_kick(song, tmp_path):
    # a kick played 0.03 beats late on beat 3, and a grid-perfect bass note on it
    write_pattern(
        song / "verse-a" / "drums.mid", bpm=80, time_sig=(4, 4), bars=16,
        notes=[Note(0.0, 0.25, 36, 100), Note(2.03, 0.25, 36, 100), Note(1.0, 0.25, 38, 100), Note(3.0, 0.25, 38, 100)],
    )
    write_pattern(
        song / "verse-a" / "bass.mid", bpm=80, time_sig=(4, 4), bars=16,
        notes=[Note(0.0, 1.0, 40, 90), Note(2.0, 1.0, 40, 90)],
    )
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    late_kick = next(n for n in finalized(out, "verse-a", "drums") if n.pitch == 36 and 1.5 < n.start < 2.5)
    on_kick = next(n for n in finalized(out, "verse-a", "bass") if 1.5 < n.start < 2.5)
    assert late_kick.start == pytest.approx(2.03 + PUSH_BEATS, abs=0.003)
    assert on_kick.start == pytest.approx(late_kick.start, abs=0.01)
