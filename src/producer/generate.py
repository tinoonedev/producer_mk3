"""Write one instrument of a new song by retargeting and varying the reference's patterns.

Each pattern starts as the reference song's pattern for the matching section, is
moved onto the new song's key and chords (`retarget`), then given small seeded
changes (`vary`) so repeated sections and different seeds do not come out
identical. The result is on the grid; feel is applied later, at finalize.
"""

from __future__ import annotations

import json
import random
import zlib
from dataclasses import replace
from pathlib import Path

from producer.authoring import Note, read_pattern, tidy, write_pattern
from producer.drumpicks import DrumChoices, DrumPicker
from producer.patterns import DEFAULT_DIR as DEFAULT_PATTERNS
from producer.patterns import guitar_notes
from producer.schema import load_song
from producer.theory import chord_bass_pc, chord_root_pc, fold, third_interval
from producer.validate import NOTE_RANGES

ORDER = ("drums", "bass", "keys", "guitar")
_PREREQUISITE = {"bass": "drums", "keys": "bass", "guitar": "bass"}

KICK, SNARE, HAT = 36, 38, 42
EPS = 1e-6


class OrderError(RuntimeError):
    """An instrument was asked for before the one it plays against."""


def pattern_seed(base: int, song_id: str, section_key: str, instrument: str, take: int) -> int:
    """A stable seed for one pattern (crc32, never hash(), so it survives restarts)."""
    joined = "|".join([song_id, section_key, instrument, str(take)])
    return zlib.crc32(joined.encode()) + base


