from conftest import BASS_NOTES, write_midi

from producer import sanity
from producer.cli import main
from producer.theory import (
    fold,
    key_shift,
    third_interval,
    transpose_chord,
    transpose_key,
    triad_pcs,
    uses_flats,
)

# ------------------------------------------------------------------ theory


def test_third_interval():
    assert third_interval("Em") == 3
    assert third_interval("D") == 4
    assert third_interval("F#m7") == 3
    assert third_interval("A/C#") == 4


def test_triad_pcs():
    assert triad_pcs("D") == [2, 6, 9]
    assert triad_pcs("Bm") == [11, 2, 6]
    assert triad_pcs("D/F#") == [2, 6, 9]


def test_fold_into_minus_six_to_five():
    assert fold(7) == -5
    assert fold(-7) == 5
    assert fold(6) == -6
    assert fold(0) == 0


def test_key_shift_takes_the_short_way():
    assert key_shift("D", "F#") == 4
    assert key_shift("E", "Bb") == -6
    assert key_shift("A", "G") == -2


def test_transpose_chord_keeps_quality_and_slash_bass():
    assert transpose_chord("A/C#", 2) == "B/D#"
    assert transpose_chord("Bm", 3, flats=True) == "Dm"
    assert transpose_chord("F#m", 1) == "Gm"
    assert transpose_chord("Em7", -4) == "Cm7"
    assert transpose_chord("Em7", 4) == "G#m7"
    assert transpose_chord("D", 0) == "D"


def test_transpose_key_and_flat_preference():
    assert transpose_key("D", -2) == "C"
    assert transpose_key("E", 6, flats=True) == "Bb"
    assert uses_flats("F", "major")
    assert uses_flats("D", "minor")
    assert not uses_flats("E", "minor")
    assert not uses_flats("D", "major")


# ------------------------------------------------------------------ sanity


def test_good_song_passes_every_check(make_song):
    song = make_song()
    assert sanity.check_song(song) == []
    for fn in (
        sanity.density_follows_energy,
        sanity.bass_on_chord_root,
        sanity.bass_locks_to_kick,
        sanity.pitched_notes_diatonic,
        sanity.sections_are_distinct,
    ):
        assert fn(song) == [], fn.__name__


def test_bad_bass_fails_three_checks_with_messages(make_song):
    song = make_song(notes={"bass": [(0.5, 1, 37)]})  # C#, off the kick, off the chord root
    for fn in (sanity.bass_on_chord_root, sanity.bass_locks_to_kick, sanity.pitched_notes_diatonic):
        messages = fn(song)
        assert messages and all(isinstance(m, str) and m for m in messages), fn.__name__


def test_density_must_rise_with_energy(make_song):
    # verse (energy 2) is denser than chorus (energy 4): the check must say so
    sections = {
        "verse": {"bars": 2, "energy": 2, "chords": ["Em", "Em"], "instruments": ["drums", "bass"]},
        "chorus": {"bars": 2, "energy": 4, "chords": ["Em", "Em"], "instruments": ["bass"]},
    }
    song = make_song(sections=sections, structure=["verse", "chorus"])
    write_midi(song / "chorus" / "bass.mid", bars=2, notes=BASS_NOTES)
    messages = sanity.density_follows_energy(song)
    assert messages and "verse" in messages[0] and "chorus" in messages[0]


def test_variants_of_one_section_are_not_clones(make_song):
    plan = {"bars": 2, "energy": 3, "chords": ["Em", "Em"], "instruments": []}
    song = make_song(
        sections={"verse-a": dict(plan), "verse-b": dict(plan)}, structure=["verse-a", "verse-b"]
    )
    assert sanity.sections_are_distinct(song) == []


def test_identical_differently_named_sections_are_flagged(make_song):
    plan = {"bars": 2, "energy": 3, "chords": ["Em", "Em"], "instruments": []}
    song = make_song(
        sections={"verse": dict(plan), "chorus": dict(plan)}, structure=["verse", "chorus"]
    )
    messages = sanity.sections_are_distinct(song)
    assert messages and "verse" in messages[0] and "chorus" in messages[0]


# --------------------------------------------------------------------- cli


def test_cli_check_ok_and_failure(make_song, capsys):
    good = make_song("good")
    assert main(["check", str(good)]) == 0
    assert "ok" in capsys.readouterr().out
    bad = make_song("bad", notes={"bass": [(0.5, 1, 37)]})
    assert main(["check", str(bad)]) == 1
    assert capsys.readouterr().out.strip() != "ok"
