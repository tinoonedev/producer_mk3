"""Pilot 2: mid-tempo driving 90s rock (lane of Even Flow by Pearl Jam).

An analogue, not a transcription: tempo, straight-eighth drive, structure and
density curve follow the lane; every note below is original. The MIDI is on the
grid with authored velocities; the `feel` offsets live in song.json for the
engine to apply later.

Run from the repo root: python tools/pilots/driving_rock.py
"""

from __future__ import annotations

from _common import Note, bass_pitch, hit, snare_roll, stack, triad_pcs, write_song

from producer.authoring import CRASH, HAT, KICK, RIDE, SNARE
from producer.theory import chord_bass_pc

SLUG = "driving-rock"
INTRO_CHORDS = ["Em", "Em", "Em", "Em", "C", "C", "D", "D"]
VERSE_CHORDS = ["Em", "Em", "G", "D"] * 4
PRECHORUS_CHORDS = ["Am", "Am", "C", "C", "D", "D", "D", "D"]
CHORUS_CHORDS = ["Em", "C", "G", "D"] * 3 + ["C", "D", "Em", "Em"]
BRIDGE_CHORDS = ["C", "C", "G", "G", "Am", "Am", "D", "D"]

# Intro riff: one bar of E minor pentatonic single notes (beat, pitch, length).
RIFF = [(0, 52, 0.4), (0.5, 52, 0.4), (1.5, 55, 0.4), (2, 57, 0.9), (3, 55, 0.4), (3.5, 59, 0.4)]


# ---------------------------------------------------------------- drums
def drums_intro(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 92), hit(o + 2, KICK, 86)]
        notes += [hit(o + b, HAT, 78 if b % 2 == 0 else 60) for b in range(4)]
    return notes


def drums_verse(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 100), hit(o + 1.5, KICK, 90), hit(o + 2.5, KICK, 94)]
        notes += [hit(o + i * 0.5, HAT, 84 if i % 2 == 0 else 62) for i in range(8)]
        notes.append(hit(o + 1, SNARE, 105))
        if bar % 8 == 7:
            notes += snare_roll(o, (70, 82, 94, 104))
        else:
            notes.append(hit(o + 3, SNARE, 105))
    return notes


