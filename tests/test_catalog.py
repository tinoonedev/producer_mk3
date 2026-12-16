import pytest

from producer.catalog import (
    NoMatchError,
    describe,
    find_matches,
    known_tags,
    load_catalog,
    propose,
)
from producer.cli import main


@pytest.fixture
def library(make_song):
    make_song(
        "ballad", bpm=80, key="D", mode="major",
        style_tags=["alt-rock", "90s", "ballad", "slow-burn"],
        reference_lane="lane of Black by Pearl Jam",
    )
    make_song(
        "rock", bpm=112, key="E", mode="minor",
        style_tags=["rock", "90s", "driving"],
        reference_lane="lane of Even Flow by Pearl Jam",
    )
    song = make_song(
        "dark", bpm=118, key="A", mode="minor",
        style_tags=["post-punk", "dark", "hypnotic"],
        reference_lane="lane of She's Lost Control by Joy Division",
    )
    return song.parent


def ids(matches):
    return [m.entry.song.id for m in matches]


def test_best_match_by_tag_coverage(library):
    entries = load_catalog(library)
    matches = find_matches(entries, ["ballad", "90s"])
    assert ids(matches)[0] == "ballad"
    assert matches[0].score > matches[1].score


def test_style_word_matches_lane_text(library):
    entries = load_catalog(library)
    assert set(ids(find_matches(entries, ["pearl"]))) == {"ballad", "rock"}


def test_bpm_closeness_breaks_ties(library):
    entries = load_catalog(library)
    assert ids(find_matches(entries, ["90s"], bpm=110))[0] == "rock"
    assert ids(find_matches(entries, ["90s"], bpm=82))[0] == "ballad"


def test_mode_filter_is_hard(library):
    entries = load_catalog(library)
    assert ids(find_matches(entries, ["90s"], mode="major")) == ["ballad"]


def test_no_match_lists_known_tags(library):
    entries = load_catalog(library)
    with pytest.raises(NoMatchError) as err:
        find_matches(entries, ["reggae"])
    for tag in ("post-punk", "hypnotic", "ballad", "driving"):
        assert tag in str(err.value)
    assert set(known_tags(entries)) >= {"ballad", "dark", "lane of Black by Pearl Jam"}


def test_empty_style_returns_all_ordered_by_bpm(library):
    entries = load_catalog(library)
    assert ids(find_matches(entries, [], bpm=115)) == ["dark", "rock", "ballad"]


def test_propose_defaults_and_overrides(library):
    entries = load_catalog(library)
    default = propose(entries, ["ballad"])
    assert (default.bpm, default.key, default.mode) == (80, "D", "major")
    assert default.reference.song.id == "ballad"
    custom = propose(entries, ["ballad"], bpm=90, key="F#")
    assert (custom.bpm, custom.key) == (90, "F#")
    assert default.structure[0].name == "verse" and default.structure[0].bars == 2


def test_far_bpm_adds_warning_reason(library):
    entries = load_catalog(library)
    reasons = " ".join(propose(entries, ["ballad"], bpm=140).reasons)
    assert "outside" in reasons
    assert "outside" not in " ".join(propose(entries, ["ballad"], bpm=85).reasons)


def test_structure_lists_each_occurrence_in_order(make_song):
    song = make_song("twice", structure=["verse", "verse"], style_tags=["x"])
    proposal = propose(load_catalog(song.parent), ["x"])
    assert [s.name for s in proposal.structure] == ["verse", "verse"]


def test_load_catalog_skips_broken_folders(library):
    broken = library / "broken"
    broken.mkdir()
    (broken / "song.json").write_text("{nope")
    (library / "empty").mkdir()
    assert sorted(e.song.id for e in load_catalog(library)) == ["ballad", "dark", "rock"]


def test_describe_mentions_lane_structure_and_reasons(library):
    text = describe(propose(load_catalog(library), ["ballad"]))
    assert "lane of Black by Pearl Jam" in text
    assert "verse" in text and "80" in text and "D major" in text


def test_cli_propose_prints_lane_and_exit_codes(library, capsys):
    assert main(["propose", "ballad", "--library", str(library)]) == 0
    assert "lane of Black by Pearl Jam" in capsys.readouterr().out
    assert main(["propose", "reggae", "--library", str(library)]) == 1
    assert "hypnotic" in capsys.readouterr().err
