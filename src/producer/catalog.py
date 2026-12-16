"""Search the fake-song library and propose a structure, BPM and key for a style."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from producer.schema import Song, SongError, load_song
from producer.theory import scale_pcs

W_COVERAGE = 0.7
W_BPM = 0.2
W_MODE = 0.1  # mode is a hard filter, so every surviving song agrees


class NoMatchError(ValueError):
    """No song in the library fits the request."""


@dataclass(frozen=True)
class CatalogEntry:
    dir: Path
    song: Song


@dataclass(frozen=True)
class Match:
    entry: CatalogEntry
    score: float
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class ProposedSection:
    name: str
    bars: int
    energy: int


@dataclass(frozen=True)
class Proposal:
    reference: CatalogEntry
    alternatives: tuple[Match, ...]
    bpm: int
    key: str
    mode: str
    structure: tuple[ProposedSection, ...]
    reasons: tuple[str, ...]


def load_catalog(library_dir: Path) -> list[CatalogEntry]:
    """Every song folder that loads; broken folders are skipped (`producer validate` reports them)."""
    entries = []
    for child in sorted(Path(library_dir).iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        try:
            entries.append(CatalogEntry(child, load_song(child / "song.json")))
        except SongError:
            continue
    return entries


def known_tags(entries: list[CatalogEntry]) -> list[str]:
    """Every style tag and lane name in the library, sorted."""
    return sorted(
        {tag for e in entries for tag in e.song.style_tags}
        | {e.song.reference_lane for e in entries}
    )


def _coverage(song: Song, words: list[str]) -> tuple[float, list[str]]:
    if not words:
        return 1.0, []
    tags = [t.lower() for t in song.style_tags]
    lane = song.reference_lane.lower()
    matched = [w for w in words if any(w in t for t in tags) or w in lane]
    return len(matched) / len(words), matched


def find_matches(
    entries: list[CatalogEntry],
    style: list[str],
    *,
    bpm: int | None = None,
    mode: str | None = None,
    limit: int = 3,
) -> list[Match]:
    """The closest songs for a style, best first. Raises NoMatchError when nothing fits."""
    words = [w.lower() for w in style]
    pool = [e for e in entries if mode is None or e.song.mode == mode]
    if not pool:
        raise NoMatchError(
            f"no song in {mode!r} mode; the library has: {', '.join(known_tags(entries))}"
        )
    scored = []
    for entry in pool:
        coverage, matched = _coverage(entry.song, words)
        if words and coverage == 0:
            continue
        closeness = 1.0 if bpm is None else 1 - min(1.0, abs(bpm - entry.song.bpm) / entry.song.bpm)
        score = W_COVERAGE * coverage + W_BPM * closeness + W_MODE
        reasons = []
        if matched:
            reasons.append("matched " + ", ".join(matched))
        if bpm is not None:
            reasons.append(f"{entry.song.bpm} BPM vs requested {bpm}")
        scored.append(Match(entry, score, tuple(reasons)))
    if not scored:
        raise NoMatchError(
            f"no song matches {' '.join(style)!r}; the library has: {', '.join(known_tags(entries))}"
        )
    scored.sort(key=lambda m: (-m.score, m.entry.song.id))
    return scored[:limit]


def propose(
    entries: list[CatalogEntry],
    style: list[str],
    *,
    bpm: int | None = None,
    key: str | None = None,
    mode: str | None = None,
) -> Proposal:
    """Pick the closest song and propose its structure at the requested (or its own) BPM and key."""
    matches = find_matches(entries, style, bpm=bpm, mode=mode, limit=3)
    ref = matches[0].entry
    song = ref.song
    chosen_bpm = bpm if bpm is not None else song.bpm
    chosen_key = key if key is not None else song.key
    scale_pcs(chosen_key, song.mode)  # raises ValueError for a key name that does not parse

    reasons = [f"closest lane: {song.reference_lane}"]
    if matches[0].reasons:
        reasons.append(f"{matches[0].reasons[0]} ({', '.join(song.style_tags)})")
    low, high = round(song.bpm * 0.8), round(song.bpm * 1.25)
    if not low <= chosen_bpm <= high:
        reasons.append(
            f"{chosen_bpm} BPM is outside this lane's comfortable range ({low}-{high}); "
            "the feel may not transfer"
        )
    if chosen_key != song.key:
        reasons.append(f"transposing from {song.key} to {chosen_key}")

    structure = tuple(
        ProposedSection(name, song.sections[name].bars, song.sections[name].energy)
        for name in song.structure
    )
    return Proposal(
        reference=ref,
        alternatives=tuple(matches[1:]),
        bpm=chosen_bpm,
        key=chosen_key,
        mode=song.mode,
        structure=structure,
        reasons=tuple(reasons),
    )


def describe(p: Proposal) -> str:
    """A readable summary of a proposal."""
    song = p.reference.song
    total = sum(s.bars for s in p.structure)
    lines = [
        f"Proposal: {song.title}  ({song.reference_lane})",
        f"  {p.key} {p.mode} · {p.bpm} BPM · {song.time_sig[0]}/{song.time_sig[1]} · {total} bars",
        "  structure: " + " · ".join(f"{s.name} {s.bars} (energy {s.energy})" for s in p.structure),
        "  why:",
        *[f"    - {reason}" for reason in p.reasons],
    ]
    if p.alternatives:
        lines.append(
            "  also close: "
            + ", ".join(f"{m.entry.song.id} ({m.score:.2f})" for m in p.alternatives)
        )
    return "\n".join(lines)