def drums_prechorus(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        build = 6 * bar  # crescendo across the section
        notes += [hit(o + b, KICK, 96 + bar) for b in (0, 1.5, 2.5, 3.5)]
        notes += [hit(o + i * 0.5, HAT, min(120, 70 + build + (12 if i % 2 == 0 else 0))) for i in range(8)]
        notes.append(hit(o + 1, SNARE, min(122, 100 + build // 2)))
        if bar == bars - 1:
            notes += snare_roll(o, (80, 92, 104, 118))
        else:
            notes.append(hit(o + 3, SNARE, min(122, 100 + build // 2)))
    return notes


def drums_chorus(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + b, KICK, 110) for b in (0, 1.5, 2.5, 3.5)]
        notes += [hit(o + i * 0.5, RIDE, 100 if i % 2 == 0 else 74) for i in range(8)]
        notes += [hit(o + 1, SNARE, 120), hit(o + 3, SNARE, 120)]
        if bar % 8 == 0:
            notes.append(hit(o, CRASH, 112, 1.0))
    return notes


def drums_bridge(bars: int) -> list[Note]:
    notes: list[Note] = [hit(0, CRASH, 96, 1.0)]
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 90), hit(o + 2, KICK, 84), hit(o + 3.5, KICK, 76)]
        notes += [hit(o + b, RIDE, 80 if b % 2 == 0 else 62) for b in range(4)]
        notes += [hit(o + 1, SNARE, 74), hit(o + 3, SNARE, 74)]
    return notes


# ----------------------------------------------------------------- bass
def bass_drive(chords: list[str], shape: str) -> list[Note]:
    """Four notes a bar on the kick: beat 1, 2&, 3&, and an anticipation of the next chord."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        o = bar * 4
        root = bass_pitch(chord_bass_pc(chord))
        upcoming = bass_pitch(chord_bass_pc(chords[(bar + 1) % len(chords)]))
        if shape == "verse":
            third = root + 7 if bar % 4 == 2 else root
            vels = (100, 88, 92, 80)
            pitches = (root, root, third, upcoming)
        elif shape == "prechorus":
            vels = (104, 92, 96, 88)
            pitches = (root, root, root, upcoming)
        else:  # chorus
            vels = (110, 98, 102, 92)
            pitches = (root, root + 12, root, upcoming)
        for start, length, pitch, vel in zip((0, 1.5, 2.5, 3.5), (1.4, 0.4, 0.9, 0.4), pitches, vels):
            notes.append(Note(o + start, length, pitch, vel))
    return notes


def bass_intro(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        root = bass_pitch(chord_bass_pc(chord))
        notes += [Note(bar * 4, 1.9, root, 92), Note(bar * 4 + 2, 1.9, root, 86)]
    return notes


def bass_bridge(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        o = bar * 4
        root = bass_pitch(chord_bass_pc(chord))
        notes += [Note(o, 1.9, root, 96), Note(o + 2, 1.4, root, 90), Note(o + 3.5, 0.4, root + 7, 80)]
    return notes


# --------------------------------------------------------------- guitar
def guitar_intro(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        for beat, pitch, length in RIFF:
            notes.append(Note(bar * 4 + beat, length, pitch, 96 if beat == 0 else 80))
    return notes


def guitar_chugs(chords: list[str], base_vel: int, crescendo: int = 0) -> list[Note]:
    """Palm-muted eighth-note power-chord dyads (root and fifth)."""
    accents = (1.0, 0.7, 0.7, 0.85, 0.7, 0.7, 0.9, 0.7)
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pitches = stack([triad_pcs(chord)[0], triad_pcs(chord)[2]], 40)
        for step, accent in enumerate(accents):
            vel = min(124, round((base_vel + crescendo * bar) * accent))
            notes += [Note(bar * 4 + step * 0.5, 0.4, p, vel) for p in pitches]
    return notes


def guitar_chorus(chords: list[str]) -> list[Note]:
    """Open ringing four-note chords on 1, 2, 2&, 3&, 4."""
    hits = [(0, 0.9, 118), (1, 0.45, 96), (1.5, 0.9, 104), (2.5, 0.45, 100), (3, 0.9, 108)]
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pcs = triad_pcs(chord)
        pitches = stack(pcs + [pcs[0]], 40)
        for start, length, vel in hits:
            notes += [Note(bar * 4 + start, length, p, vel) for p in pitches]
    return notes


# ----------------------------------------------------------------- keys
def keys_pad(chords: list[str], vel_at, doubled: bool = False) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pitches = stack(triad_pcs(chord), 55)
        if doubled:
            pitches += stack(triad_pcs(chord), 67)
        notes += [Note(bar * 4, 3.9, p, vel_at(bar)) for p in pitches]
    return notes


def keys_bridge(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pcs = triad_pcs(chord)
        pitches = stack(pcs + [pcs[0]], 60)
        for step, idx in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            notes.append(Note(bar * 4 + step * 0.5, 0.95, pitches[idx], 62 if step == 0 else 54))
    return notes


def build() -> None:
    sections = {
        "intro": {
            "bars": 8, "energy": 2, "chords": INTRO_CHORDS,
            "notes": {
                "drums": drums_intro(8),
                "bass": bass_intro(INTRO_CHORDS),
                "guitar": guitar_intro(8),
            },
        },
        "verse": {
            "bars": 16, "energy": 3, "chords": VERSE_CHORDS,
            "notes": {
                "drums": drums_verse(16),
                "bass": bass_drive(VERSE_CHORDS, "verse"),
                "guitar": guitar_chugs(VERSE_CHORDS, 84),
            },
        },
        "prechorus": {
            "bars": 8, "energy": 4, "chords": PRECHORUS_CHORDS,
            "notes": {
                "drums": drums_prechorus(8),
                "bass": bass_drive(PRECHORUS_CHORDS, "prechorus"),
                "guitar": guitar_chugs(PRECHORUS_CHORDS, 90, crescendo=3),
                "keys": keys_pad(PRECHORUS_CHORDS, lambda bar: 60 + bar * 3),
            },
        },
        "chorus": {
            "bars": 16, "energy": 5, "chords": CHORUS_CHORDS,
            "notes": {
                "drums": drums_chorus(16),
                "bass": bass_drive(CHORUS_CHORDS, "chorus"),
                "guitar": guitar_chorus(CHORUS_CHORDS),
                "keys": keys_pad(CHORUS_CHORDS, lambda bar: 76, doubled=True),
            },
        },
        "bridge": {
            "bars": 8, "energy": 3, "chords": BRIDGE_CHORDS,
            "notes": {
                "drums": drums_bridge(8),
                "bass": bass_bridge(BRIDGE_CHORDS),
                "keys": keys_bridge(BRIDGE_CHORDS),
            },
        },
    }
    meta = {
        "title": "Driving Rock",
        "reference_lane": "lane of Even Flow by Pearl Jam",
        "style_tags": ["rock", "90s", "driving", "mid-tempo"],
        "bpm": 112,
        "time_sig": [4, 4],
        "key": "E",
        "mode": "minor",
        "feel": {
            "swing": 0.0,
            "push_pull_ms": {"drums": 0, "bass": -4, "guitar": -2},
        },
        "structure": [
            "intro", "verse", "prechorus", "chorus", "verse",
            "prechorus", "chorus", "bridge", "chorus",
        ],
    }
    path = write_song(SLUG, meta, sections)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
