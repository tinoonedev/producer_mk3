import json

from conftest import BASS_NOTES, TPB, write_midi

from producer.validate import validate_library, validate_song_dir


def test_valid_song_has_no_errors(make_song):
    assert validate_song_dir(make_song()) == []


def test_missing_listed_file_is_reported(make_song):
    song = make_song()
    (song / "verse" / "drums.mid").unlink()
    errors = validate_song_dir(song)
    assert any("verse/drums" in e and "missing" in e for e in errors)


def test_unlisted_midi_is_reported(make_song):
    song = make_song()
    write_midi(song / "verse" / "keys.mid", bars=2, notes=[(0, 1, 60)])
    errors = validate_song_dir(song)
    assert any("verse/keys" in e and "unlisted" in e for e in errors)


def test_tempo_mismatch_reported(make_song):
    song = make_song(bpm=100)
    write_midi(song / "verse" / "bass.mid", bpm=120, bars=2, notes=BASS_NOTES)
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "tempo" in e for e in errors)


def test_time_signature_mismatch_reported(make_song):
    song = make_song()
    write_midi(
        song / "verse" / "bass.mid", time_sig=(3, 4), bars=2, notes=BASS_NOTES,
        length_ticks=2 * 4 * TPB,
    )
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "time signature" in e for e in errors)


def test_wrong_length_reported(make_song):
    song = make_song(bars=2)
    write_midi(
        song / "verse" / "bass.mid", bars=2, notes=BASS_NOTES, length_ticks=7 * TPB
    )
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "length" in e for e in errors)


def test_note_past_section_end_reported(make_song):
    song = make_song(bars=2)  # 8 beats long
    write_midi(song / "verse" / "bass.mid", bars=2, notes=[(0, 1, 40), (7.5, 2, 40)])
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "past end" in e for e in errors)


def test_hanging_note_on_counts_as_past_end(make_song):
    song = make_song(bars=2)
    write_midi(
        song / "verse" / "bass.mid", bars=2, notes=[(0, 1, 40), (6, 1, 40)],
        hang_last_note=True,
    )
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "past end" in e for e in errors)


def test_empty_pattern_reported(make_song):
    song = make_song()
    write_midi(song / "verse" / "bass.mid", bars=2, notes=[])
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "no notes" in e for e in errors)


def test_out_of_range_bass_note_reported(make_song):
    song = make_song(notes={"bass": [(0, 1, 20)]})
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "range" in e for e in errors)


def test_drum_note_not_in_map_reported(make_song):
    song = make_song(notes={"drums": [(0, 0.5, 36), (1, 0.5, 60)]})
    errors = validate_song_dir(song)
    assert any("verse/drums" in e and "range" in e for e in errors)


def _record_extended(song, *sections):
    path = song / "song.json"
    data = json.loads(path.read_text())
    data.setdefault("sheet", {})["drum_patterns"] = {
        name: {"groove": "x", "fill": None, "variant": 0, "extended": True} for name in sections
    }
    path.write_text(json.dumps(data))


def test_drums_accept_the_whole_pad_range(make_song):
    song = make_song(notes={"drums": [(0, 0.5, 36), (1, 0.5, 37), (2, 0.5, 43), (3, 0.5, 51)]})
    assert validate_song_dir(song) == []


def test_drum_note_outside_the_pad_range_is_rejected_without_a_record(make_song):
    song = make_song(notes={"drums": [(0, 0.5, 36), (1, 0.5, 60)]})
    errors = validate_song_dir(song)
    assert any("verse/drums" in e and "out of range" in e for e in errors)


def test_extended_record_allows_notes_outside_the_pad_range(make_song):
    song = make_song(notes={"drums": [(0, 0.5, 36), (1, 0.5, 60)]})
    _record_extended(song, "verse")
    assert validate_song_dir(song) == []


def test_extended_record_only_covers_its_own_section(make_song):
    song = make_song(notes={"drums": [(0, 0.5, 36), (1, 0.5, 60)]})
    path = song / "song.json"
    data = json.loads(path.read_text())
    data["sections"]["chorus"] = dict(data["sections"]["verse"])
    data["structure"] = ["verse", "chorus"]
    path.write_text(json.dumps(data))
    write_midi(song / "chorus" / "drums.mid", bars=2, notes=[(0, 0.5, 36), (1, 0.5, 60)])
    write_midi(song / "chorus" / "bass.mid", bars=2, notes=BASS_NOTES)
    _record_extended(song, "verse")
    errors = validate_song_dir(song)
    assert any("chorus/drums" in e and "out of range" in e for e in errors)
    assert not any("verse/drums" in e for e in errors)


def test_wrong_ticks_per_beat_reported(make_song):
    song = make_song()
    write_midi(song / "verse" / "bass.mid", bars=2, notes=BASS_NOTES, tpb=96)
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "ticks" in e for e in errors)


def test_validate_library_collects_per_folder(make_song, tmp_path):
    make_song("good")
    broken = make_song("broken")
    (broken / "verse" / "bass.mid").unlink()
    (tmp_path / "library" / "not-a-song").mkdir()
    result = validate_library(tmp_path / "library")
    assert result["good"] == []
    assert any("missing" in e for e in result["broken"])
    assert any("song.json" in e for e in result["not-a-song"])


def test_overlapping_same_pitch_notes_reported(make_song):
    song = make_song(notes={"bass": [(0, 2, 40), (1, 2, 40)]})  # second hit retriggers a ringing note
    errors = validate_song_dir(song)
    assert any("verse/bass" in e and "overlap" in e for e in errors)


def test_touching_same_pitch_notes_are_fine(make_song):
    song = make_song(notes={"bass": [(0, 1, 40), (1, 1, 40)]})  # off and next on share a tick
    assert validate_song_dir(song) == []
