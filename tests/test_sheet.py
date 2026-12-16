import json

import pytest

from producer.catalog import load_catalog, propose
from producer.cli import main
from producer.schema import load_song
from producer.sheet import new_song
from producer.validate import validate_song_dir

VERSE = {
    "bars": 4,
    "energy": 2,
    "chords": ["D", "Bm", "G", "A"],
    "instruments": ["drums", "bass"],
}


@pytest.fixture
def library(make_song):
    song = make_song(
        "ballad", bpm=80, key="D", mode="major",
        style_tags=["ballad", "90s"],
        reference_lane="lane of Black by Pearl Jam",
        feel={"swing": 0.0, "push_pull_ms": {"drums": 10, "bass": 6}},
        sections={"verse": dict(VERSE)},
        structure=["verse", "verse"],
    )
    return song.parent


def make_proposal(library, **kwargs):
    return propose(load_catalog(library), ["ballad"], **kwargs)


def read_json(folder):
    return json.loads((folder / "song.json").read_text())


def test_new_song_loads_validates_and_has_variant_sections(library, tmp_path):
    folder = new_song(make_proposal(library), tmp_path / "songs", "my-song", seed=7)
    song = load_song(folder / "song.json")
    assert song.id == "my-song"
    assert list(song.sections) == ["verse-a", "verse-b"]
    assert song.structure == ("verse-a", "verse-b")
    assert song.bpm == 80 and song.key == "D" and song.mode == "major"
    assert all(s.instruments == () for s in song.sections.values())
    assert validate_song_dir(folder) == []


def test_chords_transposed_to_target_key(library, tmp_path):
    folder = new_song(make_proposal(library, key="F#"), tmp_path / "songs", "sharp")
    assert load_song(folder / "song.json").sections["verse-a"].chords == ("F#", "D#m", "B", "C#")


def test_flat_keys_use_flat_names(library, tmp_path):
    folder = new_song(make_proposal(library, key="Bb"), tmp_path / "songs", "flat")
    assert load_song(folder / "song.json").sections["verse-b"].chords == ("Bb", "Gm", "Eb", "F")


def test_custom_chords_override_and_are_validated(library, tmp_path):
    proposal = make_proposal(library, key="F#")
    custom = ["F#", "C#", "B", "C#"]
    folder = new_song(proposal, tmp_path / "songs", "custom", chords={"verse": custom})
    song = load_song(folder / "song.json")
    assert song.sections["verse-a"].chords == tuple(custom)
    assert song.sections["verse-b"].chords == tuple(custom)
    with pytest.raises(ValueError, match="chorus"):
        new_song(proposal, tmp_path / "songs", "bad-name", chords={"chorus": custom})
    with pytest.raises(ValueError, match="verse"):
        new_song(proposal, tmp_path / "songs", "bad-count", chords={"verse": ["F#"]})
    assert not (tmp_path / "songs" / "bad-name").exists()


def test_refuses_existing_folder_and_bad_slug(library, tmp_path):
    proposal = make_proposal(library)
    new_song(proposal, tmp_path / "songs", "taken")
    with pytest.raises(FileExistsError):
        new_song(proposal, tmp_path / "songs", "taken")
    for slug in ("Bad Slug", "../escape", ""):
        with pytest.raises(ValueError, match="slug"):
            new_song(proposal, tmp_path / "songs", slug)


def test_sheet_metadata_and_copied_fields(library, tmp_path):
    folder = new_song(make_proposal(library, key="F#"), tmp_path / "songs", "meta", seed=7)
    data = read_json(folder)
    assert data["sheet"] == {
        "reference": "ballad",
        "seed": 7,
        "shift": 4,
        "sections": {"verse-a": "verse", "verse-b": "verse"},
        "written": [],
        "takes": {},
    }
    assert data["feel"] == {"swing": 0.0, "push_pull_ms": {"drums": 10, "bass": 6}}
    assert data["reference_lane"] == "lane of Black by Pearl Jam"
    assert data["title"] == "Meta"


def test_cli_new_creates_song(library, tmp_path, capsys):
    code = main([
        "new", "my-song", "--style", "ballad", "--key", "F#", "--seed", "3",
        "--songs-dir", str(tmp_path / "songs"), "--library", str(library),
    ])
    assert code == 0
    assert (tmp_path / "songs" / "my-song" / "song.json").is_file()
    assert "my-song" in capsys.readouterr().out
    code = main([
        "new", "my-song", "--style", "ballad",
        "--songs-dir", str(tmp_path / "songs"), "--library", str(library),
    ])
    assert code == 1
