import pytest

from producer.cli import main
from producer.export import export_song


def test_export_names_files_slug_section_instrument(make_song, tmp_path):
    song = make_song("good")
    out = tmp_path / "out"
    written = export_song(song, out)
    assert {p.name for p in written} == {"good-verse-drums.mid", "good-verse-bass.mid"}
    assert all(p.is_file() for p in written)


def test_export_refuses_to_overwrite_and_writes_nothing(make_song, tmp_path):
    song = make_song("good")
    out = tmp_path / "out"
    out.mkdir()
    existing = out / "good-verse-bass.mid"
    existing.write_bytes(b"keep me")
    with pytest.raises(FileExistsError):
        export_song(song, out)
    assert existing.read_bytes() == b"keep me"
    assert not (out / "good-verse-drums.mid").exists()


def test_cli_validate_exit_0_on_good_library(make_song, capsys):
    song = make_song("good")
    assert main(["validate", str(song.parent)]) == 0
    assert "good" in capsys.readouterr().out


def test_cli_validate_reports_broken_folder_continues_and_exits_1(make_song, capsys):
    good = make_song("good")
    broken = make_song("broken")
    (broken / "verse" / "bass.mid").unlink()
    assert main(["validate", str(good.parent)]) == 1
    out = capsys.readouterr().out
    assert "good" in out
    assert "broken" in out
    assert "missing" in out


def test_cli_list_prints_id_bpm_key_total_bars_and_lane(make_song, capsys):
    song = make_song("good", bpm=100, bars=2)
    assert main(["list", str(song.parent)]) == 0
    out = capsys.readouterr().out
    assert "good" in out
    assert "100 bpm" in out
    assert "E minor" in out
    assert "2 bars" in out
    assert "lane of Nothing" in out


def test_cli_export_writes_files(make_song, tmp_path):
    song = make_song("good")
    out = tmp_path / "out"
    code = main(["export", "good", "--out", str(out), "--library", str(song.parent)])
    assert code == 0
    assert (out / "good-verse-drums.mid").is_file()


def test_cli_export_onto_existing_files_exits_1(make_song, tmp_path, capsys):
    song = make_song("good")
    out = tmp_path / "out"
    out.mkdir()
    (out / "good-verse-drums.mid").write_bytes(b"keep me")
    code = main(["export", "good", "--out", str(out), "--library", str(song.parent)])
    assert code == 1
    assert "exist" in capsys.readouterr().err
    assert (out / "good-verse-drums.mid").read_bytes() == b"keep me"
