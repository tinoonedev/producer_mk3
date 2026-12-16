"""Learned feel: measure how human drummers sit against the grid, then apply it.

`build_profile` reads a folder of real human-played drum grooves and records, per
voice (kick, snare, ...) and grid position (quarter, eighth, sixteenth), how far
off the grid the hits land and how hard they are played. `humanize_notes` replays
those statistics (scaled by `looseness`) onto a grid-perfect pattern.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

import mido

from producer.authoring import Note, tidy

VOICES: dict[int, str] = {
    36: "kick",
    37: "snare", 38: "snare", 40: "snare",
    42: "hat", 44: "hat", 46: "hat",
    51: "ride", 53: "ride", 59: "ride",
    49: "crash", 52: "crash", 55: "crash", 57: "crash",
    41: "tom", 43: "tom", 45: "tom", 47: "tom", 48: "tom", 50: "tom",
}

MIN_CELL = 20
FALLBACK_OFFSET_SD = 0.02  # beats
FALLBACK_VELOCITY_SD = 10.0
MAX_DRUM_JITTER = 0.06  # beats
STRUM_MS = 4.0
DEFAULT_PROFILE = Path(__file__).parent / "data" / "feel-drums.json"


def _position_class(grid_sixteenths: int) -> str:
    if grid_sixteenths % 4 == 0:
        return "quarter"
    if grid_sixteenths % 2 == 0:
        return "eighth"
    return "sixteenth"


def _stats(values: list[float]) -> dict[str, float]:
    return {"mean": round(statistics.fmean(values), 6), "sd": round(statistics.pstdev(values), 6)}


def build_profile(grooves_dir: Path) -> dict:
    """Measure timing offsets and velocities per (voice, grid position) in every .mid below grooves_dir."""
    cells: dict[tuple[str, str], tuple[list[float], list[float]]] = {}
    files = 0
    for path in sorted(Path(grooves_dir).rglob("*.mid")):
        try:
            mid = mido.MidiFile(path)
        except (OSError, ValueError, EOFError, KeyError):
            continue
        files += 1
        tpb = mid.ticks_per_beat
        for track in mid.tracks:
            tick = 0
            for msg in track:
                tick += msg.time
                if msg.type != "note_on" or msg.velocity == 0 or msg.note not in VOICES:
                    continue
                position = tick / tpb
                grid = round(position * 4)
                offsets, velocities = cells.setdefault(
                    (VOICES[msg.note], _position_class(grid)), ([], [])
                )
                offsets.append(position - grid / 4)
                velocities.append(msg.velocity)
    voices: dict[str, dict] = {}
    for (voice, cls), (offsets, velocities) in sorted(cells.items()):
        if len(offsets) < MIN_CELL:
            continue
        voices.setdefault(voice, {})[cls] = {
            "n": len(offsets),
            "offset_beats": _stats(offsets),
            "velocity": _stats(velocities),
        }
    return {"source": Path(grooves_dir).name, "files": files, "voices": voices}


def save_profile(profile: dict, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(profile, indent=2, sort_keys=True) + "\n")


def load_profile(path: Path | None = None) -> dict:
    return json.loads(Path(path or DEFAULT_PROFILE).read_text())


def _pool(cells: list[dict]) -> tuple[float, float, float]:
    """n-weighted (offset mean, offset sd, velocity sd) over cells; sd is the mean within-cell sd."""
    total = sum(c["n"] for c in cells)
    mean = sum(c["n"] * c["offset_beats"]["mean"] for c in cells) / total
    sd = sum(c["n"] * c["offset_beats"]["sd"] for c in cells) / total
    vel_sd = sum(c["n"] * c["velocity"]["sd"] for c in cells) / total
    return mean, sd, vel_sd


def _drum_cell(profile: dict, pitch: int, start: float) -> tuple[float, float, float]:
    """(offset mean, offset sd, velocity sd) for a drum hit; falls back to the voice's pooled cell."""
    voice_cells = profile["voices"].get(VOICES.get(pitch, ""), {})
    cell = voice_cells.get(_position_class(round(start * 4)))
    if cell:
        return cell["offset_beats"]["mean"], cell["offset_beats"]["sd"], cell["velocity"]["sd"]
    if voice_cells:
        return _pool(list(voice_cells.values()))
    return 0.0, FALLBACK_OFFSET_SD, FALLBACK_VELOCITY_SD


def _pooled_drum_sd(profile: dict) -> float:
    cells = [c for voice in profile["voices"].values() for c in voice.values()]
    return _pool(cells)[1] if cells else FALLBACK_OFFSET_SD


def _clamp_velocity(value: float) -> int:
    return max(1, min(127, round(value)))


def _nearest_kick(kick_offsets: dict[float, float] | None, start: float) -> float | None:
    if not kick_offsets:
        return None
    nearest = min(kick_offsets, key=lambda k: abs(k - start))
    return nearest if math.isclose(nearest, start, abs_tol=1e-6) else None


def humanize_notes(
    notes: list[Note],
    *,
    instrument: str,
    push_ms: float,
    bpm: int,
    profile: dict,
    seed: str,
    bars: int,
    beats_per_bar: int,
    looseness: float = 0.6,
    kick_offsets: dict[float, float] | None = None,
) -> tuple[list[Note], dict[float, float]]:
    """Move a grid-perfect pattern off the grid the way a player would.

    Returns the humanized notes and, for drums, {original kick start: applied offset}
    so a bass line can lock to the kick.
    """
    rng = random.Random(seed)
    push = push_ms * bpm / 60000
    ordered = sorted(notes, key=lambda n: (n.start, n.pitch))
    out: list[Note] = []
    applied_kicks: dict[float, float] = {}

    if instrument == "drums":
        for n in ordered:
            mean, sd, vel_sd = _drum_cell(profile, n.pitch, n.start)
            jitter = max(-MAX_DRUM_JITTER, min(MAX_DRUM_JITTER, rng.gauss(mean, sd) * looseness))
            offset = push + jitter
            velocity = _clamp_velocity(n.velocity + rng.gauss(0, vel_sd * 0.25 * looseness))
            if VOICES.get(n.pitch) == "kick":
                applied_kicks[n.start] = offset
            out.append(Note(max(0.0, n.start + offset), n.length, n.pitch, velocity))
    else:
        sd = _pooled_drum_sd(profile) * 0.5 * looseness
        vel_sd = 3.0 if looseness > 0 else 0.0
        strum = STRUM_MS * bpm / 60000 if instrument == "guitar" else 0.0
        group_offset: dict[float, float] = {}
        group_rank: dict[float, int] = {}
        for n in ordered:  # ascending pitch within a chord, so the strum goes low to high
            kick_start = _nearest_kick(kick_offsets, n.start) if instrument == "bass" else None
            if kick_start is not None:
                offset = kick_offsets[kick_start] + rng.gauss(0, 0.001)
            else:
                if n.start not in group_offset:
                    group_offset[n.start] = push + rng.gauss(0, sd)
                offset = group_offset[n.start]
            rank = group_rank.get(n.start, 0)
            group_rank[n.start] = rank + 1
            velocity = _clamp_velocity(n.velocity + rng.gauss(0, vel_sd))
            out.append(Note(max(0.0, n.start + offset + rank * strum), n.length, n.pitch, velocity))

    return tidy(out, bars * beats_per_bar), applied_kicks
