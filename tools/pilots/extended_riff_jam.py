"""Pilot 4: dark, dense, driving alt-rock riff jam (lane of Soundgarden, `sg-extended-riff-jam`).

An analogue, not a transcription: tempo, structure, bar counts and the energy
curve follow the lane's form; every note and chord below is original. The jam is
split into four 8-bar blocks (energy 3, 4, 4, 5) and each block changes one thing.
No keys yet: the lane lists keys in the jam only, and Alvaro asked to leave them
out for now. The MIDI is on the grid with authored velocities; the `feel`
offsets live in song.json for the engine to apply later.

Run from the repo root: python tools/pilots/extended_riff_jam.py
"""

from __future__ import annotations

from _common import Note, bass_pitch, hit, snare_roll, stack, triad_pcs, write_song

from producer.authoring import HAT, KICK, RIDE, SNARE
from producer.theory import chord_bass_pc

SLUG = "sg-extended-riff-jam"

R = ["Em", "Em", "C", "Bm"]  # the riff's four bars
INTRO_CHORDS = ["Em", "Em", "Em", "Em", "C", "C", "Bm", "Bm"]
VERSE_CHORDS = R + R + ["Em", "Em", "Am", "Bm"] + R
CHORUS_CHORDS = ["C", "D", "Em", "Em", "C", "D", "Bm", "Bm"]
JAM1_CHORDS = R + ["Em", "Em", "C", "D"]
JAM2_CHORDS = R + R
JAM3_CHORDS = ["Em", "C", "Em", "Bm", "Em", "C", "Am", "Bm"]
JAM4_CHORDS = R + ["Em", "C", "D", "Bm"]
VERSE2_CHORDS = R + ["Em", "Em", "Am", "Bm"]
FINAL_CHORDS = CHORUS_CHORDS + ["Am", "C", "D", "Em", "C", "D", "Em", "Em"]
OUTRO_CHORDS = R + ["Em", "Em", "Em", "Em"]

# The riff: one bar of E minor, low on the guitar (beat, pitch, length).
RIFF = [(0, 40, 0.4), (0.5, 40, 0.2), (0.75, 43, 0.2), (1.5, 40, 0.4), (2, 47, 0.4), (2.5, 45, 0.4), (3, 43, 0.4), (3.5, 40, 0.4)]
VERSE_KICKS = (0, 1.5, 2, 3.5)
DRIVE_KICKS = (0, 1.5, 2.5, 3.5)


# ---------------------------------------------------------------- drums
def drums(
    bars: int,
    kicks=VERSE_KICKS,
    cymbal=HAT,
    steps: int = 8,
    kick_vel: int = 100,
    snare_vel: int = 106,
    crash_at: tuple[int, ...] = (),
    roll_every: int = 8,
    enter_bar: int = 0,
    stop_last: bool = False,
    quarter_only: bool = False,
    ghosts: tuple[float, ...] = (),
) -> list[Note]:
    """One kit groove: kick on `kicks`, snare on 2 and 4, a cymbal on every step.

    `enter_bar` leaves the first bars empty (drums enter late). A snare roll marks
    the last bar of each `roll_every` bars. `stop_last` ends on one kick and a long ride accent.
    """
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        if bar < enter_bar:
            continue
        if stop_last and bar == bars - 1:
            notes += [hit(o, KICK, 112), hit(o, RIDE, 118, 3.5)]
            continue
        if quarter_only:
            notes += [hit(o, KICK, kick_vel), hit(o + 2, KICK, kick_vel - 6)]
            notes += [hit(o + b, cymbal, 78 if b % 2 == 0 else 60) for b in range(4)]
            continue
        notes += [hit(o + k, KICK, kick_vel) for k in kicks]
        span = 4 / steps
        accent = bar in crash_at  # a section or phrase start: the first cymbal hit is an accent
        notes += [
            hit(o + i * span, cymbal, 118 if accent and i == 0 else (90 if i % 2 == 0 else 66), span)
            for i in range(steps)
        ]
        notes.append(hit(o + 1, SNARE, snare_vel))
        if roll_every and bar % roll_every == roll_every - 1:
            notes += snare_roll(o, (72, 84, 96, 108))
        else:
            notes.append(hit(o + 3, SNARE, snare_vel))
            notes += [hit(o + g, SNARE, 38) for g in ghosts]  # ghost snares, quiet, not under a roll
        if accent and cymbal != RIDE:
            notes.append(hit(o, RIDE, 114, 1.0))  # no crash: a ride accent on the downbeat
    return notes


