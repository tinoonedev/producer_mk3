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


_SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
_FLAT_MAJOR_KEYS = {"F", "Bb", "Eb", "Ab", "Db", "Gb"}
_FLAT_MINOR_KEYS = {"D", "G", "C", "F", "Bb", "Eb"}


def _split_chord(chord: str) -> tuple[str, str, str | None]:
    """(root name, quality, slash-bass name or None)."""
    head, _, bass = chord.partition("/")
    root = _leading_note(head)
    return root, head[len(root):], (_leading_note(bass) if bass else None)


def third_interval(chord: str) -> int:
    """3 for a minor chord, 4 otherwise."""
    quality = _split_chord(chord)[1]
    return 3 if quality.startswith("m") and not quality.startswith("maj") else 4


def triad_pcs(chord: str) -> list[int]:
    """Root, third and fifth pitch classes of a chord (a slash bass is ignored)."""
    root = chord_root_pc(chord)
    return [root, (root + third_interval(chord)) % 12, (root + 7) % 12]


def fold(semitones: int) -> int:
    """The shortest equivalent move, in -6..5 semitones."""
    return (semitones + 6) % 12 - 6


def key_shift(src: str, dst: str) -> int:
    """Semitones to move from key src to key dst the short way (-6..5)."""
    return fold(_note_pc(dst) - _note_pc(src))


def uses_flats(key: str, mode: str) -> bool:
    """Whether chords in this key are conventionally spelled with flats."""
    return key in (_FLAT_MAJOR_KEYS if mode == "major" else _FLAT_MINOR_KEYS)


def transpose_key(key: str, semitones: int, flats: bool = False) -> str:
    names = _FLAT_NAMES if flats else _SHARP_NAMES
    return names[(_note_pc(key) + semitones) % 12]


def transpose_chord(chord: str, semitones: int, flats: bool = False) -> str:
    """Move a chord name, keeping its quality and any slash bass."""
    root, quality, bass = _split_chord(chord)
    out = transpose_key(root, semitones, flats) + quality
    if bass:
        out += "/" + transpose_key(bass, semitones, flats)
    return out
