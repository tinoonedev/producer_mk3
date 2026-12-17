"""Import plan: the ordered steps that put a finalized song into Maschine.

One step per file, in scene order. The plan is plain data, so it can be checked
offline; a supervised driver follows it inside Maschine.
"""

from __future__ import annotations

import json
from pathlib import Path

from producer.generate import ORDER
from producer.schema import load_song

GROUPS = {"drums": "Drums", "bass": "Bass", "keys": "Keys", "guitar": "Guitar"}


class ImportPlanError(RuntimeError):
    """The finalized folder does not match the song."""


def build_plan(song_dir: Path, finalized_dir: Path) -> dict:
    """Steps for every scene (one per structure entry), checked against the finalized folder."""
    song = load_song(Path(song_dir) / "song.json")
    finalized_dir = Path(finalized_dir)
    expected = {
        f"{song.id}-{key}-{instrument}.mid"
        for key in song.structure
        for instrument in song.sections[key].instruments
    }
    present = {p.name for p in finalized_dir.glob("*.mid")}
    if expected - present:
        raise ImportPlanError("missing finalized files: " + ", ".join(sorted(expected - present)))
    if present - expected:
        raise ImportPlanError("unexpected MIDI files: " + ", ".join(sorted(present - expected)))

    steps = []
    for scene, key in enumerate(song.structure, start=1):
        for instrument in ORDER:
            if instrument not in song.sections[key].instruments:
                continue
            name = f"{song.id}-{key}-{instrument}"
            steps.append(
                {
                    "scene": scene,
                    "scene_name": f"{scene:02d} {key}",
                    "group": GROUPS[instrument],
                    "instrument": instrument,
                    "file": f"{name}.mid",
                    "pattern_name": name,
                }
            )
    return {"slug": song.id, "bpm": song.bpm, "key": song.key, "steps": steps}


def write_plan(plan: dict, path: Path) -> None:
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} already exists")
    path.write_text(json.dumps(plan, indent=2) + "\n")
