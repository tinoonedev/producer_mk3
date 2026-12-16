"""Musical-sanity checks for a library-format song.

Each check takes a song folder and returns a list of failure messages; an empty
list means it passed (or does not apply, e.g. no bass in the song). The same
checks guard the hand-authored library and the songs the engine generates.
"""

from __future__ import annotations

import re
from itertools import combinations
from pathlib import Path

import mido

from producer.schema import load_song
from producer.theory import chord_bass_pc, scale_pcs
from producer.validate import validate_song_dir

TPB = 480
SIXTEENTH = TPB // 4
KICK = 36

BASS_ROOT_RATIO = 0.8
KICK_LOCK_RATIO = 0.4
DIATONIC_RATIO = 0.9

_VARIANT_SUFFIX = re.compile(r"-[a-z]$")


def read_notes(path: Path) -> list[tuple[int, int]]:
    """(pitch, onset tick) for every note-on in a MIDI file, in time order."""
    notes = []
    for track in mido.MidiFile(path).tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                notes.append((msg.note, tick))
    return sorted(notes, key=lambda n: n[1])


def density_follows_energy(song_dir: Path) -> list[str]:
    """A section with higher energy must never have fewer notes per bar than a lower one."""
    song = load_song(Path(song_dir) / "song.json")
    density = {
        name: sum(len(read_notes(Path(song_dir) / name / f"{inst}.mid")) for inst in section.instruments)
        / section.bars
        for name, section in song.sections.items()
    }
    messages = []
    for a, b in combinations(song.sections.values(), 2):
        low, high = (a, b) if a.energy < b.energy else (b, a)
        if low.energy < high.energy and density[low.name] > density[high.name]:
            messages.append(
                f"{low.name} (energy {low.energy}, {density[low.name]:.1f} notes/bar) is denser "
                f"than {high.name} (energy {high.energy}, {density[high.name]:.1f} notes/bar)"
            )
    return messages


def bass_on_chord_root(song_dir: Path) -> list[str]:
    """In at least 80% of bars with bass, the lowest note on beat 1 is the chord's bass note."""
    song_dir = Path(song_dir)
    song = load_song(song_dir / "song.json")
    bar_ticks = song.beats_per_bar * TPB
    bars_with_bass = hits = 0
    for name, section in song.sections.items():
        if "bass" not in section.instruments:
            continue
        notes = read_notes(song_dir / name / "bass.mid")
        for bar, chord in enumerate(section.chords):
            start = bar * bar_ticks
            in_bar = [n for n in notes if start <= n[1] < start + bar_ticks]
            if not in_bar:
                continue
            bars_with_bass += 1
            on_one = [n for n in in_bar if n[1] < start + TPB]
            if on_one and min(p for p, _ in on_one) % 12 == chord_bass_pc(chord):
                hits += 1
    if bars_with_bass and hits / bars_with_bass < BASS_ROOT_RATIO:
        return [f"bass plays the chord's bass note on beat 1 in only {hits}/{bars_with_bass} bars"]
    return []


def bass_locks_to_kick(song_dir: Path) -> list[str]:
    """At least 40% of bass onsets fall within a sixteenth note of a kick."""
    song_dir = Path(song_dir)
    song = load_song(song_dir / "song.json")
    onsets = locked = 0
    for name, section in song.sections.items():
        if not {"drums", "bass"} <= set(section.instruments):
            continue
        kicks = [t for p, t in read_notes(song_dir / name / "drums.mid") if p == KICK]
        for _, tick in read_notes(song_dir / name / "bass.mid"):
            onsets += 1
            if any(abs(tick - k) <= SIXTEENTH for k in kicks):
                locked += 1
    if onsets and locked / onsets < KICK_LOCK_RATIO:
        return [f"only {locked}/{onsets} bass onsets lock to the kick"]
    return []


def pitched_notes_diatonic(song_dir: Path) -> list[str]:
    """At least 90% of bass, keys and guitar notes are in the song's key and mode."""
    song_dir = Path(song_dir)
    song = load_song(song_dir / "song.json")
    scale = scale_pcs(song.key, song.mode)
    total = inside = 0
    for name, section in song.sections.items():
        for inst in section.instruments:
            if inst == "drums":
                continue
            for pitch, _ in read_notes(song_dir / name / f"{inst}.mid"):
                total += 1
                inside += pitch % 12 in scale
    if total and inside / total < DIATONIC_RATIO:
        return [f"only {inside}/{total} pitched notes are in {song.key} {song.mode}"]
    return []


def sections_are_distinct(song_dir: Path) -> list[str]:
    """No two different sections are identical in instruments, energy and chords.

    Sections that differ only by a trailing variant letter (verse-a, verse-b) are
    the same section type and are not compared.
    """
    song = load_song(Path(song_dir) / "song.json")
    messages = []
    for a, b in combinations(song.sections.values(), 2):
        if _VARIANT_SUFFIX.sub("", a.name) == _VARIANT_SUFFIX.sub("", b.name):
            continue
        if set(a.instruments) == set(b.instruments) and a.energy == b.energy and a.chords == b.chords:
            messages.append(f"sections {a.name} and {b.name} are identical on paper")
    return messages


CHECKS = (
    density_follows_energy,
    bass_on_chord_root,
    bass_locks_to_kick,
    pitched_notes_diatonic,
    sections_are_distinct,
)


def check_song(song_dir: Path) -> list[str]:
    """Validator errors if there are any, otherwise every sanity failure."""
    errors = validate_song_dir(Path(song_dir))
    if errors:
        return errors
    return [message for check in CHECKS for message in check(Path(song_dir))]
