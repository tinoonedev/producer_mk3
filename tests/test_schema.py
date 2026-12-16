import copy
import json

import pytest

from producer.schema import SongError, load_song
from producer.theory import chord_bass_pc, chord_root_pc, scale_pcs

BASE = {
    "id": "test-song",
    "title": "Test Song",
    "reference_lane": "lane of Nothing",
    "style_tags": ["rock"],
    "bpm": 100,
    "time_sig": [4, 4],
    "key": "D",
    "mode": "major",
    "feel": {"swing": 0.0, "push_pull_ms": {"drums": 5}},
    "sections": {
        "verse": {
            "bars": 2,
            "energy": 2,
            "chords": ["D", "A"],
            "instruments": ["drums", "bass"],
        },
        "chorus": {
            "bars": 4,
            "energy": 4,
            "chords": ["G", "D", "A", "D"],
            "instruments": ["drums", "bass", "keys"],
        },
    },
    "structure": ["verse", "chorus", "verse"],
}


def write_song(tmp_path, mutate=None):
    data = copy.deepcopy(BASE)
    if mutate:
        mutate(data)
    path = tmp_path / "song.json"
    path.write_text(json.dumps(data))
    return path


def test_loads_valid_song(tmp_path):
    song = load_song(write_song(tmp_path))
    assert song.id == "test-song"
    assert song.total_bars == 2 + 4 + 2
    assert song.beats_per_bar == 4
    assert song.sections["chorus"].chords == ("G", "D", "A", "D")


def test_structure_unknown_section_raises(tmp_path):
    path = write_song(tmp_path, lambda d: d["structure"].append("outro"))
    with pytest.raises(SongError, match="outro"):
        load_song(path)


def test_unknown_instrument_raises(tmp_path):
    def mutate(d):
        d["sections"]["verse"]["instruments"] = ["drums", "kazoo"]

    with pytest.raises(SongError, match="kazoo"):
        load_song(write_song(tmp_path, mutate))


def test_chord_count_must_equal_bars(tmp_path):
    def mutate(d):
        d["sections"]["verse"]["chords"] = ["D"]

    with pytest.raises(SongError, match="chords"):
        load_song(write_song(tmp_path, mutate))


@pytest.mark.parametrize("energy", [0, 6])
def test_energy_out_of_range_raises(tmp_path, energy):
    def mutate(d):
        d["sections"]["verse"]["energy"] = energy

    with pytest.raises(SongError, match="energy"):
        load_song(write_song(tmp_path, mutate))


@pytest.mark.parametrize("bpm", [39, 221])
def test_bpm_out_of_range_raises(tmp_path, bpm):
    with pytest.raises(SongError, match="bpm"):
        load_song(write_song(tmp_path, lambda d: d.update(bpm=bpm)))


def test_bad_json_raises_songerror(tmp_path):
    path = tmp_path / "song.json"
    path.write_text("{not json")
    with pytest.raises(SongError):
        load_song(path)


@pytest.mark.parametrize("slug", ["Has Space", "UPPER", "under_score", ""])
def test_slug_with_space_or_uppercase_raises(tmp_path, slug):
    with pytest.raises(SongError, match="id"):
        load_song(write_song(tmp_path, lambda d: d.update(id=slug)))


def test_missing_feel_defaults_to_zero_swing(tmp_path):
    path = write_song(tmp_path, lambda d: d.pop("feel"))
    song = load_song(path)
    assert song.swing == 0.0
    assert song.push_pull_ms == {}


def test_chord_pitch_classes():
    assert chord_root_pc("D") == 2
    assert chord_root_pc("F#m7") == 6
    assert chord_bass_pc("A/C#") == 1
    assert chord_bass_pc("Bm") == 11


def test_scale_pcs_d_major():
    pcs = scale_pcs("D", "major")
    assert len(pcs) == 7
    assert 1 in pcs  # C#
    assert 0 not in pcs  # C natural
