import json

import pytest
from test_generate import library, start_song, write_all  # noqa: F401  (fixture re-export)

from producer.cli import main
from producer.feel import load_profile
from producer.finalize import finalize_song
from producer.generate import ORDER
from producer.importplan import GROUPS, ImportPlanError, build_plan, write_plan


@pytest.fixture
def built(library, tmp_path):
    song = start_song(library, tmp_path)
    write_all(song, library)
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    return song, out


def song_json(song):
    return json.loads((song / "song.json").read_text())


def test_plan_follows_structure_and_names(built):
    song, out = built
    plan = build_plan(song, out)
    data = song_json(song)
    assert (plan["slug"], plan["bpm"], plan["key"]) == ("demo", data["bpm"], data["key"])
    scenes = []
    for step in plan["steps"]:
        if step["scene"] not in scenes:
            scenes.append(step["scene"])
    assert scenes == list(range(1, len(data["structure"]) + 1))
    for step in plan["steps"]:
        key = data["structure"][step["scene"] - 1]
        assert step["scene_name"] == f"{step['scene']:02d} {key}"
        assert step["pattern_name"] == f"demo-{key}-{step['instrument']}"
        assert step["file"] == step["pattern_name"] + ".mid"
        assert step["group"] == GROUPS[step["instrument"]]
        assert (out / step["file"]).exists()
    order = [(s["scene"], ORDER.index(s["instrument"])) for s in plan["steps"]]
    assert order == sorted(order)


def test_repeated_section_gets_own_scene(built):
    song, out = built
    data = song_json(song)
    data["structure"].append("verse-a")
    (song / "song.json").write_text(json.dumps(data))
    steps = build_plan(song, out)["steps"]
    last = len(data["structure"])
    first = [s for s in steps if s["scene"] == 2]
    again = [s for s in steps if s["scene"] == last]
    assert again and [s["file"] for s in again] == [s["file"] for s in first]
    assert again[0]["scene_name"] == f"{last:02d} verse-a"


def test_absent_instrument_has_no_step(built):
    song, out = built
    intro = [s for s in build_plan(song, out)["steps"] if s["scene"] == 1]
    assert {s["instrument"] for s in intro} == {"keys", "guitar"}  # the ballad intro has no drums or bass


def test_missing_file_raises_naming_it(built):
    song, out = built
    (out / "demo-verse-a-bass.mid").unlink()
    with pytest.raises(ImportPlanError, match="demo-verse-a-bass.mid"):
        build_plan(song, out)


def test_extra_midi_file_raises_naming_it(built):
    song, out = built
    (out / "stray.mid").write_bytes(b"x")
    with pytest.raises(ImportPlanError, match="stray.mid"):
        build_plan(song, out)


def test_every_finalized_midi_appears_in_plan(built):
    song, out = built
    files = {s["file"] for s in build_plan(song, out)["steps"]}
    assert files == {p.name for p in out.glob("*.mid")}


def test_write_plan_refuses_overwrite(built, tmp_path):
    song, out = built
    path = tmp_path / "plan.json"
    plan = build_plan(song, out)
    write_plan(plan, path)
    assert json.loads(path.read_text()) == plan
    first = path.read_text()
    with pytest.raises(FileExistsError):
        write_plan(plan, path)
    assert path.read_text() == first


def test_cli_import_plan(built, capsys):
    song, out = built
    assert main(["import-plan", str(song), "--finalized", str(out)]) == 0
    assert (out / "demo-import-plan.json").exists()
    assert main(["import-plan", str(song), "--finalized", str(out)]) == 1
    assert "already exists" in capsys.readouterr().err
