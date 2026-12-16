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


def read_pattern(path: Path) -> list[Note]:
    """Read a MIDI file back into notes (beats), sorted by start then pitch.

    A note-on with no note-off runs to the end of the file.
    """
    mid = mido.MidiFile(path)
    tpb = mid.ticks_per_beat
    notes: list[Note] = []
    file_end = 0
    for track in mid.tracks:
        tick = 0
        open_notes: dict[int, list[tuple[int, int]]] = {}
        for msg in track:
            tick += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                open_notes.setdefault(msg.note, []).append((tick, msg.velocity))
            elif msg.type in ("note_off", "note_on") and open_notes.get(msg.note):
                start, velocity = open_notes[msg.note].pop(0)
                notes.append(Note(start / tpb, (tick - start) / tpb, msg.note, velocity))
        file_end = max(file_end, tick)
        for pitch, pending in open_notes.items():
            for start, velocity in pending:
                notes.append(Note(start / tpb, (file_end - start) / tpb, pitch, velocity))
    return sorted(notes, key=lambda n: (n.start, n.pitch))


def tidy(notes: list[Note], end: float) -> list[Note]:
    """Make notes safe to write: inside [0, end), at least 1/480 beat, no same-pitch overlaps."""
    min_len = 1 / TICKS_PER_BEAT
    kept = sorted(
        (n for n in notes if 0 <= n.start <= end - min_len),
        key=lambda n: (n.start, n.pitch),
    )
    out: list[Note] = []
    last: dict[int, int] = {}  # pitch -> index in out of its latest note
    for n in kept:
        note = Note(n.start, max(min(n.length, end - n.start), min_len), n.pitch, n.velocity)
        j = last.get(n.pitch)
        if j is not None:
            prev = out[j]
            if prev.start + prev.length > note.start:
                if note.start - prev.start < min_len:  # same onset: the later one wins
                    out[j] = note
                    continue
                out[j] = Note(prev.start, note.start - prev.start, prev.pitch, prev.velocity)
        last[n.pitch] = len(out)
        out.append(note)
    return out
