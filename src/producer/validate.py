"""Cross-check a library song's song.json against the MIDI files on disk."""

from __future__ import annotations

import json
from pathlib import Path

import mido

from producer.schema import Song, SongError, load_song

TICKS_PER_BEAT = 480

# Inclusive MIDI note ranges per instrument.
NOTE_RANGES: dict[str, tuple[int, int]] = {
    "drums": (36, 51),
    "bass": (28, 67),
    "keys": (36, 96),
    "guitar": (40, 88),
}
# The 16 pads of a Maschine drum Group, 36 to 51. Abbey Road 70s Drummer default
# keys sit inside it: kick 36, snare 38, closed hat 42, crash 49, ride 51.
DRUM_NOTES = frozenset(range(36, 52))


def validate_song_dir(song_dir: Path) -> list[str]:
    """Return one-line error strings for a song folder; empty means valid."""
    song_dir = Path(song_dir)
    try:
        song = load_song(song_dir / "song.json")
    except SongError as exc:
        return [f"song.json: {exc}"]

    errors: list[str] = []
    if song.id != song_dir.name:
        errors.append(f"song.json: id {song.id!r} does not match folder name {song_dir.name!r}")
    extended_sections = _extended_drum_sections(song_dir / "song.json")

    for child in sorted(song_dir.iterdir()):
        if child.is_dir() and not child.name.startswith(".") and child.name not in song.sections:
            errors.append(f"{child.name}: unlisted section folder (not in song.json)")

    for name, section in song.sections.items():
        section_dir = song_dir / name
        for inst in section.instruments:
            path = section_dir / f"{inst}.mid"
            label = f"{name}/{inst}"
            if not path.is_file():
                errors.append(f"{label}: missing file {path.name}")
            else:
                extended = inst == "drums" and name in extended_sections
                errors.extend(_check_midi(path, label, song, section.bars, inst, extended))
        if section_dir.is_dir():
            for path in sorted(section_dir.glob("*.mid")):
                if path.stem not in section.instruments:
                    errors.append(f"{name}/{path.stem}: unlisted file {path.name}")
    return errors


def validate_library(library_dir: Path) -> dict[str, list[str]]:
    """Validate every song folder in a library; result is keyed by folder name."""
    library_dir = Path(library_dir)
    return {
        child.name: validate_song_dir(child)
        for child in sorted(library_dir.iterdir())
        if child.is_dir() and not child.name.startswith(".")
    }


def _extended_drum_sections(song_json: Path) -> set[str]:
    """Sections whose drums were picked with extended notes (sheet.drum_patterns)."""
    try:
        records = json.loads(song_json.read_text()).get("sheet", {}).get("drum_patterns", {})
    except (OSError, json.JSONDecodeError, AttributeError):
        return set()
    return {name for name, rec in records.items() if isinstance(rec, dict) and rec.get("extended")}


def _check_midi(
    path: Path, label: str, song: Song, bars: int, inst: str, extended: bool = False
) -> list[str]:
    try:
        mid = mido.MidiFile(path)
    except Exception as exc:  # mido raises several types for bad files
        return [f"{label}: unreadable MIDI ({exc})"]
    if mid.ticks_per_beat != TICKS_PER_BEAT:
        return [f"{label}: ticks per beat is {mid.ticks_per_beat}, expected {TICKS_PER_BEAT}"]

    errors: list[str] = []
    tempos: list[int] = []
    time_sigs: list[tuple[int, int]] = []
    notes: list[tuple[int, int, int | None]] = []  # pitch, on tick, off tick
    overlaps = 0  # same pitch struck again while still sounding
    end_tick = 0
    for track in mid.tracks:
        tick = 0
        pending: dict[int, int] = {}
        for msg in track:
            tick += msg.time
            if msg.type == "set_tempo":
                tempos.append(msg.tempo)
            elif msg.type == "time_signature":
                time_sigs.append((msg.numerator, msg.denominator))
            elif msg.type == "note_on" and msg.velocity > 0:
                if msg.note in pending:
                    overlaps += 1
                    notes.append((msg.note, pending[msg.note], tick))
                pending[msg.note] = tick
            elif msg.type in ("note_off", "note_on") and msg.note in pending:
                notes.append((msg.note, pending.pop(msg.note), tick))
        end_tick = max(end_tick, tick)
        notes.extend((pitch, on, None) for pitch, on in pending.items())

    if not tempos:
        errors.append(f"{label}: tempo missing")
    elif abs(mido.tempo2bpm(tempos[0]) - song.bpm) > 0.5:
        errors.append(
            f"{label}: tempo {mido.tempo2bpm(tempos[0]):.1f} does not match song bpm {song.bpm}"
        )

    if not time_sigs:
        errors.append(f"{label}: time signature missing")
    elif time_sigs[0] != song.time_sig:
        got, want = time_sigs[0], song.time_sig
        errors.append(
            f"{label}: time signature {got[0]}/{got[1]} does not match {want[0]}/{want[1]}"
        )

    expected = bars * song.beats_per_bar * TICKS_PER_BEAT
    if end_tick != expected:
        errors.append(f"{label}: length {end_tick} ticks, expected {expected}")

    if not notes:
        errors.append(f"{label}: no notes")
        return errors

    if overlaps:
        errors.append(
            f"{label}: {overlaps} overlapping same-pitch note(s): the earlier note-off "
            "would cut the retriggered note short"
        )

    past_end = [n for n in notes if n[2] is None or n[2] > expected]
    if past_end:
        errors.append(f"{label}: {len(past_end)} note(s) run past end of section")

    low, high = NOTE_RANGES[inst]
    if inst == "drums":
        bad = sorted({p for p, _, _ in notes if not extended and p not in DRUM_NOTES})
    else:
        bad = sorted({p for p, _, _ in notes if not low <= p <= high})
    if bad:
        errors.append(f"{label}: note(s) out of range {low}-{high}: {bad}")
    return errors
