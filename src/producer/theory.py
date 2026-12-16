"""Small music-theory helpers: chord roots and scale pitch classes."""

from __future__ import annotations

_NATURALS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _note_pc(name: str) -> int:
    """Pitch class of a note name such as 'C#', 'Bb' or 'F'."""
    if not name or name[0] not in _NATURALS:
        raise ValueError(f"not a note name: {name!r}")
    pc = _NATURALS[name[0]]
    for ch in name[1:]:
        if ch == "#":
            pc += 1
        elif ch == "b":
            pc -= 1
        else:
            break
    return pc % 12


def _leading_note(text: str) -> str:
    """The note-name prefix of text: a letter plus any accidentals."""
    end = 1
    while end < len(text) and text[end] in "#b":
        end += 1
    return text[:end]


def chord_root_pc(chord: str) -> int:
    """Pitch class of the chord's root ('A/C#' -> A)."""
    return _note_pc(_leading_note(chord.split("/")[0]))


def chord_bass_pc(chord: str) -> int:
    """Pitch class of the chord's bass note; slash chords use the note after '/'."""
    if "/" in chord:
        return _note_pc(_leading_note(chord.split("/", 1)[1]))
    return chord_root_pc(chord)


_MAJOR_STEPS = (0, 2, 4, 5, 7, 9, 11)
_MINOR_STEPS = (0, 2, 3, 5, 7, 8, 10)


def scale_pcs(key: str, mode: str) -> frozenset[int]:
    """Pitch classes of the major or natural-minor scale on key."""
    if mode == "major":
        steps = _MAJOR_STEPS
    elif mode == "minor":
        steps = _MINOR_STEPS
    else:
        raise ValueError(f"mode must be 'major' or 'minor', got {mode!r}")
    tonic = _note_pc(key)
    return frozenset((tonic + s) % 12 for s in steps)
