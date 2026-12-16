"""Shared test helpers: write tiny valid library songs, then break one thing."""

from __future__ import annotations

import json
from pathlib import Path

import mido
import pytest

TPB = 480

DRUM_NOTES = [(0, 0.5, 36), (1, 0.5, 38), (2, 0.5, 36), (3, 0.5, 38)]
BASS_NOTES = [(0, 1.0, 40), (2, 1.0, 43)]


def write_midi(
    path: Path,
    *,
    bpm: int = 100,
    time_sig: tuple[int, int] = (4, 4),
    bars: int = 2,
    notes=(),
    tpb: int = TPB,
    length_ticks: int | None = None,
    with_tempo: bool = True,
    with_time_sig: bool = True,
    hang_last_note: bool = False,
) -> None:
    """Write a type-0 MIDI file. notes are (start_beat, length_beats, pitch)."""
    events = []  # (tick, order, message); note-offs sort before note-ons at a tick
    for i, (start, length, pitch) in enumerate(notes):
        on = round(start * tpb)
        off = round((start + length) * tpb)
        events.append((on, 1, mido.Message("note_on", note=pitch, velocity=90)))
        if not (hang_last_note and i == len(notes) - 1):
            events.append((off, 0, mido.Message("note_off", note=pitch, velocity=0)))
    expected = bars * time_sig[0] * tpb
    end = length_ticks if length_ticks is not None else max(
        [expected] + [tick for tick, _, _ in events]
    )
    track = mido.MidiTrack()
    if with_tempo:
        track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    if with_time_sig:
        track.append(
            mido.MetaMessage(
                "time_signature", numerator=time_sig[0], denominator=time_sig[1], time=0
            )
        )
    last = 0
    for tick, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - last))
        last = tick
    track.append(mido.MetaMessage("end_of_track", time=max(0, end - last)))
    mid = mido.MidiFile(type=0, ticks_per_beat=tpb)
    mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(path)


@pytest.fixture
def make_song(tmp_path):
    """Return make(slug, *, bpm, bars, notes, **overrides) -> song directory.

    Writes library entry `slug` with one section `verse` (drums + bass).
    notes maps instrument -> [(start_beat, length_beats, pitch)] to override defaults.
    overrides replace top-level song.json fields.
    """

    def make(slug="t", *, bpm=100, bars=2, notes=None, **overrides) -> Path:
        notes = notes or {}
        song_dir = tmp_path / "library" / slug
        data = {
            "id": slug,
            "title": "Test",
            "reference_lane": "lane of Nothing",
            "style_tags": ["rock"],
            "bpm": bpm,
            "time_sig": [4, 4],
            "key": "E",
            "mode": "minor",
            "feel": {"swing": 0.0, "push_pull_ms": {}},
            "sections": {
                "verse": {
                    "bars": bars,
                    "energy": 2,
                    "chords": ["Em"] * bars,
                    "instruments": ["drums", "bass"],
                }
            },
            "structure": ["verse"],
        }
        data.update(overrides)
        song_dir.mkdir(parents=True, exist_ok=True)
        (song_dir / "song.json").write_text(json.dumps(data))
        write_midi(
            song_dir / "verse" / "drums.mid",
            bpm=bpm, bars=bars, notes=notes.get("drums", DRUM_NOTES),
        )
        write_midi(
            song_dir / "verse" / "bass.mid",
            bpm=bpm, bars=bars, notes=notes.get("bass", BASS_NOTES),
        )
        return song_dir

    return make