# ----------------------------------------------------------------- bass
def bass_kick(chords: list[str], kicks=VERSE_KICKS, vel: int = 100) -> list[Note]:
    """Root on every kick; the last one anticipates the next chord."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        o = bar * 4
        root = bass_pitch(chord_bass_pc(chord))
        upcoming = bass_pitch(chord_bass_pc(chords[(bar + 1) % len(chords)]))
        for i, k in enumerate(kicks):
            last = i == len(kicks) - 1
            gap = (kicks[i + 1] if not last else 4) - k  # end before the next hit on the same pitch
            length = min(0.4 if last or i == 1 else 1.4, gap - 0.1)
            notes.append(Note(o + k, length, upcoming if last else root, vel - 6 * (i % 2)))
    return notes


def bass_eighths(chords: list[str], vel: int = 104, octave: bool = False) -> list[Note]:
    """A steady eighth-note pulse on the root; the last eighth anticipates the next chord."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        o = bar * 4
        root = bass_pitch(chord_bass_pc(chord))
        upcoming = bass_pitch(chord_bass_pc(chords[(bar + 1) % len(chords)]))
        for step in range(8):
            pitch = upcoming if step == 7 else (root + 12 if octave and step in (3, 6) else root)
            accent = 0 if step == 0 else (6 if step % 2 == 0 else 14)
            notes.append(Note(o + step * 0.5, 0.45, pitch, vel - accent))
    return notes


def bass_long(chords: list[str], vel: int = 92) -> list[Note]:
    """Two held roots a bar."""
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        root = bass_pitch(chord_bass_pc(chord))
        notes += [Note(bar * 4, 1.9, root, vel), Note(bar * 4 + 2, 1.9, root, vel - 6)]
    return notes


def bass_stop(chords: list[str]) -> list[Note]:
    """Kick-locked roots, then one held root on the last bar."""
    notes = bass_kick(chords[:-1])
    notes.append(Note((len(chords) - 1) * 4, 3.5, bass_pitch(chord_bass_pc(chords[-1])), 110))
    return notes


# --------------------------------------------------------------- guitar
def riff_bars(bars: int, vel: int = 96, stop_last: bool = False) -> list[Note]:
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        if stop_last and bar == bars - 1:
            notes.append(Note(o, 3.5, 40, 112))
            continue
        for beat, pitch, length in RIFF:
            notes.append(Note(o + beat, length, pitch, vel if beat == 0 else vel - 14))
    return notes


def riff_pieces(bars: int, vel: int = 90) -> list[Note]:
    """The riff in halves: the first half on bars 1 and 3 of each four, the second on bars 2 and 4."""
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        for beat, pitch, length in RIFF:
            if (beat < 2) == (bar % 2 == 0):
                notes.append(Note(o + beat, length, pitch, vel if beat in (0, 2) else vel - 14))
    return notes


def riff_dyads(bars: int, vel: int = 100, octave: bool = False) -> list[Note]:
    """The riff in fifths: every riff note with the fifth above it (and the octave, if asked)."""
    notes: list[Note] = []
    for bar in range(bars):
        o = bar * 4
        for beat, pitch, length in RIFF:
            v = vel if beat == 0 else vel - 12
            notes += [Note(o + beat, length, pitch, v), Note(o + beat, length, pitch + 7, v - 4)]
            if octave:
                notes.append(Note(o + beat, length, pitch + 12, v - 8))
    return notes


def guitar_open(chords: list[str], base: int = 108, wide: bool = False) -> list[Note]:
    """Open ringing chords on 1, 2, 2&, 3&, 4, above the bass's range; `wide` adds the root two octaves up."""
    hits = [(0, 0.9, base + 8), (1, 0.45, base - 12), (1.5, 0.9, base - 4), (2.5, 0.45, base - 8), (3, 0.9, base)]
    notes: list[Note] = []
    for bar, chord in enumerate(chords):
        pcs = triad_pcs(chord)
        pitches = stack(pcs + [pcs[0]], 52)
        if wide:
            pitches.append(pitches[0] + 24)
        for start, length, vel in hits:
            notes += [Note(bar * 4 + start, length, p, min(124, vel)) for p in pitches]
    return notes


