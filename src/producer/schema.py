"""Song entry schema: dataclasses and the song.json loader."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from producer.theory import scale_pcs

INSTRUMENTS: tuple[str, ...] = ("drums", "bass", "keys", "guitar")
_SLUG = re.compile(r"^[a-z0-9-]+$")


class SongError(ValueError):
    """A song.json that cannot be loaded or is internally inconsistent."""


@dataclass(frozen=True)
class Section:
    name: str
    bars: int
    energy: int
    chords: tuple[str, ...]
    instruments: tuple[str, ...]


@dataclass(frozen=True)
class Song:
    id: str
    title: str
    reference_lane: str
    style_tags: tuple[str, ...]
    bpm: int
    time_sig: tuple[int, int]
    key: str
    mode: str
    swing: float
    push_pull_ms: dict[str, float]
    sections: dict[str, Section]
    structure: tuple[str, ...]

    @property
    def beats_per_bar(self) -> int:
        return self.time_sig[0]

    @property
    def total_bars(self) -> int:
        return sum(self.sections[name].bars for name in self.structure)


def _require(data: dict, field: str):
    if field not in data:
        raise SongError(f"missing field: {field}")
    return data[field]


def _int_in(value, field: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise SongError(f"{field} must be an integer from {low} to {high}, got {value!r}")
    return value


def _parse_section(name: str, raw: dict) -> Section:
    where = f"section {name}"
    if not _SLUG.match(name):
        raise SongError(f"section name must match [a-z0-9-]+, got {name!r}")
    bars =_int_in(_require(raw, "bars"), f"{where}: bars", 1, 128)
    energy = _int_in(_require(raw, "energy"), f"{where}: energy", 1, 5)
    chords = tuple(_require(raw, "chords"))
    if len(chords) != bars:
        raise SongError(f"{where}: chords has {len(chords)} entries but bars is {bars}")
    instruments = tuple(_require(raw, "instruments"))
    for inst in instruments:
        if inst not in INSTRUMENTS:
            raise SongError(f"{where}: unknown instrument {inst!r}")
    return Section(name, bars, energy, chords, instruments)


def load_song(path: Path) -> Song:
    """Load and validate a song.json."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise SongError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SongError("song.json must contain an object")
    try:
        return _build_song(data)
    except (AttributeError, TypeError, KeyError) as exc:
        raise SongError(f"malformed song.json: {exc}") from exc


def _build_song(data: dict) -> Song:
    song_id = _require(data, "id")
    if not isinstance(song_id, str) or not _SLUG.match(song_id):
        raise SongError(f"id must match [a-z0-9-]+, got {song_id!r}")

    bpm = _int_in(_require(data, "bpm"), "bpm", 40, 220)
    time_sig = _require(data, "time_sig")
    if len(time_sig) != 2 or not all(isinstance(n, int) and n > 0 for n in time_sig):
        raise SongError(f"time_sig must be [beats, unit], got {time_sig!r}")
    if time_sig[1] != 4:
        raise SongError(f"time_sig unit must be 4 (only x/4 meters are supported), got {time_sig!r}")
    mode = _require(data, "mode")
    key = _require(data, "key")
    try:
        scale_pcs(key, mode)
    except ValueError as exc:
        raise SongError(f"key/mode: {exc}") from exc

    sections = {
        name: _parse_section(name, raw)
        for name, raw in _require(data, "sections").items()
    }
    structure = tuple(_require(data, "structure"))
    for name in structure:
        if name not in sections:
            raise SongError(f"structure names unknown section {name!r}")

    feel = data.get("feel", {})
    return Song(
        id=song_id,
        title=_require(data, "title"),
        reference_lane=_require(data, "reference_lane"),
        style_tags=tuple(_require(data, "style_tags")),
        bpm=bpm,
        time_sig=(time_sig[0], time_sig[1]),
        key=key,
        mode=mode,
        swing=float(feel.get("swing", 0.0)),
        push_pull_ms=dict(feel.get("push_pull_ms", {})),
        sections=sections,
        structure=structure,
    )
