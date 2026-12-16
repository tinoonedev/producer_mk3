"""Shared helpers for the pilot authoring scripts (not part of the package)."""

from __future__ import annotations

import json
from pathlib import Path

from producer.authoring import SNARE, Note, write_pattern
from producer.theory import chord_root_pc

LIBRARY = Path(__file__).resolve().parents[2] / "library"


def hit(start: float, pitch: int, vel: int, length: float = 0.25) -> Note:
    """A short note, for drum hits."""
    return Note(start, length, pitch, vel)


def snare_roll(origin: float, velocities=(60, 70, 80, 92)) -> list[Note]:
    """Four sixteenth snares on the last beat of the bar starting at `origin`."""
    return [hit(origin + 3 + i * 0.25, SNARE, v) for i, v in enumerate(velocities)]


def triad_pcs(chord: str) -> list[int]:
    """Root, third and fifth pitch classes of a chord (slash bass is ignored)."""
    head = chord.split("/")[0]
    root = chord_root_pc(head)
    quality = head[1:].lstrip("#b")
    third = 3 if quality.startswith("m") and not quality.startswith("maj") else 4
    return [root, (root + third) % 12, (root + 7) % 12]


def bass_pitch(pc: int, low: int = 31) -> int:
    """Lowest pitch at or above `low` with pitch class `pc`."""
    return low + (pc - low) % 12


def stack(pcs: list[int], low: int) -> list[int]:
    """Ascending pitches for the pitch classes, the first at or above `low`."""
    pitches = [bass_pitch(pcs[0], low)]
    for pc in pcs[1:]:
        pitches.append(pitches[-1] + ((pc - pitches[-1]) % 12 or 12))
    return pitches


def write_song(slug: str, meta: dict, sections: dict[str, dict]) -> Path:
    """Write library/<slug>/song.json and every section/instrument MIDI file.

    meta: title, reference_lane, style_tags, bpm, time_sig, key, mode, feel, structure.
    sections[name]: bars, energy, chords, notes {instrument: list[Note]}; the
    section's instruments are the keys of `notes`.
    """
    song_dir = LIBRARY / slug
    song_dir.mkdir(parents=True, exist_ok=True)
    data = {"id": slug, **{k: v for k, v in meta.items() if k != "structure"}}
    data["sections"] = {
        name: {
            "bars": s["bars"],
            "energy": s["energy"],
            "chords": s["chords"],
            "instruments": list(s["notes"]),
        }
        for name, s in sections.items()
    }
    data["structure"] = meta["structure"]
    (song_dir / "song.json").write_text(json.dumps(data, indent=2) + "\n")
    for name, s in sections.items():
        for inst, notes in s["notes"].items():
            write_pattern(
                song_dir / name / f"{inst}.mid",
                bpm=meta["bpm"],
                time_sig=tuple(meta["time_sig"]),
                bars=s["bars"],
                notes=notes,
            )
    return song_dir


__all__ = [
    "LIBRARY", "Note", "bass_pitch", "hit", "snare_roll", "stack", "triad_pcs", "write_song",
]
