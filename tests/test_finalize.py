import json
import re

import mido
import pytest
from test_generate import library, start_song, write_all  # noqa: F401  (fixture re-export)

from producer.authoring import read_pattern
from producer.cli import main
from producer.feel import load_profile
from producer.finalize import FinalizeError, finalize_song
from producer.generate import ORDER, write_instrument
from producer.sanity import check_song


@pytest.fixture
def song(library, tmp_path):
    folder = start_song(library, tmp_path)
    write_all(folder, library)
    assert check_song(folder) == []
    return folder


def song_json(folder):
    return json.loads((folder / "song.json").read_text())


def expected_stems(folder):
    data = song_json(folder)
    return [
        f"{data['id']}-{key}-{inst}"
        for key in dict.fromkeys(data["structure"])
        for inst in ORDER
        if inst in data["sections"][key]["instruments"]
    ]


def test_finalize_writes_named_files_sheet_and_setup(song, tmp_path):
    out = tmp_path / "out"
    files = finalize_song(song, out, load_profile())
    stems = expected_stems(song)
    assert [f.stem for f in files] == stems
    assert all(f.parent == out and f.suffix == ".mid" and f.exists() for f in files)
    assert (out / "demo-song-sheet.json").read_text() == (song / "song.json").read_text()
    assert (out / "demo-setup.md").exists()
    assert sorted(p.name for p in out.iterdir()) == sorted(
        [f"{s}.mid" for s in stems] + ["demo-song-sheet.json", "demo-setup.md"]
    )


def test_finalized_files_have_exact_section_length_and_tempo(song, tmp_path):
    data = song_json(song)
    for path in finalize_song(song, tmp_path / "out", load_profile()):
        key = next(k for k in data["sections"] if f"-{k}-" in path.stem)
        mid = mido.MidiFile(path)
        assert mid.ticks_per_beat == 480
        end = data["sections"][key]["bars"] * 4 * 480
        tick = 0
        tempo = None
        for msg in mid.tracks[0]:
            tick += msg.time
            if msg.type == "set_tempo":
                tempo = round(mido.tempo2bpm(msg.tempo))
            if msg.type == "note_on":
                assert 0 <= tick < end
            if msg.type == "note_off":
                assert 0 <= tick <= end
        assert tick == end
        assert tempo == data["bpm"]


def test_finalize_onto_existing_refuses_and_writes_nothing(song, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    clash = out / f"{expected_stems(song)[2]}.mid"
    clash.write_bytes(b"keep me")
    with pytest.raises(FinalizeError, match=clash.name):
        finalize_song(song, out, load_profile())
    assert [p.name for p in out.iterdir()] == [clash.name]
    assert clash.read_bytes() == b"keep me"


def test_finalize_refuses_invalid_song(song, tmp_path):
    (song / "verse-a" / "drums.mid").unlink()
    out = tmp_path / "out"
    with pytest.raises(FinalizeError, match="drums"):
        finalize_song(song, out, load_profile())
    assert not out.exists() or not list(out.iterdir())


def scene_rows(out):
    rows = []
    for line in (out / "demo-setup.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0].isdigit():
            rows.append(cells)
    return rows


def test_scene_order_follows_structure_and_names_match_files(song, tmp_path):
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    data = song_json(song)
    rows = scene_rows(out)
    assert [r[0] for r in rows] == [str(i + 1) for i in range(len(data["structure"]))]
    assert [r[1] for r in rows] == data["structure"]
    for row in rows:
        section = data["sections"][row[1]]
        assert row[2] == str(section["bars"]) and row[3] == str(section["energy"])
        for name in row[4:]:
            if name != "-":
                assert (out / f"{name}.mid").exists()
        assert [n for n in row[4:] if n != "-"] == [
            f"demo-{row[1]}-{i}" for i in ORDER if i in section["instruments"]
        ]


def test_unwritten_and_absent_instruments_marked_in_setup(library, tmp_path):
    folder = start_song(library, tmp_path)
    write_instrument(folder, "drums", library)
    out = tmp_path / "out"
    finalize_song(folder, out, load_profile())
    rows = {r[1]: r for r in scene_rows(out)}
    intro = rows["intro-a"]  # the ballad intro has no drums
    assert intro[4] == "-"
    assert intro[5] == "not written yet"
    assert rows["verse-a"][4] == "demo-verse-a-drums"
    text = (out / "demo-setup.md").read_text()
    assert "Abbey Road 70s Drummer" in text and "Prime Bass" in text and "Hypha" in text
    assert "not yet verified" in text.lower()


def test_bass_stays_locked_to_kick_after_humanize(song, tmp_path):
    out = tmp_path / "out"
    finalize_song(song, out, load_profile())
    data = song_json(song)
    checked = 0
    for key, section in data["sections"].items():
        if not {"drums", "bass"} <= set(section["instruments"]):
            continue
        before_kicks = [n.start for n in read_pattern(song / key / "drums.mid") if n.pitch == 36]
        after_kicks = [n.start for n in read_pattern(out / f"demo-{key}-drums.mid") if n.pitch == 36]
        after_bass = read_pattern(out / f"demo-{key}-bass.mid")
        for note in read_pattern(song / key / "bass.mid"):
            near = [k for k in before_kicks if abs(k - note.start) <= 0.25]
            if not near:
                continue
            k = min(near, key=lambda k: abs(k - note.start))
            k_after = min(after_kicks, key=lambda a: abs(a - k))
            b_after = min(
                (n for n in after_bass if n.pitch == note.pitch), key=lambda n: abs(n.start - note.start)
            )
            assert abs((b_after.start - k_after) - (note.start - k)) < 0.01
            checked += 1
    assert checked > 20


def test_looseness_zero_equals_grid_plus_push(song, tmp_path):
    out = tmp_path / "out"
    finalize_song(song, out, load_profile(), looseness=0)
    data = song_json(song)
    push = data["feel"]["push_pull_ms"].get("drums", 0) * data["bpm"] / 60000
    for key, section in data["sections"].items():
        if "drums" not in section["instruments"]:
            continue
        before = read_pattern(song / key / "drums.mid")
        after = read_pattern(out / f"demo-{key}-drums.mid")
        assert len(before) == len(after)
        for b, a in zip(before, after):
            assert a.start == pytest.approx(max(0, b.start + push), abs=1e-3)  # 1/480 beat rounding
            assert a.velocity == b.velocity


def test_cli_finalize(song, tmp_path, capsys):
    out = tmp_path / "out"
    assert main(["finalize", str(song), "--out", str(out)]) == 0
    assert (out / "demo-setup.md").exists()
    assert str(out) in capsys.readouterr().out
    assert main(["finalize", str(song), "--out", str(out)]) == 1
    assert "already exist" in capsys.readouterr().err
    assert re.search(r"demo-verse-a-drums\.mid", "\n".join(p.name for p in out.iterdir()))