def build() -> None:
    sections = {
        "intro": {
            "bars": 8, "energy": 3, "chords": INTRO_CHORDS,
            "notes": {
                "drums": drums(8, enter_bar=2, quarter_only=True),
                "bass": bass_long(INTRO_CHORDS),
                "guitar": riff_bars(8),
            },
        },
        "verse": {
            "bars": 16, "energy": 3, "chords": VERSE_CHORDS,
            "notes": {
                "drums": drums(16),
                "bass": bass_kick(VERSE_CHORDS),
                "guitar": riff_pieces(16),
            },
        },
        "chorus": {
            "bars": 8, "energy": 4, "chords": CHORUS_CHORDS,
            "notes": {
                "drums": drums(8, kicks=DRIVE_KICKS, cymbal=RIDE, kick_vel=108, snare_vel=118, crash_at=(0,), ghosts=(0.75, 2.75)),
                "bass": bass_kick(CHORUS_CHORDS, DRIVE_KICKS, vel=108),
                "guitar": guitar_open(CHORUS_CHORDS),
            },
        },
        "jam-1": {
            "bars": 8, "energy": 3, "chords": JAM1_CHORDS,
            "notes": {
                "drums": drums(8, roll_every=0),
                "bass": bass_kick(JAM1_CHORDS),
                "guitar": riff_bars(8),
            },
        },
        "jam-2": {
            "bars": 8, "energy": 4, "chords": JAM2_CHORDS,
            "notes": {
                "drums": drums(8, roll_every=0, kick_vel=104, ghosts=(0.75, 2.75)),
                "bass": bass_eighths(JAM2_CHORDS),
                "guitar": riff_bars(8, vel=102),
            },
        },
        "jam-3": {
            "bars": 8, "energy": 4, "chords": JAM3_CHORDS,
            "notes": {
                "drums": drums(8, cymbal=RIDE, roll_every=0, kick_vel=106, ghosts=(0.75, 2.75)),
                "bass": bass_eighths(JAM3_CHORDS),
                "guitar": riff_dyads(8),
            },
        },
        "jam-4": {
            "bars": 8, "energy": 5, "chords": JAM4_CHORDS,
            "notes": {
                "drums": drums(8, steps=16, kick_vel=110, snare_vel=120, ghosts=(0.75, 2.75)),  # jam-3's groove, hats to sixteenths, louder
                "bass": bass_eighths(JAM4_CHORDS, vel=112),
                "guitar": riff_dyads(8, vel=120, octave=True),
            },
        },
        "verse2": {
            "bars": 8, "energy": 3, "chords": VERSE2_CHORDS,
            "notes": {
                "drums": drums(8),
                "bass": bass_kick(VERSE2_CHORDS),
                "guitar": riff_pieces(8),
            },
        },
        "chorus-final": {
            "bars": 16, "energy": 5, "chords": FINAL_CHORDS,
            "notes": {
                "drums": drums(16, kicks=DRIVE_KICKS, cymbal=RIDE, kick_vel=114, snare_vel=124, crash_at=(0, 8), ghosts=(0.75, 1.75, 2.75, 3.75)),
                "bass": bass_eighths(FINAL_CHORDS, vel=114),
                "guitar": guitar_open(FINAL_CHORDS, base=116, wide=True),
            },
        },
        "outro": {
            "bars": 8, "energy": 3, "chords": OUTRO_CHORDS,
            "notes": {
                "drums": drums(8, roll_every=0, stop_last=True),
                "bass": bass_stop(OUTRO_CHORDS),
                "guitar": riff_bars(8, stop_last=True),
            },
        },
    }
    meta = {
        "title": "Extended Riff Jam",
        "reference_lane": "lane of Soundgarden",
        "style_tags": ["alt-rock", "heavy-rock", "dark", "driving", "jam", "riff"],
        "bpm": 115,
        "time_sig": [4, 4],
        "key": "E",
        "mode": "minor",
        "feel": {
            "swing": 0.0,
            "push_pull_ms": {"drums": 0, "bass": -3, "guitar": -2},
        },
        "structure": [
            "intro", "verse", "chorus", "jam-1", "jam-2", "jam-3", "jam-4",
            "verse2", "chorus-final", "outro",
        ],
    }
    path = write_song(SLUG, meta, sections)
    print(f"wrote {path}")


if __name__ == "__main__":
    build()