def retarget(
    notes: list[Note],
    ref_chords: list[str],
    new_chords: list[str],
    instrument: str,
    bars: int,
    beats_per_bar: int,
) -> list[Note]:
    """Move a pattern from the reference chords onto the new chords, bar by bar."""
    if instrument == "drums":
        return list(notes)
    if len(ref_chords) != len(new_chords):
        raise ValueError(
            f"reference has {len(ref_chords)} chords but the song has {len(new_chords)}"
        )
    low, high = NOTE_RANGES[instrument]
    anchor = chord_bass_pc if instrument == "bass" else chord_root_pc
    out = []
    for note in notes:
        bar = min(int(note.start // beats_per_bar), bars - 1, len(ref_chords) - 1)
        ref, new = ref_chords[bar], new_chords[bar]
        move = fold(anchor(new) - anchor(ref))
        if (note.pitch - chord_root_pc(ref)) % 12 == third_interval(ref):
            move += third_interval(new) - third_interval(ref)
        pitch = note.pitch + move
        while pitch < low:
            pitch += 12
        while pitch > high:
            pitch -= 12
        out.append(replace(note, pitch=pitch))
    return out


def _bar_notes(notes: list[Note], bar: int, beats_per_bar: int) -> list[Note]:
    start = bar * beats_per_bar
    return sorted(
        (n for n in notes if start - EPS <= n.start < start + beats_per_bar - EPS),
        key=lambda n: (n.start, n.pitch),
    )


def _near(starts: list[float], at: float, tolerance: float) -> bool:
    return any(abs(s - at) <= tolerance + EPS for s in starts)


def _vary_drums(notes, energy, bars, bpb, rng):
    result = []
    for bar in range(bars):
        here = _bar_notes(notes, bar, bpb)
        # fixed draws per bar keep the stream aligned whatever the conditions say
        ghost_roll, slot, kick_roll, hat_roll, hat_pick = (
            rng.random(), rng.choice((1.75, 3.75)), rng.random(), rng.random(), rng.random(),
        )
        if bar >= 1:
            base = bar * bpb
            hits = [n.start for n in here if n.pitch in (KICK, SNARE)]
            if ghost_roll < 0.05 * energy and slot < bpb and not _near(hits, base + slot, 0.125):
                here.append(Note(base + slot, 0.25, SNARE, 40))
            kicks = [n.start for n in here if n.pitch == KICK]
            if energy >= 3 and kick_roll < 0.10 and 3.5 < bpb and not _near(kicks, base + 3.5, 0.01):
                here.append(Note(base + 3.5, 0.25, KICK, 90))
            if energy <= 2 and hat_roll < 0.08:
                hats = [n for n in here if n.pitch == HAT and n.start > base + EPS]
                if hats:
                    victim = hats[int(hat_pick * len(hats))]
                    here = [n for n in here if n is not victim]
        result += here
    return result


def _vary_bass(notes, bars, bpb, rng, kicks):
    result = []
    for bar in range(bars):
        here = _bar_notes(notes, bar, bpb)
        pickup_roll, drop_roll, drop_pick = rng.random(), rng.random(), rng.random()
        base = bar * bpb
        following = _bar_notes(notes, bar + 1, bpb) if bar + 1 < bars else []
        if drop_roll < 0.10 and len(here) > 1:
            candidates = [n for n in here[1:] if not _near(kicks, n.start, 0.25)]
            if candidates:
                victim = candidates[int(drop_pick * len(candidates))]
                here = [n for n in here if n is not victim]
        spot = base + 3.5
        if (
            pickup_roll < 0.12
            and 3.5 < bpb
            and following
            and _near(kicks, spot, 0.01)
            and not any(n.start <= spot + EPS < n.start + n.length for n in here)
        ):
            here.append(Note(spot, 0.4, following[0].pitch, 80))
        result += here
    return result


def _vary_pitched(notes, instrument, bars, bpb, rng):
    high = NOTE_RANGES[instrument][1]
    result = []
    for bar in range(bars):
        here = _bar_notes(notes, bar, bpb)
        if rng.random() < 0.25 and here:
            lowest = min(here, key=lambda n: (n.pitch, n.start))
            clash = any(n.start == lowest.start and n.pitch == lowest.pitch + 12 for n in here)
            if lowest.pitch + 12 <= high and not clash:
                here = [replace(n, pitch=n.pitch + 12) if n is lowest else n for n in here]
        result += here
    return result


def vary(
    notes: list[Note],
    instrument: str,
    *,
    energy: int,
    bars: int,
    beats_per_bar: int,
    rng: random.Random,
    kicks: list[float],
) -> list[Note]:
    """Small seeded changes to a retargeted pattern; the result is always tidy."""
    if instrument == "drums":
        changed = _vary_drums(notes, energy, bars, beats_per_bar, rng)
    elif instrument == "bass":
        changed = _vary_bass(notes, bars, beats_per_bar, rng, kicks)
    else:
        changed = _vary_pitched(notes, instrument, bars, beats_per_bar, rng)
    return tidy(changed, bars * beats_per_bar)


def write_instrument(
    song_dir: Path,
    instrument: str,
    library_dir: Path,
    *,
    redo: bool = False,
    guitar_patterns: dict[str, str] | None = None,
    patterns_dir: Path | None = None,
    drums: DrumChoices | None = None,
) -> tuple[list[Path], list[str]]:
    """Write one instrument for every section of the song; returns (files, warnings).

    For guitar, `guitar_patterns` maps a section key (or "*" for every section) to a
    pattern id from the phrase library in `patterns_dir`. For drums, `drums` picks kit
    grooves the same way. Sections without a choice still come from the reference song.
    """
    if guitar_patterns and instrument != "guitar":
        raise ValueError("pattern choices are only for guitar")
    if drums is not None and instrument != "drums":
        raise ValueError("drum picks are only for drums")
    song_dir = Path(song_dir)
    data = json.loads((song_dir / "song.json").read_text())
    sheet = data.get("sheet")
    if not sheet:
        raise ValueError(f"{song_dir} has no song sheet; start it with `producer new`")
    if instrument not in ORDER:
        raise ValueError(f"unknown instrument {instrument!r}; choose from {', '.join(ORDER)}")

    reference = load_song(Path(library_dir) / sheet["reference"] / "song.json")
    played = {i for s in reference.sections.values() for i in s.instruments}
    if instrument not in played:
        raise ValueError(f"the reference song {reference.id} has no {instrument}")
    written = sheet["written"]
    again = instrument in written
    if again and not redo:
        raise FileExistsError(f"{instrument} is already written; use --redo for a new take")
    needed = _PREREQUISITE.get(instrument)
    if needed in played and needed not in written:
        raise OrderError(f"write {needed} before {instrument}")

    song = load_song(song_dir / "song.json")
    choices = dict(guitar_patterns or {})
    for key in choices:
        if key != "*" and key not in song.sections:
            raise ValueError(f"no section {key!r} in the song (has {', '.join(song.sections)})")
    take = sheet["takes"].get(instrument, 0) + (1 if again else 0)
    recorded = sheet.get("drum_patterns") if instrument == "drums" else None
    if recorded and again:
        # a redo keeps the grooves and variants Alvaro chose earlier; new picks replace
        # the sections they name, and a "*" pick starts over for every section
        base = drums or DrumChoices(grooves={})
        keep = {} if "*" in base.grooves else {k: v for k, v in recorded.items() if k not in base.grooves}
        drums = replace(
            base,
            grooves={**{k: v["groove"] for k, v in keep.items()}, **base.grooves},
            variants={**{k: v["variant"] for k, v in keep.items()}, **base.variants},
            extended=base.extended or any(v["extended"] for v in keep.values()),
        )
    picker = DrumPicker(drums, list(song.sections)) if drums and drums.grooves else None
    drum_record: dict[str, dict] = {}
    plan: list[tuple[str, Path, list[Note]]] = []
    chosen: dict[str, str] = {}
    for key, section in song.sections.items():
        ref_section = reference.sections[sheet["sections"][key]]
        pattern_id = choices.get(key, choices.get("*"))
        if picker and picker.picks(key) and (instrument in ref_section.instruments or picker.named(key)):
            notes, drum_record[key] = picker.section(
                key, bars=section.bars, energy=section.energy,
                beats_per_bar=song.beats_per_bar, bpm=song.bpm,
                seed=str(pattern_seed(sheet["seed"], song.id, key, instrument, take)),
            )
            plan.append((key, song_dir / key / f"{instrument}.mid", notes))
            continue
        if instrument not in ref_section.instruments and key not in choices:
            continue  # a section named on its own is written even where the reference is silent
        if pattern_id:
            notes = guitar_notes(
                patterns_dir or DEFAULT_PATTERNS, pattern_id, list(section.chords),
                song.beats_per_bar, section.bars,
            )
            chosen[key] = pattern_id
            plan.append((key, song_dir / key / f"{instrument}.mid", notes))
            continue
        source = Path(library_dir) / reference.id / ref_section.name / f"{instrument}.mid"
        moved = retarget(
            read_pattern(source), list(ref_section.chords), list(section.chords),
            instrument, section.bars, song.beats_per_bar,
        )
        drums = song_dir / key / "drums.mid"
        kicks = [n.start for n in read_pattern(drums) if n.pitch == KICK] if drums.exists() else []
        rng = random.Random(pattern_seed(sheet["seed"], song.id, key, instrument, take))
        notes = vary(
            moved, instrument, energy=section.energy, bars=section.bars,
            beats_per_bar=song.beats_per_bar, rng=rng, kicks=kicks,
        )
        plan.append((key, song_dir / key / f"{instrument}.mid", notes))

    files = []
    for key, path, notes in plan:
        write_pattern(
            path, bpm=song.bpm, time_sig=song.time_sig,
            bars=song.sections[key].bars, notes=notes,
        )
        listed = data["sections"][key]["instruments"]
        if instrument not in listed:
            listed.append(instrument)
            listed.sort(key=ORDER.index)
        files.append(path)

    if instrument == "guitar":
        if chosen:
            sheet["guitar_patterns"] = chosen
        else:
            sheet.pop("guitar_patterns", None)

    if instrument == "drums":
        if drum_record:
            sheet["drum_patterns"] = drum_record
        else:
            sheet.pop("drum_patterns", None)

    warnings = [
        f"{key}: these drums use notes outside pads 36 to 51; where they land in Maschine is unverified"
        for key, rec in drum_record.items() if rec["extended"]
    ]
    if again:
        sheet["takes"][instrument] = take
        later = [i for i in ORDER[ORDER.index(instrument) + 1:] if i in written]
        if later:
            warnings.append(
                f"{instrument} was rewritten; {', '.join(later)} were written against the "
                f"old {instrument}. Run write --redo for them to follow the new one."
            )
    else:
        written.append(instrument)
    (song_dir / "song.json").write_text(json.dumps(data, indent=2) + "\n")
    return files, warnings
