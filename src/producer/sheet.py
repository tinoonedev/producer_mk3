"""Create a new song folder (the song sheet) from a proposal."""

from __future__ import annotations

import json
import re
from pathlib import Path

from producer.catalog import Proposal
from producer.theory import key_shift, transpose_chord, uses_flats

_SLUG = re.compile(r"^[a-z0-9-]+$")


def new_song(
    proposal: Proposal,
    songs_dir: Path,
    slug: str,
    *,
    title: str | None = None,
    seed: int = 0,
    chords: dict[str, list[str]] | None = None,
) -> Path:
    """Write songs_dir/slug/song.json: the proposed structure with no instruments yet.

    Every occurrence of a reference section becomes its own variant section
    (`verse-a`, `verse-b`, ...). Chords come from the reference moved to the
    proposed key, unless `chords` supplies them (keyed by reference section name,
    in the target key, one per bar).
    """
    if not _SLUG.match(slug):
        raise ValueError(f"slug must match [a-z0-9-]+, got {slug!r}")
    song = proposal.reference.song
    custom = chords or {}
    for name, given in custom.items():
        if name not in song.sections:
            raise ValueError(
                f"chords: no section {name!r} in the reference (has {', '.join(song.sections)})"
            )
        if len(given) != song.sections[name].bars:
            raise ValueError(
                f"chords for {name!r} needs {song.sections[name].bars} entries, got {len(given)}"
            )

    folder = Path(songs_dir) / slug
    if folder.exists():
        raise FileExistsError(f"song folder already exists: {folder}")

    shift = key_shift(song.key, proposal.key)
    flats = uses_flats(proposal.key, song.mode)
    seen: dict[str, int] = {}
    sections: dict[str, dict] = {}
    origin: dict[str, str] = {}
    for ref_name in song.structure:
        count = seen.get(ref_name, 0)
        seen[ref_name] = count + 1
        key = f"{ref_name}-{chr(ord('a') + count)}"
        base = song.sections[ref_name]
        sections[key] = {
            "bars": base.bars,
            "energy": base.energy,
            "chords": list(custom.get(ref_name) or [transpose_chord(c, shift, flats) for c in base.chords]),
            "instruments": [],
        }
        origin[key] = ref_name

    data = {
        "id": slug,
        "title": title or slug.replace("-", " ").title(),
        "reference_lane": song.reference_lane,
        "style_tags": list(song.style_tags),
        "bpm": proposal.bpm,
        "time_sig": list(song.time_sig),
        "key": proposal.key,
        "mode": proposal.mode,
        "feel": {"swing": song.swing, "push_pull_ms": dict(song.push_pull_ms)},
        "sections": sections,
        "structure": list(sections),
        "sheet": {
            "reference": song.id,
            "seed": seed,
            "shift": shift,
            "sections": origin,
            "written": [],
            "takes": {},
        },
    }
    folder.mkdir(parents=True)
    (folder / "song.json").write_text(json.dumps(data, indent=2) + "\n")
    return folder
