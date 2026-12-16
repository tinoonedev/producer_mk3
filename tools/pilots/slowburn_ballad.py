"""Pilot 1: slow-burn 90s alt-rock ballad (lane of Black by Pearl Jam).

An analogue, not a transcription: tempo, behind-the-beat feel, structure and
density curve follow the lane; every note below is original. The MIDI is on the
grid with authored velocities; the `feel` offsets live in song.json for the
engine to apply later.

Run from the repo root: python tools/pilots/slowburn_ballad.py
"""

from __future__ import annotations

from _common import Note, bass_pitch, stack, triad_pcs, write_song

from producer.authoring import CRASH, HAT, KICK, RIDE, SNARE
from producer.theory import chord_bass_pc

SLUG = "slowburn-ballad"
VERSE_LOOP = ["D", "Bm", "G", "A"]
CHORUS_CHORDS = ["G", "D/F#", "Em", "A"] * 3 + ["G", "A", "Bm", "A"]
BRIDGE_CHORDS = ["Bm", "A", "G", "D", "Bm", "A", "G", "A"]
INTRO_CHORDS = ["D", "D", "Bm", "A"]
OUTRO_CHORDS = ["D", "D/F#", "G", "D", "D", "G", "D", "D"]
VERSE_CHORDS = VERSE_LOOP * 4


def hit(start: float, pitch: int, vel: int, length: float = 0.25) -> Note:
    return Note(start, length, pitch, vel)


def snare_roll(origin: float, velocities=(60, 70, 80, 92)) -> list[Note]:
    """Four sixteenth snares on the last beat of a bar."""
    return [hit(origin + 3 + i * 0.25, SNARE, v) for i, v in enumerate(velocities)]


# ---------------------------------------------------------------- drums
def drums_verse(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 82), hit(o + 2.5, KICK, 70)]
        if bar % 4 == 3:
            notes.append(hit(o + 3.5, KICK, 60))
        notes += [hit(o + b, HAT, v) for b, v in zip(range(4), (60, 48, 56, 48))]
        notes.append(hit(o + 1, SNARE, 72))
        if bar % 8 == 7:
            notes += snare_roll(o)
        else:
            notes.append(hit(o + 3, SNARE, 76))
    return notes


def drums_chorus(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 105), hit(o + 1.5, KICK, 95), hit(o + 2, KICK, 100)]
        notes += [hit(o + i * 0.5, HAT, 85 if i % 2 == 0 else 62) for i in range(8)]
        notes.append(hit(o + 1, SNARE, 108))
        if bar == bars - 1:
            notes += snare_roll(o, (70, 82, 94, 106))
        else:
            notes.append(hit(o + 3, SNARE, 108))
        if bar % 8 == 0:
            notes.append(hit(o, CRASH, 100 if bar == 0 else 88, 1.0))
    return notes


def drums_bridge(bars: int) -> list[Note]:
    notes: list[Note] = [hit(0, CRASH, 95, 1.0)]
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 88), hit(o + 2, KICK, 80), hit(o + 3.5, KICK, 70)]
        notes += [hit(o + i * 0.5, RIDE, 70 if i % 2 == 0 else 55) for i in range(8)]
        notes.append(hit(o + 1, SNARE, 85))
        if bar == bars - 1:
            notes += snare_roll(o)
        else:
            notes.append(hit(o + 3, SNARE, 85))
    return notes


# ----------------------------------------------------------------- bass
def bass_for(chords: list[str], shape: str) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        o = bar * 4
        root = bass_pitch(chord_bass_pc(chord))
        fifth = root + 7
        if shape == "verse":
            notes += [Note(o, 2.25, root, 88), Note(o + 2.5, 0.9, root, 78)]
            if bar % 4 == 3:
                notes.append(Note(o + 3.5, 0.5, fifth, 70))
        elif shape == "chorus":
            notes += [
                Note(o, 1.4, root, 100),
                Note(o + 1.5, 0.4, root, 90),
                Note(o + 2, 1.4, fifth, 94),
                Note(o + 3.5, 0.4, root + 12, 85),
            ]
        else:  # bridge
            notes += [
                Note(o, 1.9, root, 95),
                Note(o + 2, 1.4, root, 90),
                Note(o + 3.5, 0.4, fifth, 80),
            ]
    return notes


