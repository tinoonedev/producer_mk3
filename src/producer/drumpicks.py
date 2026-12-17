"""Turn a chosen kit file into a drum section: tile the groove, add fills.

The kit's grooves are 2 bars and its fills 1 bar. A groove is tiled to fill the
section; fills replace the last bar of the section and the last bar of every
8 bars inside a longer one. Note timing is kept exactly as the kit's player
played it (see docs/superpowers/specs/2026-12-17-drum-library-design.md).
"""

from __future__ import annotations

import random
import zlib
from dataclasses import dataclass, field, replace
from pathlib import Path

from producer.authoring import Note, read_pattern, tidy
from producer.drumkit import DEFAULT_INDEX, DEFAULT_KIT_DIR, KitError, load_index
from producer.feel import humanize_notes, load_profile

KICK, SNARE, HAT, RIDE = 36, 38, 42, 51
EPS = 1e-6
OFF_BEAT = 0.12  # a hat or ride note this far from a whole beat may be dropped
CLEAR = 0.125  # an added note needs this much room from a kick or snare


def fill_bars(bars: int) -> list[int]:
    """0-based bars that take a fill: every 8th bar inside the section, then the last bar."""
    return [i for i in range(bars - 1) if (i + 1) % 8 == 0] + [bars - 1]


def choose_fill(
    index: dict, groove: dict, *, seed: str, variant: int, extended: bool
) -> dict | None:
    """A one-bar fill from the groove's own set, or None when the set has none.

    The same seed and variant always give the same fill; the next variant gives the next one.
    """
    candidates = sorted(
        (
            e for e in index["entries"]
            if e["kind"] == "fill"
            and e["style"] == groove["style"]
            and e["set"] == groove["set"]
            and e["bars"] == 1
            and e["meter"] == groove["meter"]
            and (e["pad_safe"] or extended)
        ),
        key=lambda e: e["id"],
    )
    if not candidates:
        return None
    return candidates[(zlib.crc32(seed.encode()) + variant) % len(candidates)]


def _meter_check(entry: dict, beats_per_bar: int) -> None:
    if entry["meter"] != beats_per_bar:
        raise ValueError(
            f"{entry['id']} is {entry['meter']}/4 but the song is {beats_per_bar}/4; "
            "choose a groove in the song's meter"
        )


def library_drum_notes(
    kit_dir: Path,
    groove: dict,
    fill: dict | None,
    *,
    bars: int,
    beats_per_bar: int,
    bpm: int = 120,
    variant: int = 0,
    seed: str = "",
    profile: dict | None = None,
) -> list[Note]:
    """The kit groove (and fill) fitted to a section of `bars` bars; notes in beats."""
    if bars < 2:
        raise ValueError(f"a library groove needs a section of at least 2 bars, got {bars}")
    _meter_check(groove, beats_per_bar)
    if fill is not None:
        _meter_check(fill, beats_per_bar)

    kit_dir = Path(kit_dir)
    source = read_pattern(kit_dir / groove["file"])
    fill_notes = read_pattern(kit_dir / fill["file"]) if fill is not None else []
    fills = set(fill_bars(bars)) if fill is not None else set()

    out: list[Note] = []
    for bar in range(bars):
        here = bar * beats_per_bar
        if bar in fills:
            out += [
                replace(n, start=n.start + here)
                for n in fill_notes if 0 <= n.start < beats_per_bar
            ]
            continue
        low = (bar % groove["bars"]) * beats_per_bar
        out += [
            replace(n, start=n.start - low + here)
            for n in source if low <= n.start < low + beats_per_bar
        ]
    out = tidy(out, bars * beats_per_bar)
    if variant:
        out = vary_library(
            out, bars=bars, beats_per_bar=beats_per_bar, bpm=bpm, variant=variant,
            seed=seed, profile=profile or load_profile(),
        )
    return out


def _near(notes: list[Note], pitches: tuple[int, ...], at: float) -> bool:
    return any(n.pitch in pitches and abs(n.start - at) <= CLEAR + EPS for n in notes)


def vary_library(
    notes: list[Note],
    *,
    bars: int,
    beats_per_bar: int,
    bpm: int,
    variant: int,
    seed: str,
    profile: dict,
) -> list[Note]:
    """Small seeded changes to a kit groove. Variant 0 returns the notes as played.

    From bar 2 on, each bar takes at most two of: drop one off-beat hat or ride
    note, add a soft ghost snare, add a kick pickup on the last eighth. Notes the
    kit's player played are never moved, and only kick, snare, hat and ride are
    ever touched. Added notes take a small off-grid offset from the feel profile.
    """
    if variant == 0:
        return notes
    rng = random.Random(f"{seed}/v{variant}")
    removed: set[int] = set()
    added: list[Note] = []
    for bar in range(1, bars):
        base = bar * beats_per_bar
        # fixed draws per bar keep the stream aligned whatever the conditions say
        rolls = [("drop", rng.random()), ("ghost", rng.random()), ("pickup", rng.random())]
        victim, slot = rng.random(), rng.choice((1.75, 3.75))
        chosen = [name for roll, name in sorted((r, n) for n, r in rolls) if roll < 0.5][:2]
        if "drop" in chosen:
            options = [
                i for i, n in enumerate(notes)
                if base <= n.start < base + beats_per_bar
                and n.pitch in (HAT, RIDE)
                and abs(n.start - round(n.start)) > OFF_BEAT
            ]
            if options:
                removed.add(options[int(victim * len(options))])
        if "ghost" in chosen and slot < beats_per_bar and not _near(notes, (KICK, SNARE), base + slot):
            added.append(Note(base + slot, 0.25, SNARE, 40))
        if (
            "pickup" in chosen
            and beats_per_bar > 3.5
            and not _near(notes, (KICK,), base + 3.5)
        ):
            added.append(Note(base + 3.5, 0.25, KICK, 90))
    if added:
        added, _ = humanize_notes(
            added, instrument="drums", push_ms=0, bpm=bpm, profile=profile,
            seed=f"{seed}/v{variant}/added", bars=bars, beats_per_bar=beats_per_bar,
            looseness=1.0,
        )
    kept = [n for i, n in enumerate(notes) if i not in removed]
    return tidy(kept + added, bars * beats_per_bar)


