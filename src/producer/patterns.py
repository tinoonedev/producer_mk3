"""The guitar phrase library: pick a pattern by id and fit it to a section.

`patterns/guitar/` holds each pattern as a 4 bar and an 8 bar phrase, written on
the chords in `index.json`. A section takes the 8 bar phrase when its length is
a multiple of 8, otherwise the 4 bar phrase when it is a multiple of 4, and the
phrase repeats to fill it. Each bar is moved onto the section's chord with its
voicing kept together, so strings never collapse onto one pitch.

A two bar riff keeps one chord for each pair of bars (the first chord of the pair).
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from producer.authoring import Note, read_pattern
from producer.theory import chord_root_pc, fold, third_interval
from producer.validate import NOTE_RANGES

DEFAULT_DIR = Path("patterns/guitar")
_KINDS = ("arpeggios", "strums", "riffs")


class PatternError(ValueError):
    """A pattern that cannot be found or does not fit the section."""


def _load_index(patterns_dir: Path) -> dict:
    path = Path(patterns_dir) / "index.json"
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise PatternError(f"no pattern library at {patterns_dir}: cannot read index.json ({exc})") from exc


def _entries(index: dict) -> dict[str, dict]:
    return {entry["id"]: entry for kind in _KINDS for entry in index.get(kind, [])}


def pattern_ids(patterns_dir: Path = DEFAULT_DIR) -> list[str]:
    """Every pattern id in the library."""
    return list(_entries(_load_index(patterns_dir)))


def _phrase_bars(bars: int) -> int:
    if bars % 8 == 0:
        return 8
    if bars % 4 == 0:
        return 4
    raise PatternError(
        f"a section of {bars} bars cannot take a pattern: patterns come in 4 or 8 bars, "
        "so the section must be 4, 8, 12, 16 ... bars"
    )


def _fit_bar(notes: list[Note], ref: str, new: str) -> list[Note]:
    """Move one bar from chord `ref` to chord `new`, keeping the voicing together."""
    low, high = NOTE_RANGES["guitar"]
    if not notes:
        return notes
    move = fold(chord_root_pc(new) - chord_root_pc(ref))
    ref_third, new_third = third_interval(ref), third_interval(new)
    pitches = []
    for note in notes:
        pitch = note.pitch + move
        if (note.pitch - chord_root_pc(ref)) % 12 == ref_third:
            pitch += new_third - ref_third
        pitches.append(pitch)
    while min(pitches) < low:
        pitches = [p + 12 for p in pitches]
    while max(pitches) > high:
        pitches = [p - 12 for p in pitches]
    if min(pitches) < low:  # a span wider than the range: fold the stragglers one by one
        pitches = [p + 12 if p < low else p for p in pitches]
    return [replace(n, pitch=p) for n, p in zip(notes, pitches)]


def guitar_notes(
    patterns_dir: Path,
    pattern_id: str,
    chords: list[str],
    beats_per_bar: int,
    bars: int,
) -> list[Note]:
    """The pattern fitted to a section: notes in beats from the section start."""
    index = _load_index(patterns_dir)
    entries = _entries(index)
    entry = entries.get(pattern_id)
    if entry is None:
        raise PatternError(
            f"unknown pattern {pattern_id!r}; choose from {', '.join(entries)}"
        )
    if entry["beats"] != beats_per_bar:
        raise PatternError(
            f"{pattern_id} is {entry['beats']}/4 but the song is {beats_per_bar}/4"
        )
    if len(chords) != bars:
        raise PatternError(f"{bars} bars but {len(chords)} chords")
    phrase = _phrase_bars(bars)
    group = entry.get("riff_bars", 1)
    ref = index["phrases"][str(phrase)]
    ref = [ref[(i // group) * group] for i in range(phrase)]
    source = read_pattern(Path(patterns_dir) / entry["files"][str(phrase)])

    out: list[Note] = []
    for tile in range(bars // phrase):
        here = chords[tile * phrase:(tile + 1) * phrase]
        here = [here[(i // group) * group] for i in range(phrase)]
        for bar in range(phrase):
            start = bar * beats_per_bar
            in_bar = [n for n in source if start <= n.start < start + beats_per_bar]
            for note in _fit_bar(in_bar, ref[bar], here[bar]):
                out.append(replace(note, start=note.start + tile * phrase * beats_per_bar))
    return sorted(out, key=lambda n: (n.start, n.pitch))