# --------------------------------------------------------------- guitar
def guitar_intro(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pitches = stack(triad_pcs(chord), 50)
        for beat, idx in enumerate((0, 1, 2, 1)):
            notes.append(Note(bar * 4 + beat, 1.9, pitches[idx], 56 + (4 if beat == 0 else 0)))
    return notes


def guitar_verse(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pcs = triad_pcs(chord)
        pitches = stack(pcs + [pcs[0]], 50)
        for step, idx in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            vel = 70 if step == 0 else 60 if step % 2 == 0 else 54
            notes.append(Note(bar * 4 + step * 0.5, 1.2, pitches[idx], vel))
    return notes


def guitar_chorus(chords: list[str]) -> list[Note]:
    hits = [(0, 1.4, 100), (1.5, 0.9, 86), (2.5, 0.9, 92), (3.5, 0.45, 80)]
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pitches = stack(triad_pcs(chord), 48)
        for start, length, vel in hits:
            notes += [Note(bar * 4 + start, length, p, vel) for p in pitches]
    return notes


# ----------------------------------------------------------------- keys
def keys_pad(chords: list[str], vel_at) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        notes += [Note(bar * 4, 3.9, p, vel_at(bar)) for p in stack(triad_pcs(chord), 57)]
    return notes


def keys_bridge(chords: list[str]) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pcs = triad_pcs(chord)
        pitches = stack(pcs + [pcs[0]], 57)
        for step, idx in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            notes.append(Note(bar * 4 + step * 0.5, 0.95, pitches[idx], 60 if step == 0 else 52))
    return notes


def build() -> None:
    sections = {
        "intro": {
            "bars": 4, "energy": 1, "chords": INTRO_CHORDS,
            "notes": {
                "keys": keys_pad(INTRO_CHORDS, lambda bar: 58),
                "guitar": guitar_intro(INTRO_CHORDS),
            },
        },
        "verse": {
            "bars": 16, "energy": 2, "chords": VERSE_CHORDS,
            "notes": {
                "drums": drums_verse(16),
                "bass": bass_for(VERSE_CHORDS, "verse"),
                "guitar": guitar_verse(VERSE_CHORDS),
            },
        },
        "chorus": {
            "bars": 16, "energy": 4, "chords": CHORUS_CHORDS,
            "notes": {
                "drums": drums_chorus(16),
                "bass": bass_for(CHORUS_CHORDS, "chorus"),
                "guitar": guitar_chorus(CHORUS_CHORDS),
                "keys": keys_pad(CHORUS_CHORDS, lambda bar: 70),
            },
        },
        "bridge": {
            "bars": 8, "energy": 3, "chords": BRIDGE_CHORDS,
            "notes": {
                "drums": drums_bridge(8),
                "bass": bass_for(BRIDGE_CHORDS, "bridge"),
                "keys": keys_bridge(BRIDGE_CHORDS),
            },
        },
        "outro": {
            "bars": 8, "energy": 1, "chords": OUTRO_CHORDS,
            "notes": {"keys": keys_pad(OUTRO_CHORDS, lambda bar: max(34, 66 - bar * 4))},
        },
    }
    meta = {
        "title": "Slow-Burn Ballad",
        "reference_lane": "lane of Black by Pearl Jam",
        "style_tags": ["alt-rock", "90s", "ballad", "slow-burn"],
        "bpm": 80,
        "time_sig": [4, 4],
        "key": "D",
        "mode": "major",
        "feel": {
            "swing": 0.0,
            "push_pull_ms": {"drums": 10, "bass": 6, "keys": 4, "guitar": 2},
        },
        "structure": ["intro", "verse", "chorus", "verse", "chorus", "bridge", "chorus", "outro"],
    }
    path = write_song(SLUG, meta, sections)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
