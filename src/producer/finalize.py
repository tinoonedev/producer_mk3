"""Finalize a song: humanize every pattern and write the named files plus a setup sheet.

The song folder holds grid-perfect patterns. Finalizing moves them off the grid
with the learned feel (kick first, so the bass can lock to it) and writes
`<slug>-<section>-<instrument>.mid` files whose names are the Maschine pattern
names, a copy of the song sheet, and a markdown setup sheet for the scenes.
"""

from __future__ import annotations

import json
from pathlib import Path

from producer.authoring import Note, read_pattern, write_pattern
from producer.feel import humanize_notes
from producer.generate import ORDER
from producer.schema import Song, load_song
from producer.validate import validate_song_dir

KICK = 36

SOUNDS = (
    ("Drums", "Abbey Road 70s Drummer (Open Kit first)"),
    ("Bass", "Prime Bass"),
    ("Keys", "Hypha"),
    ("Guitar", "Session Guitarist Strummed Acoustic, or Electric Storm / Electric Mint"),
)


class FinalizeError(RuntimeError):
    """The song cannot be finalized; nothing was written."""


def setup_sheet(song: Song, written: dict[str, list[str]], reference_lane: str) -> str:
    """Markdown setup for Maschine. `written` maps section key -> instruments that have a file.

    An instrument with no file in a section shows `-` when it is written somewhere
    else in the song (this section does not play it) and `not written yet` otherwise.
    """
    anywhere = {i for instruments in written.values() for i in instruments}
    beats, unit = song.time_sig
    lines = [
        f"# {song.title}: Maschine setup",
        "",
        f"- Key: {song.key} {song.mode}",
        f"- BPM: {song.bpm}",
        f"- Meter: {beats}/{unit}",
        f"- Lane: {reference_lane}",
        "",
        "## Sounds",
        "",
        "| Instrument | Sound |",
        "| --- | --- |",
        *(f"| {name} | {sound} |" for name, sound in SOUNDS),
        "",
        "## Scenes",
        "",
        "Each cell is the pattern name and the file to import.",
        "",
        "| Scene | Section | Bars | Energy | " + " | ".join(n for n, _ in SOUNDS) + " |",
        "| --- | --- | --- | --- | " + " | ".join("---" for _ in SOUNDS) + " |",
    ]
    for number, key in enumerate(song.structure, start=1):
        section = song.sections[key]
        cells = []
        for instrument in ORDER:
            if instrument in written.get(key, []):
                cells.append(f"{song.id}-{key}-{instrument}")
            elif instrument in anywhere:
                cells.append("-")
            else:
                cells.append("not written yet")
        lines.append(
            f"| {number} | {key} | {section.bars} | {section.energy} | " + " | ".join(cells) + " |"
        )
    lines += [
        "",
        "## Import hints",
        "",
        "- Drum files: drop onto the Pattern Editor grid; the notes land on the pads by pad number "
        "(kick 36, snare 38, closed hat 42, crash 49, ride 51).",
        "- Melodic files: drop onto the Sound's name (bass, keys, guitar) so the notes play that Sound.",
        "- Name each pattern after its file, so the scene reads the same as this table.",
        "",
        "> Not yet verified in Maschine: that the Abbey Road pad numbers match the notes above, how "
        "Kontakt reacts to the files, and whether pattern and scene names can be set on import. "
        "Your ears are the final check.",
        "",
    ]
    return "\n".join(lines)


def library_kick_offsets(notes: list[Note], push_ms: float, bpm: int) -> dict[float, float]:
    """How far each kit kick sits from its sixteenth, plus the song's push, for the bass to copy.

    Keyed by the grid position (a grid-perfect bass note sits there); the value is the
    shift that puts the bass note on the kick as it was actually played.
    """
    push = push_ms * bpm / 60000
    offsets: dict[float, float] = {}
    for note in notes:
        if note.pitch == KICK:
            grid = round(note.start * 4) / 4
            offsets[grid] = (note.start - grid) + push
    return offsets


def finalize_song(
    song_dir: Path,
    out_dir: Path,
    profile: dict,
    *,
    looseness: float = 0.6,
) -> list[Path]:
    """Write the humanized, named files for every section; returns the MIDI paths."""
    song_dir, out_dir = Path(song_dir), Path(out_dir)
    errors = validate_song_dir(song_dir)
    if errors:
        raise FinalizeError("song is not valid:\n" + "\n".join(errors))
    song = load_song(song_dir / "song.json")
    raw = json.loads((song_dir / "song.json").read_text())
    takes = raw.get("sheet", {}).get("takes", {})
    keys = list(dict.fromkeys(song.structure))

    targets = {
        (key, instrument): out_dir / f"{song.id}-{key}-{instrument}.mid"
        for key in keys
        for instrument in ORDER
        if instrument in song.sections[key].instruments
    }
    sheet_path = out_dir / f"{song.id}-song-sheet.json"
    setup_path = out_dir / f"{song.id}-setup.md"
    clashes = [p for p in (*targets.values(), sheet_path, setup_path) if p.exists()]
    if clashes:
        raise FinalizeError(
            "these files already exist, nothing written: " + ", ".join(p.name for p in clashes)
        )

    library_drums = set(raw.get("sheet", {}).get("drum_patterns", {}))
    plan: list[tuple[Path, str, list[Note]]] = []
    for key in keys:
        section = song.sections[key]
        kick_offsets: dict[float, float] | None = None
        for instrument in ORDER:
            if instrument not in section.instruments:
                continue
            written = read_pattern(song_dir / key / f"{instrument}.mid")
            from_kit = instrument == "drums" and key in library_drums
            push_ms = song.push_pull_ms.get(instrument, 0)
            notes, applied = humanize_notes(
                written,
                instrument=instrument,
                push_ms=push_ms,
                bpm=song.bpm,
                profile=profile,
                seed=f"{song.id}/{key}/{instrument}/{takes.get(instrument, 0)}",
                bars=section.bars,
                beats_per_bar=song.beats_per_bar,
                # kit drums were played by a human: keep their timing and add only the push
                looseness=0.0 if from_kit else looseness,
                kick_offsets=kick_offsets,
            )
            if instrument == "drums":
                kick_offsets = library_kick_offsets(written, push_ms, song.bpm) if from_kit else applied
            plan.append((targets[(key, instrument)], key, notes))

    out_dir.mkdir(parents=True, exist_ok=True)
    for path, key, notes in plan:
        write_pattern(
            path, bpm=song.bpm, time_sig=song.time_sig, bars=song.sections[key].bars, notes=notes
        )
    sheet_path.write_text((song_dir / "song.json").read_text())
    written = {key: list(song.sections[key].instruments) for key in keys}
    setup_path.write_text(setup_sheet(song, written, song.reference_lane))
    return [path for path, _, _ in plan]
