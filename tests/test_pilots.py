"""Musical-sanity checks that every song in the library must pass.

The checks themselves live in producer.sanity (the engine runs the same ones on
the songs it generates). The library folder defaults to ./library; set
PRODUCER_LIBRARY to point the same tests at another folder, e.g. to prove they
catch bad music. With no songs the tests are skipped.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from producer import sanity
from producer.validate import validate_song_dir

LIBRARY = Path(os.environ.get("PRODUCER_LIBRARY", Path(__file__).parent.parent / "library"))
SONGS = (
    sorted(p for p in LIBRARY.iterdir() if p.is_dir() and not p.name.startswith("."))
    if LIBRARY.is_dir()
    else []
)

songs = pytest.mark.parametrize("song_dir", SONGS, ids=[p.name for p in SONGS])


@songs
def test_library_validates(song_dir):
    assert validate_song_dir(song_dir) == []


@songs
def test_density_follows_energy(song_dir):
    assert sanity.density_follows_energy(song_dir) == []


@songs
def test_bass_plays_chord_bass_note_on_first_beat(song_dir):
    assert sanity.bass_on_chord_root(song_dir) == []


@songs
def test_bass_locks_to_kick(song_dir):
    assert sanity.bass_locks_to_kick(song_dir) == []


@songs
def test_pitched_notes_are_diatonic(song_dir):
    assert sanity.pitched_notes_diatonic(song_dir) == []


@songs
def test_sections_are_not_clones(song_dir):
    assert sanity.sections_are_distinct(song_dir) == []
