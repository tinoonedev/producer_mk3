"""Helpers for authoring library MIDI patterns."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import mido

TICKS_PER_BEAT = 480

# Abbey Road 70s Drummer default keys (not yet verified inside Maschine).
KICK = 36
SNARE = 38
HAT = 42
RIDE = 51
CRASH = 49


@dataclass(frozen=True)
class Note:
    """A note; start and length are in beats from the start of the pattern."""

    start: float
    length: float
    pitch: int
    velocity: int


def write_pattern(
    path: Path,
    *,
    bpm: int,
    time_sig: tuple[int, int],
    bars: int,
    notes: list[Note],
) -> None:
    """Write a type-0 MIDI file exactly `bars` bars long; overlong notes are clipped."""
    end = bars * time_sig[0] * TICKS_PER_BEAT
    events = []  # (tick, order, message); note-offs sort before note-ons at one tick
    for note in notes:
        on = round(note.start * TICKS_PER_BEAT)
        if on >= end:
            continue
        # at least one tick long, so the note-off never sorts before its note-on
        off = max(min(round((note.start + note.length) * TICKS_PER_BEAT), end), on + 1)
        events.append((on, 1, mido.Message("note_on", note=note.pitch, velocity=note.velocity)))
        events.append((off, 0, mido.Message("note_off", note=note.pitch, velocity=0)))

    track = mido.MidiTrack()
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    track.append(
        mido.MetaMessage(
            "time_signature", numerator=time_sig[0], denominator=time_sig[1], time=0
        )
    )
    last = 0
    for tick, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - last))
        last = tick
    track.append(mido.MetaMessage("end_of_track", time=end - last))

    mid = mido.MidiFile(type=0, ticks_per_beat=TICKS_PER_BEAT)
    mid.tracks.append(track)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(path)
