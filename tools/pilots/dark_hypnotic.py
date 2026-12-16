"""Pilot 3: dark, hypnotic, bass-forward post-punk (lane of She's Lost Control by Joy Division).

An analogue, not a transcription: tempo, repetition, bass-led texture, sparse
keys and structure follow the lane; every note below is original. The bass
repeats one figure and plays a single unexpected note per section. The MIDI is
on the grid with authored velocities; the `feel` offsets live in song.json for
the engine to apply later (positive = behind the beat, negative = ahead).

Run from the repo root: python tools/pilots/dark_hypnotic.py
"""

from __future__ import annotations

from _common import Note, bass_pitch, hit, triad_pcs, write_song

from producer.authoring import HAT, KICK, SNARE
from producer.theory import chord_bass_pc

SLUG = "dark-hypnotic"
INTRO_CHORDS = ["Am"] * 8
VERSE_CHORDS = ["Am", "Am", "F", "G"] * 4
BREAK_CHORDS = ["Am", "Am", "Am", "Am", "F", "F", "G", "G"]
OUTRO_CHORDS = ["Am"] * 8

# The hypnotic figure: (beat, length, semitones above the chord root, velocity).
FIGURE = [
    (0, 0.7, 0, 100),
    (0.75, 0.7, 0, 84),
    (1.5, 0.45, 12, 92),
    (2, 0.7, 0, 96),
    (2.75, 0.7, 7, 80),
    (3.5, 0.45, 0, 88),
]


# ---------------------------------------------------------------- drums
def drums_verse(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + b, KICK, 104 if b == 0 else 92) for b in (0, 1.5, 2, 3.5)]
        notes += [hit(o + i * 0.5, HAT, 70 if i % 2 == 0 else 52) for i in range(8)]
        notes.append(hit(o + 1, SNARE, 100))
        if bar % 8 == 7:
            notes += [hit(o + 3, SNARE, 100), hit(o + 3.75, SNARE, 70)]
        else:
            notes.append(hit(o + 3, SNARE, 100))
    return notes


def drums_break(bars: int) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        notes += [hit(o + 0, KICK, 90), hit(o + 2, KICK, 84)]
        notes += [hit(o + b, HAT, 62 if b % 2 == 0 else 48) for b in range(4)]
    return notes


# ----------------------------------------------------------------- bass
def bass_loop(chords: list[str], fade=None, surprises=None) -> list[Note]:
    """Repeat the figure on each chord's root; `surprises` maps bar -> semitones for the
    last note of that bar (the one unexpected note); `fade(bar)` scales velocity 0..1."""
    surprises = surprises or {}
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        root = bass_pitch(chord_bass_pc(chord))
        scale = fade(bar) if fade else 1.0
        for beat, length, interval, vel in FIGURE:
            if beat == 3.5 and bar in surprises:
                interval, vel, length = surprises[bar], 104, 0.45
            notes.append(Note(bar * 4 + beat, length, root + interval, max(1, round(vel * scale))))
    return notes


def bass_holds(chords: list[str], fade=None) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        scale = fade(bar) if fade else 1.0
        notes.append(Note(bar * 4, 3.9, bass_pitch(chord_bass_pc(chord)), round(90 * scale)))
    return notes


# --------------------------------------------------------------- guitar
def guitar_verse(chords: list[str]) -> list[Note]:
    """Two ringing single notes a bar: the fifth on 1 and the third on 3&."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        root, third, fifth = triad_pcs(chord)
        notes.append(Note(bar * 4, 2.4, bass_pitch(fifth, 64), 64))
        notes.append(Note(bar * 4 + 2.5, 1.4, bass_pitch(third, 64), 52))
    return notes


# ----------------------------------------------------------------- keys
def keys_dyads(chords: list[str], vel_at) -> list[Note]:
    """Root and fifth held for two bars, every other bar."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        if bar % 2:
            continue
        root, _, fifth = triad_pcs(chord)
        for pc in (root, fifth):
            notes.append(Note(bar * 4, 7.8, bass_pitch(pc, 57), vel_at(bar)))
    return notes


def keys_triads(chords: list[str], vel: int) -> list[Note]:
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        notes += [Note(bar * 4, 3.9, bass_pitch(pc, 57), vel) for pc in triad_pcs(chord)]
    return notes


def build() -> None:
    sections = {
        "intro": {
            "bars": 8, "energy": 1, "chords": INTRO_CHORDS,
            "notes": {"bass": bass_loop(INTRO_CHORDS, fade=lambda bar: 0.5 + bar * 0.07)},
        },
        "verse": {
            "bars": 16, "energy": 3, "chords": VERSE_CHORDS,
            "notes": {
                "drums": drums_verse(16),
                "bass": bass_loop(VERSE_CHORDS, surprises={7: 4, 15: 10}),
                "guitar": guitar_verse(VERSE_CHORDS),
                "keys": keys_dyads(VERSE_CHORDS, lambda bar: 48),
            },
        },
        "break": {
            "bars": 8, "energy": 2, "chords": BREAK_CHORDS,
            "notes": {
                "drums": drums_break(8),
                "bass": bass_holds(BREAK_CHORDS),
                "keys": keys_triads(BREAK_CHORDS, 56),
            },
        },
        "outro": {
            "bars": 8, "energy": 1, "chords": OUTRO_CHORDS,
            "notes": {
                "bass": bass_holds(OUTRO_CHORDS, fade=lambda bar: 1.0 - bar * 0.1),
                "keys": keys_dyads(OUTRO_CHORDS, lambda bar: max(30, 50 - bar * 3)),
            },
        },
    }
    meta = {
        "title": "Dark Hypnotic",
        "reference_lane": "lane of She's Lost Control by Joy Division",
        "style_tags": ["post-punk", "dark", "hypnotic", "bass-forward"],
        "bpm": 118,
        "time_sig": [4, 4],
        "key": "A",
        "mode": "minor",
        "feel": {
            "swing": 0.0,
            "push_pull_ms": {"drums": -3, "bass": 2, "keys": 6, "guitar": 8},
        },
        "structure": ["intro", "verse", "break", "verse", "outro"],
    }
    path = write_song(SLUG, meta, sections)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
