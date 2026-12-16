"""Export a library song as flat, clearly named MIDI files."""

from __future__ import annotations

import shutil
from pathlib import Path

from producer.schema import load_song


def export_song(song_dir: Path, out_dir: Path) -> list[Path]:
    """Copy each section/instrument file to out_dir/<slug>-<section>-<instrument>.mid.

    Refuses, before writing anything, if any target already exists.
    """
    song_dir = Path(song_dir)
    out_dir = Path(out_dir)
    song = load_song(song_dir / "song.json")

    pairs: list[tuple[Path, Path]] = []
    for name, section in song.sections.items():
        for inst in section.instruments:
            src = song_dir / name / f"{inst}.mid"
            if not src.is_file():
                raise FileNotFoundError(f"missing pattern file: {src}")
            pairs.append((src, out_dir / f"{song.id}-{name}-{inst}.mid"))

    existing = [dst.name for _, dst in pairs if dst.exists()]
    if existing:
        raise FileExistsError(
            f"refusing to overwrite existing files in {out_dir}: {', '.join(existing)}"
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    for src, dst in pairs:
        shutil.copyfile(src, dst)
    return [dst for _, dst in pairs]
