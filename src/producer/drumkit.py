"""Index the Abbey Road 70s Drummer kit's MIDI in place.

The kit's grooves and fills stay in the kit folder. This module reads them
(never writes) and records metadata only: id, tempo, bars, notes used, where the
kick and snare fall. The index is what `producer drums list` and `write drums`
work from. See docs/superpowers/specs/2026-12-17-drum-library-design.md.
"""

from __future__ import annotations

import json
import re
import string
from pathlib import Path

import mido

DEFAULT_KIT_DIR = Path("/Users/Shared/Abbey Road 70s Drummer Library/MIDI Files")
DEFAULT_INDEX = Path("patterns/drums/index.json")

PAD_LOW, PAD_HIGH = 36, 51  # the 16 pads of a Maschine drum Group
KICK, SNARE = 36, 38

_STYLE_FOLDER = re.compile(r"^(\d+) (.+)$")
_SET_FOLDER = re.compile(r"^(\d+) (.+?) (\d+)BPM")
_FILE_NAME = re.compile(r"^(\d+) (.+)\.mid$")


class KitError(ValueError):
    """The kit folder or the index cannot be used."""


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _read_file(path: Path) -> tuple[list[tuple[float, int]], tuple[int, int]]:
    """(beat, pitch) for every note-on, and the first time signature (4/4 when absent)."""
    mid = mido.MidiFile(path)
    notes: list[tuple[float, int]] = []
    signature: tuple[int, int] | None = None
    for track in mid.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "time_signature" and signature is None:
                signature = (msg.numerator, msg.denominator)
            elif msg.type == "note_on" and msg.velocity > 0:
                notes.append((tick / mid.ticks_per_beat, msg.note))
    return notes, signature or (4, 4)


def _entry(path: Path, kit_dir: Path, style: tuple[str, str], set_: tuple[str, str, int], file_: tuple[str, str]):
    """An index entry for one file, or a (reason,) tuple when it cannot be indexed."""
    notes, (beats, unit) = _read_file(path)
    if unit != 4:
        return (f"time signature {beats}/{unit} is not x/4",)
    if not notes:
        return ("no notes",)
    bars = int(max(beat for beat, _ in notes) // beats) + 1
    pitches = sorted({pitch for _, pitch in notes})
    steps = beats * 4

    def positions(pitch: int) -> list[int]:
        return sorted({round(beat * 4) % steps for beat, p in notes if p == pitch})

    label = file_[1]
    return {
        "id": f"{_slug(style[1])}-{set_[0]}-{file_[0]}",
        "kind": "fill" if label.startswith("Fill") else "groove",
        "style": _slug(style[1]),
        "set": int(set_[0]),
        "set_label": set_[1],
        "bpm": set_[2],
        "meter": beats,
        "bars": bars,
        "label": label,
        "notes": pitches,
        "pad_safe": all(PAD_LOW <= p <= PAD_HIGH for p in pitches),
        "density": round(len(notes) / bars, 1),
        "kick_steps": positions(KICK),
        "snare_steps": positions(SNARE),
        "file": path.relative_to(kit_dir).as_posix(),
    }


def build_index(kit_dir: Path, kit: str = "Open Kit") -> dict:
    """Scan `kit_dir/<kit>` and return {"kit", "entries", "skipped"}. Never writes."""
    kit_dir = Path(kit_dir)
    if not kit_dir.is_dir():
        raise KitError(f"kit folder not found: {kit_dir}. Pass --kit-dir with the MIDI Files folder.")
    root = kit_dir / kit
    if not root.is_dir():
        raise KitError(f"no {kit!r} folder inside the kit folder {kit_dir}")

    entries: list[dict] = []
    skipped: list[dict] = []
    for style_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        style = _STYLE_FOLDER.match(style_dir.name)
        if not style:
            continue
        for set_dir in sorted(p for p in style_dir.iterdir() if p.is_dir()):
            found = _SET_FOLDER.match(set_dir.name)
            if not found:
                continue
            set_ = (found.group(1), found.group(2), int(found.group(3)))
            numbered: dict[str, int] = {}  # a set can reuse a file number; later files get b, c, ...
            for path in sorted(set_dir.glob("*.mid")):
                file_ = _FILE_NAME.match(path.name)
                if not file_:
                    continue
                try:
                    result = _entry(path, kit_dir, style.groups(), set_, file_.groups())
                except (OSError, ValueError, EOFError, KeyError) as exc:
                    result = (f"unreadable: {exc}",)
                if isinstance(result, tuple):
                    skipped.append({"file": path.relative_to(kit_dir).as_posix(), "reason": result[0]})
                else:
                    again = numbered.get(file_.group(1), 0)
                    numbered[file_.group(1)] = again + 1
                    if again:
                        result["id"] += string.ascii_lowercase[again]
                    entries.append(result)
    entries.sort(key=lambda e: e["id"])
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)):
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        raise KitError(f"the kit has duplicate ids: {', '.join(dupes)}")
    return {"kit": kit, "entries": entries, "skipped": skipped}


def save_index(index: dict, path: Path) -> None:
    """Write the index; never overwrites an existing file."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} already exists; move it aside or choose another --out")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(index, indent=2) + "\n")


def load_index(path: Path) -> dict:
    """Read an index written by `save_index`."""
    path = Path(path)
    try:
        index = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise KitError(f"cannot read the drum index {path}: {exc}. Build it with `producer drum-index`.") from exc
    if not isinstance(index, dict) or not isinstance(index.get("entries"), list):
        raise KitError(f"{path} is not a drum index (no entries). Build it with `producer drum-index`.")
    return index


TEMPO_WINDOW = 0.15  # candidates within 15% of the song's BPM
TEMPO_BUCKET = 0.05  # entries within the same 5% step of tempo rank by density, then id


def list_entries(
    index: dict,
    *,
    style: str | None = None,
    bpm: int | None = None,
    energy: int | None = None,
    kind: str | None = None,
    meter: int | None = None,
    extended: bool = False,
    any_tempo: bool = False,
) -> list[dict]:
    """Candidates from the index, best first. Pad-safe only unless `extended`.

    With `bpm`, keep entries within 15% of it (all of them with `any_tempo`) and put the
    closest tempo first. With `energy` (1 to 5), prefer the density that sits at that
    point of the candidates' own density range: the sparsest for 1, the densest for 5.
    """
    wanted = _slug(style) if style else None
    found = [
        e for e in index["entries"]
        if (extended or e["pad_safe"])
        and (wanted is None or e["style"] == wanted)
        and (kind is None or e["kind"] == kind)
        and (meter is None or e["meter"] == meter)
    ]
    if bpm is not None and not any_tempo:
        found = [e for e in found if abs(e["bpm"] - bpm) <= bpm * TEMPO_WINDOW]

    target = None
    if energy is not None and found:
        densities = sorted(e["density"] for e in found)
        target = densities[round((energy - 1) / 4 * (len(densities) - 1))]

    def rank(entry: dict) -> tuple[int, float, str]:
        bucket = int(abs(entry["bpm"] - bpm) / bpm / TEMPO_BUCKET) if bpm else 0
        distance = abs(entry["density"] - target) if target is not None else 0.0
        return bucket, distance, entry["id"]

    return sorted(found, key=rank)
