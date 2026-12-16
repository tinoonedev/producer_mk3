import json
import statistics

import mido
import pytest

from producer.authoring import Note, read_pattern, tidy, write_pattern
from producer.cli import main
from producer.feel import (
    VOICES,
    build_profile,
    humanize_notes,
    load_profile,
    save_profile,
)

TPB = 96
EMPTY = {"source": "test", "files": 0, "voices": {}}


def write_groove(path, *, bars=4, snare_late=10, extra=()):
    """A drum groove at tpb 96: kicks on 1 and 3, snares on 2 and 4 (late), hats on the 'and'."""
    events = []  # (tick, note)
    for bar in range(bars):
        base = bar * 4 * TPB
        for beat in (0, 2):
            events.append((base + beat * TPB, 36))
        for beat in (1, 3):
            events.append((base + beat * TPB + snare_late, 38))
        for beat in range(4):
            events.append((base + beat * TPB + TPB // 2, 42))
    events.append((0, 68))  # not a playing note
    events.extend(extra)
    messages = []  # (tick, order, message): note-offs sort before note-ons at one tick
    for tick, note in events:
        messages.append((tick, 1, mido.Message("note_on", note=note, velocity=100)))
        messages.append((tick + 5, 0, mido.Message("note_off", note=note, velocity=0)))
    track = mido.MidiTrack()
    last = 0
    for tick, _, msg in sorted(messages, key=lambda m: (m[0], m[1])):
        track.append(msg.copy(time=tick - last))
        last = tick
    mid = mido.MidiFile(type=0, ticks_per_beat=TPB)
    mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(path)


@pytest.fixture
def grooves(tmp_path):
    folder = tmp_path / "grooves"
    for i in range(8):
        write_groove(folder / "sub" / f"g{i}.mid")
    # five toms: below the 20-note floor
    write_groove(folder / "toms.mid", extra=[(t * TPB, 41) for t in range(5)])
    return folder


def test_build_profile_measures_offsets(grooves):
    profile = build_profile(grooves)
    snare = profile["voices"]["snare"]["quarter"]
    assert snare["n"] == 9 * 8  # nine files, two snares a bar, four bars
    assert snare["offset_beats"]["mean"] == pytest.approx(10 / TPB, abs=1e-6)
    assert snare["offset_beats"]["sd"] == pytest.approx(0, abs=1e-6)
    assert profile["voices"]["kick"]["quarter"]["offset_beats"]["mean"] == pytest.approx(0, abs=1e-6)
    assert profile["voices"]["hat"]["eighth"]["n"] == 9 * 16
    assert profile["files"] == 9
    assert "quarter" not in profile["voices"]["hat"]
    all_voices = set(profile["voices"])
    assert all_voices <= set(VOICES.values())  # the note 68 contributes nothing


def test_cells_below_20_notes_are_dropped(grooves):
    assert "tom" not in build_profile(grooves)["voices"]


def test_save_load_roundtrip(grooves, tmp_path):
    profile = build_profile(grooves)
    path = tmp_path / "out" / "feel.json"
    save_profile(profile, path)
    assert load_profile(path) == profile


def test_committed_profile_loads():
    profile = load_profile()
    assert {"kick", "snare", "hat"} <= set(profile["voices"])
    assert profile["voices"]["snare"]["quarter"]["offset_beats"]["sd"] < 0.1


def test_read_pattern_round_trips_write_pattern(tmp_path):
    notes = [Note(0, 0.5, 36, 100), Note(1.25, 1, 40, 80), Note(3, 1, 38, 64)]
    write_pattern(tmp_path / "p.mid", bpm=100, time_sig=(4, 4), bars=1, notes=notes)
    assert read_pattern(tmp_path / "p.mid") == notes


def test_read_pattern_note_without_off_runs_to_file_end(tmp_path):
    mid = mido.MidiFile(type=0, ticks_per_beat=480)
    track = mido.MidiTrack()
    track.append(mido.Message("note_on", note=40, velocity=90, time=480))
    track.append(mido.MetaMessage("end_of_track", time=1440))
    mid.tracks.append(track)
    mid.save(tmp_path / "open.mid")
    assert read_pattern(tmp_path / "open.mid") == [Note(1.0, 3.0, 40, 90)]


def test_tidy_clips_and_resolves_overlaps():
    out = tidy(
        [Note(0, 2, 40, 90), Note(1, 1, 40, 90), Note(3.5, 4, 43, 90), Note(2, 0, 45, 90)],
        end=4,
    )
    by = {(n.pitch, n.start): n for n in out}
    assert by[(40, 0)].length == pytest.approx(1)  # shortened to the next same-pitch onset
    assert by[(40, 1)].length == pytest.approx(1)
    assert by[(43, 3.5)].length == pytest.approx(0.5)  # clipped to the end
    assert by[(45, 2)].length == pytest.approx(1 / 480)  # never zero-length
    assert out == sorted(out, key=lambda n: (n.start, n.pitch))


def test_tidy_drops_notes_outside_section():
    out = tidy([Note(-0.1, 1, 40, 90), Note(0, 1, 41, 90), Note(4, 1, 42, 90), Note(4.5, 1, 43, 90)], end=4)
    assert [n.pitch for n in out] == [41]


def _hits(n=400, pitch=38):
    return [Note(1 + i, 0.25, pitch, 100) for i in range(n)]


def _humanize(notes, **overrides):
    args = dict(
        instrument="drums", push_ms=0, bpm=120, profile=EMPTY, seed="s",
        bars=len(notes) + 4, beats_per_bar=4, looseness=0.6,
    )
    args.update(overrides)
    return humanize_notes(notes, **args)


def test_same_seed_same_output():
    assert _humanize(_hits(20)) == _humanize(_hits(20))


def test_different_seed_differs():
    assert _humanize(_hits(20), seed="a")[0] != _humanize(_hits(20), seed="b")[0]


def test_push_ms_shifts_mean():
    notes = _hits()
    out, _ = _humanize(notes, push_ms=20)  # 20 ms at 120 BPM is 0.04 beat
    shifts = [o.start - n.start for o, n in zip(out, notes)]
    assert statistics.mean(shifts) == pytest.approx(0.04, abs=0.003)


def test_offset_sd_tracks_profile():
    notes = _hits()
    out, _ = _humanize(notes)
    shifts = [o.start - n.start for o, n in zip(out, notes)]
    expected = 0.02 * 0.6
    assert 0.5 * expected < statistics.pstdev(shifts) < 1.5 * expected


def test_drums_use_the_profile_cell():
    profile = {
        "source": "t", "files": 1,
        "voices": {"snare": {"quarter": {
            "n": 50, "offset_beats": {"mean": 0.05, "sd": 0.0}, "velocity": {"mean": 100, "sd": 0.0},
        }}},
    }
    notes = _hits(50)
    out, _ = _humanize(notes, profile=profile, looseness=1.0)
    shifts = [o.start - n.start for o, n in zip(out, notes)]
    assert statistics.mean(shifts) == pytest.approx(0.05, abs=1e-6)
    assert [o.velocity for o in out] == [100] * 50


def test_chord_notes_share_offset():
    chord = [Note(4, 1, p, 80) for p in (60, 64, 67)]
    keys, _ = _humanize(chord, instrument="keys", bars=4)
    assert len({n.start for n in keys}) == 1
    guitar, _ = _humanize(chord, instrument="guitar", bars=4)
    starts = [n.start for n in sorted(guitar, key=lambda n: n.pitch)]
    assert starts[1] - starts[0] == pytest.approx(0.008)  # 4 ms at 120 BPM
    assert starts[2] - starts[1] == pytest.approx(0.008)


def test_bass_takes_kick_offset():
    kicks = [Note(s, 0.25, 36, 100) for s in (4.0, 6.0, 8.0, 10.0)]
    _, offsets = _humanize(kicks, push_ms=10, bars=8)
    assert set(offsets) == {4.0, 6.0, 8.0, 10.0}
    bass = [Note(s, 1, 40, 90) for s in (4.0, 6.0, 8.0, 10.0)]
    out, none = _humanize(bass, instrument="bass", kick_offsets=offsets, bars=8)
    assert none == {}
    for note, s in zip(out, (4.0, 6.0, 8.0, 10.0)):
        assert note.start == pytest.approx(s + offsets[s], abs=0.005)


@pytest.mark.parametrize("push_ms", [200, -200])
def test_never_negative_past_end_or_overlapping(push_ms):
    notes = [Note(0, 1, 36, 100), Note(1, 3, 40, 90), Note(1.5, 3, 40, 90), Note(3.75, 0.25, 42, 90)]
    for instrument in ("drums", "bass", "guitar"):
        out, _ = humanize_notes(
            notes, instrument=instrument, push_ms=push_ms, bpm=120, profile=EMPTY,
            seed="edge", bars=1, beats_per_bar=4,
        )
        assert out
        for n in out:
            assert n.start >= 0
            assert n.start + n.length <= 4 + 1e-9
        for a in out:
            for b in out:
                if a is not b and a.pitch == b.pitch and a.start < b.start:
                    assert a.start + a.length <= b.start + 1e-9


def test_looseness_zero_is_grid_plus_push():
    notes = _hits(30)
    out, _ = _humanize(notes, looseness=0, push_ms=20)
    for o, n in zip(out, notes):
        assert o.start == pytest.approx(n.start + 0.04)
        assert o.velocity == n.velocity


def test_feel_build_writes_profile_and_refuses_overwrite(grooves, tmp_path):
    target = tmp_path / "feel.json"
    assert main(["feel-build", str(grooves), "--out", str(target)]) == 0
    assert json.loads(target.read_text())["files"] == 9
    assert main(["feel-build", str(grooves), "--out", str(target)]) == 1