@dataclass(frozen=True)
class DrumChoices:
    """What Alvaro asked for when writing drums from the kit.

    Every dict is keyed by section key; "*" means every section, and a section key
    wins over "*". `grooves` maps to groove ids, `fills` to fill ids, `variants` to
    variant numbers. With no `grooves`, a `--redo` reuses the picks the sheet recorded.
    """

    grooves: dict[str, str]
    fills: dict[str, str] = field(default_factory=dict)
    variants: dict[str, int] = field(default_factory=dict)
    no_fill: bool = False
    extended: bool = False
    kit_dir: Path | None = None
    index_path: Path | None = None


class DrumPicker:
    """Checks a DrumChoices against the index and the kit, then builds each picked section.

    All checks that can fail (unknown ids, notes outside the pads, a missing kit folder or
    file, a wrong meter) happen before the caller writes anything.
    """

    def __init__(self, choices: DrumChoices, section_names: list[str]):
        self.choices = choices
        self.kit_dir = Path(choices.kit_dir or DEFAULT_KIT_DIR)
        if not self.kit_dir.is_dir():
            raise KitError(
                f"kit folder not found: {self.kit_dir}. Pass --kit-dir with the MIDI Files folder."
            )
        self.index = load_index(choices.index_path or DEFAULT_INDEX)
        self._entries = {e["id"]: e for e in self.index["entries"]}
        self._profile = load_profile()
        self._used: dict[str, int] = {}
        named = {k for group in (choices.grooves, choices.fills, choices.variants) for k in group}
        for key in sorted(named - {"*"}):
            if key not in section_names:
                raise ValueError(f"no section {key!r} in the song (has {', '.join(section_names)})")
        for pick in choices.grooves.values():
            self._find(pick, "groove")
        for pick in choices.fills.values():
            self._find(pick, "fill")

    def _find(self, pick: str, kind: str) -> dict:
        entry = self._entries.get(pick)
        if entry is None:
            near = [i for i in self._entries if i.startswith(pick.rsplit("-", 1)[0])][:5]
            hint = f" Near it: {', '.join(near)}." if near else ""
            raise ValueError(f"unknown drum pattern {pick!r}; list them with `producer drums list`.{hint}")
        if entry["kind"] != kind:
            raise ValueError(f"{pick} is a {entry['kind']}, not a {kind}")
        if not entry["pad_safe"] and not self.choices.extended:
            raise ValueError(
                f"{pick} uses notes outside the 16 pads (36 to 51), and where they land in "
                "Maschine is unverified; pass --extended to use it"
            )
        return entry

    def picks(self, key: str) -> bool:
        """True when this section has a groove (named, or through "*")."""
        return key in self.choices.grooves or "*" in self.choices.grooves

    def named(self, key: str) -> bool:
        """True when the section is named on its own, so it is written even where the reference is silent."""
        return key in self.choices.grooves

    def section(
        self, key: str, *, bars: int, energy: int, beats_per_bar: int, bpm: int, seed: str
    ) -> tuple[list[Note], dict]:
        """The section's notes and its sheet record."""
        c = self.choices
        groove = self._find(c.grooves.get(key, c.grooves.get("*")), "groove")
        variant = c.variants.get(key, c.variants.get("*"))
        before = self._used.get(groove["id"], 0)
        self._used[groove["id"]] = before + 1
        if variant is None:
            variant = before  # one more than the earlier sections that used this groove
        fill = None
        if not c.no_fill:
            explicit = c.fills.get(key, c.fills.get("*"))
            if explicit:
                fill = self._find(explicit, "fill")
            elif bars >= 4 and energy >= 2:
                fill = choose_fill(self.index, groove, seed=seed, variant=variant, extended=c.extended)
        for entry in (groove, fill):
            if entry and not (self.kit_dir / entry["file"]).is_file():
                raise FileNotFoundError(
                    f"the kit no longer has {entry['file']} (listed in the drum index); "
                    "rebuild the index with `producer drum-index`"
                )
        notes = library_drum_notes(
            self.kit_dir, groove, fill, bars=bars, beats_per_bar=beats_per_bar, bpm=bpm,
            variant=variant, seed=seed, profile=self._profile,
        )
        record = {
            "groove": groove["id"],
            "fill": fill["id"] if fill else None,
            "variant": variant,
            "extended": not groove["pad_safe"] or bool(fill and not fill["pad_safe"]),
        }
        return notes, record
