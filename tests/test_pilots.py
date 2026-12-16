"""Musical-sanity checks that every song in the library must pass.

The library folder defaults to ./library; set PRODUCER_LIBRARY to point the
same checks at another folder (used to prove the checks catch bad music).
With no songs the tests are skipped.
"""

from __future__ import annotations

import os
from itertools import combinations
from pathlib import Path

import mido
import pytest

from producer.schema import load_song
from producer.theory import chord_bass_pc, scale_pcs
from producer.validate import validate_song_dir

TPB = 480
SIXTEENTH = TPB // 4
KICK = 36

LIBRARY = Path(os.environ.get("PRODUCER_LIBRARY", Path(__file__).parent.parent / "library"))
SONGS = (
    sorted(p for p in LIBRARY.iterdir() if p.is_dir() and not p.name.startswith("."))
    if LIBRARY.is_dir()
    else []
)

songs = pytest.mark.parametrize("song_dir", SONGS, ids=[p.name for p in SONGS])


def read_notes(path: Path) -> list[tuple[int, int]]:
    """(pitch, onset tick) for every note-on in a MIDI file."""
    notes = []
    for track in mido.MidiFile(path).tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                notes.append((msg.note, tick))
    return sorted(notes, key=lambda n: n[1])


def section_notes(song_dir: Path, song, name: str) -> dict[str, list[tuple[int, int]]]:
    section = song.sections[name]
    return {inst: read_notes(song_dir / name / f"{inst}.mid") for inst in section.instruments}


@songs
def test_library_validates(song_dir):
    assert validate_song_dir(song_dir) == []


@songs
def test_density_follows_energy(song_dir):
    song = load_song(song_dir / "song.json")
    density = {
        name: sum(len(n) for n in section_notes(song_dir, song, name).values()) / section.bars
        for name, section in song.sections.items()
    }
    for a, b in combinations(song.sections.values(), 2):
        low, high = (a, b) if a.energy < b.energy else (b, a)
        if low.energy < high.energy:
            assert density[low.name] <= density[high.name], (
                f"{low.name} (energy {low.energy}) is denser than "
                f"{high.name} (energy {high.energy})"
            )


@songs
def test_bass_plays_chord_bass_note_on_first_beat(song_dir):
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
    if not bars_with_bass:
        pytest.skip("no bass in this song")
    assert hits / bars_with_bass >= 0.8, f"bass root on beat 1 in {hits}/{bars_with_bass} bars"


@songs
def test_bass_locks_to_kick(song_dir):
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
    if not onsets:
        pytest.skip("no section has both drums and bass")
    assert locked / onsets >= 0.4, f"only {locked}/{onsets} bass onsets lock to the kick"


@songs
def test_pitched_notes_are_diatonic(song_dir):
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
    if not total:
        pytest.skip("no pitched notes")
    assert inside / total >= 0.9, f"{inside}/{total} pitched notes are in {song.key} {song.mode}"


@songs
def test_sections_are_not_clones(song_dir):
    song = load_song(song_dir / "song.json")
    for a, b in combinations(song.sections.values(), 2):
        same = (
            set(a.instruments) == set(b.instruments)
            and a.energy == b.energy
            and a.chords == b.chords
        )
        assert not same, f"sections {a.name} and {b.name} are identical on paper"
