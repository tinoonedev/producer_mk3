from kit_fixture import kit_dir, kit_index  # noqa: F401  (fixtures)
from test_generate import library, sheet, start_song  # noqa: F401  (fixtures and helpers)

from producer.cli import main
from producer.drumkit import load_index


def build(tmp_path, kit_dir):  # noqa: F811
    out = tmp_path / "drum-index.json"
    assert main(["drum-index", "--kit-dir", str(kit_dir), "--out", str(out)]) == 0
    return out


def test_drum_index_writes_the_file_and_counts(tmp_path, kit_dir, kit_index, capsys):  # noqa: F811
    out = tmp_path / "idx.json"
    assert main(["drum-index", "--kit-dir", str(kit_dir), "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert f"indexed {len(kit_index['entries'])} files" in printed
    assert "skipped 1" in printed
    assert len(load_index(out)["entries"]) == len(kit_index["entries"])


def test_drum_index_refuses_to_overwrite(tmp_path, kit_dir, capsys):  # noqa: F811
    out = build(tmp_path, kit_dir)
    before = out.read_bytes()
    capsys.readouterr()
    assert main(["drum-index", "--kit-dir", str(kit_dir), "--out", str(out)]) == 1
    assert "already exists" in capsys.readouterr().err
    assert out.read_bytes() == before


def test_drum_index_missing_kit_folder(tmp_path, capsys):
    assert main(["drum-index", "--kit-dir", str(tmp_path / "nope"), "--out", str(tmp_path / "i.json")]) == 1
    assert "kit folder" in capsys.readouterr().err
    assert not (tmp_path / "i.json").exists()


def test_drums_list_prints_ids_and_hides_extended(tmp_path, kit_dir, capsys):  # noqa: F811
    index = build(tmp_path, kit_dir)
    capsys.readouterr()
    assert main(["drums", "list", "--index", str(index)]) == 0
    shown = capsys.readouterr().out
    assert "hard-rock-06-01" in shown and "hard-rock-06-02" not in shown
    assert main(["drums", "list", "--index", str(index), "--extended"]) == 0
    wide = capsys.readouterr().out
    assert "hard-rock-06-02" in wide and "extended" in wide


def test_drums_list_filters(tmp_path, kit_dir, capsys):  # noqa: F811
    index = build(tmp_path, kit_dir)
    capsys.readouterr()
    assert main(["drums", "list", "--index", str(index), "--style", "funk", "--kind", "fill", "--any-tempo"]) == 0
    lines = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert len(lines) == 1 and lines[0].startswith("funk-01-16")


def test_drums_list_unreadable_index(tmp_path, capsys):
    assert main(["drums", "list", "--index", str(tmp_path / "missing.json")]) == 1
    assert "drum index" in capsys.readouterr().err


def write_args(folder, library, idx, kit_dir, *more):  # noqa: F811
    return ["write", "drums", str(folder), "--library", str(library), "--kit-dir", str(kit_dir), "--drum-index", str(idx), *more]


def test_write_drums_with_picks_end_to_end(library, tmp_path, kit_dir, capsys):  # noqa: F811
    folder = start_song(library, tmp_path)
    idx = build(tmp_path, kit_dir)
    capsys.readouterr()
    assert main(write_args(folder, library, idx, kit_dir, "--section", "verse-a=hard-rock-06-01")) == 0
    assert "verse-a" in capsys.readouterr().out
    assert sheet(folder)["drum_patterns"]["verse-a"]["groove"] == "hard-rock-06-01"


def test_pattern_flag_and_variant_and_fill_and_no_fill(library, tmp_path, kit_dir):  # noqa: F811
    folder = start_song(library, tmp_path)
    idx = build(tmp_path, kit_dir)
    args = write_args(
        folder, library, idx, kit_dir,
        "--pattern", "hard-rock-06-03", "--variant", "chorus-a=3", "--variant", "1",
        "--fill", "chorus-a=hard-rock-06-17", "--no-fill",
    )
    assert main(args) == 0
    found = sheet(folder)["drum_patterns"]
    assert found["chorus-a"]["variant"] == 3 and found["verse-a"]["variant"] == 1
    assert all(rec["fill"] is None for rec in found.values())  # --no-fill wins


def test_extended_flag_is_needed(library, tmp_path, kit_dir, capsys):  # noqa: F811
    folder = start_song(library, tmp_path)
    idx = build(tmp_path, kit_dir)
    capsys.readouterr()
    assert main(write_args(folder, library, idx, kit_dir, "--section", "verse-a=hard-rock-06-02")) == 1
    assert "--extended" in capsys.readouterr().err
    assert main(write_args(folder, library, idx, kit_dir, "--section", "verse-a=hard-rock-06-02", "--extended")) == 0
    assert "unverified" in capsys.readouterr().out


def test_redo_with_only_kit_options_reuses_the_picks(library, tmp_path, kit_dir):  # noqa: F811
    folder = start_song(library, tmp_path)
    idx = build(tmp_path, kit_dir)
    assert main(write_args(folder, library, idx, kit_dir, "--section", "verse-a=hard-rock-06-01")) == 0
    assert main(write_args(folder, library, idx, kit_dir, "--redo")) == 0
    assert sheet(folder)["takes"] == {"drums": 1}
    assert sheet(folder)["drum_patterns"]["verse-a"]["groove"] == "hard-rock-06-01"


def test_bad_section_pair_and_bad_variant_are_errors(library, tmp_path, kit_dir, capsys):  # noqa: F811
    folder = start_song(library, tmp_path)
    idx = build(tmp_path, kit_dir)
    capsys.readouterr()
    for bad, needle in (
        (["--section", "verse-a"], "KEY=ID"),
        (["--fill", "verse-a"], "KEY=ID"),
        (["--variant", "x"], "--variant"),
        (["--variant", "verse-a=x"], "--variant"),
    ):
        assert main(write_args(folder, library, idx, kit_dir, *bad)) == 1, bad
        assert needle in capsys.readouterr().err
    assert not list(folder.rglob("*.mid"))


def test_drum_flags_are_refused_for_other_instruments(library, tmp_path, capsys):  # noqa: F811
    folder = start_song(library, tmp_path)
    assert main(["write", "drums", str(folder), "--library", str(library)]) == 0
    capsys.readouterr()
    assert main(["write", "bass", str(folder), "--library", str(library), "--variant", "2"]) == 1
    assert "only for drums" in capsys.readouterr().err
