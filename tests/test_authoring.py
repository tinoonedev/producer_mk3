import mido
from conftest import TPB

from producer.authoring import CRASH, HAT, KICK, RIDE, SNARE, Note, write_pattern
from producer.validate import validate_song_dir


def test_drum_constants_match_abbey_road_keys():
    assert (KICK, SNARE, HAT, RIDE, CRASH) == (36, 38, 42, 51, 49)


def test_write_pattern_round_trips_through_validator(make_song):
    song = make_song(bpm=100, bars=2)
    write_pattern(
        song / "verse" / "bass.mid",
        bpm=100,
        time_sig=(4, 4),
        bars=2,
        notes=[Note(0, 1, 40, 90), Note(4, 2, 43, 80)],
    )
    assert validate_song_dir(song) == []


def test_write_pattern_clips_overlong_note(tmp_path):
    path = tmp_path / "p.mid"
    write_pattern(
        path, bpm=90, time_sig=(4, 4), bars=1, notes=[Note(3, 4, 40, 100)]
    )  # would end at beat 7; the bar is 4 beats
    mid = mido.MidiFile(path)
    assert mid.ticks_per_beat == TPB
    tick = 0
    off_tick = None
    for msg in mid.tracks[0]:
        tick += msg.time
        if msg.type == "note_off":
            off_tick = tick
        if msg.type == "end_of_track":
            end_tick = tick
    assert end_tick == 4 * TPB
    assert off_tick == 4 * TPB
