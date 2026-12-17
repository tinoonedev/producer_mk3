"""A small fake Abbey Road kit folder for tests, with the real layout and file names.

Files are at 96 ticks per beat, have no tempo event, carry two time-signature
events and end at their last note, like the real kit's files. The real folder is
never read by any test.
"""

from __future__ import annotations

from pathlib import Path

import mido
import pytest

TPB = 96
KICK, SNARE, HAT = 36, 38, 42


def _midi(path: Path, notes, *, ts=(4, 4)) -> None:
    """notes are (beat, pitch, length_beats, velocity); the file ends at the last event."""
    events = []
    for beat, pitch, length, velocity in notes:
        on = round(beat * TPB)
        events.append((on, 1, mido.Message("note_on", note=pitch, velocity=velocity)))
        events.append((on + max(1, round(length * TPB)), 0, mido.Message("note_off", note=pitch, velocity=0)))
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("track_name", name="kit", time=0))
    for _ in range(2):
        track.append(mido.MetaMessage("time_signature", numerator=ts[0], denominator=ts[1], time=0))
    last = 0
    for tick, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - last))
        last = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    mid = mido.MidiFile(type=0, ticks_per_beat=TPB)
    mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(path)


def _backbone(bars: int, beats: int = 4, *, hat: int | None = HAT, hat_step: float = 0.5):
    """Kick on beats 0 and 2 of each bar, snare on 1 and 3, optional hat every hat_step."""
    notes = []
    for bar in range(bars):
        base = bar * beats
        notes += [(base, KICK, 0.25, 100), (base + 2, KICK, 0.25, 100)]
        notes += [(base + 1, SNARE, 0.25, 100), (base + 3, SNARE, 0.25, 100)]
    if hat is not None:
        step = 0.0
        while step < bars * beats - 0.01:
            notes.append((step, hat, 0.2, 80))
            step += hat_step
    return notes


def make_kit(root: Path) -> Path:
    """Build the fake kit under root/'Kit' and return that folder."""
    kit = Path(root) / "Kit"
    rock = kit / "Open Kit" / "02 Hard Rock" / "06 Coopa 112BPM"

    _midi(rock / "01 8th Hat Closed.mid", _backbone(2))

    both = _backbone(2, hat=None)
    both += [(b / 2, 92 if b % 2 == 0 else 97, 0.2, 80) for b in range(16)]
    _midi(rock / "02 8th Hat Both.mid", both)

    ride = _backbone(2, hat=None)
    ride += [(0.0, 51, 2.0, 90), (1.0, 51, 1.0, 90)]  # struck again while still sounding
    ride += [(float(b), 51, 0.5, 90) for b in range(2, 8)]
    _midi(rock / "03 8th Ride.mid", ride)

    _midi(rock / "16 Fill.mid", [(0, SNARE, 0.25, 100), (1, SNARE, 0.25, 90), (2, 43, 0.25, 95), (3, 45, 0.25, 100), (3.75, 47, 0.25, 110)])
    _midi(rock / "17 Fill.mid", [(0.5, SNARE, 0.25, 100), (2, 45, 0.25, 95), (3.25, 47, 0.25, 100), (3.75, SNARE, 0.25, 110)])
    _midi(rock / "18 Fill.mid", [(0, SNARE, 0.25, 100), (2, 60, 0.25, 95), (3.75, SNARE, 0.25, 110)])

    funk = kit / "Open Kit" / "01 Funk" / "01 Midtime 107BPM"
    _midi(funk / "01 16th Hat Closed.mid", _backbone(2, hat_step=0.25))
    _midi(funk / "16 Fill.mid", [(0, SNARE, 0.25, 100), (2.5, 43, 0.25, 95), (3.75, SNARE, 0.25, 110)])

    prog = kit / "Open Kit" / "04 Progressive Rock" / "03 Magma 123BPM 7-4"
    seven = []
    for bar in range(2):
        base = bar * 7
        seven += [(base, KICK, 0.25, 100), (base + 3.5, KICK, 0.25, 100), (base + 2, SNARE, 0.25, 100), (base + 5, SNARE, 0.25, 100)]
    seven += [(b / 2, HAT, 0.2, 80) for b in range(28)]
    _midi(prog / "01 8th Hat Closed.mid", seven, ts=(7, 4))

    ska = kit / "Open Kit" / "05 Reggae - Ska" / "01 Downbeat 78BPM"
    _midi(ska / "01 Bar.mid", [(0, KICK, 0.25, 100), (2, SNARE, 0.25, 100)], ts=(5, 8))

    tight = kit / "Tight Kit" / "02 Hard Rock" / "06 Coopa 112BPM"
    _midi(tight / "01 8th Hat Closed.mid", _backbone(2))

    (rock / "README.txt").write_text("not midi")
    return kit


@pytest.fixture
def kit_dir(tmp_path):
    return make_kit(tmp_path)


@pytest.fixture
def kit_index(kit_dir):
    from producer.drumkit import build_index

    return build_index(kit_dir)
