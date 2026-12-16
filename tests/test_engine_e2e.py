import json
from pathlib import Path

import mido
import pytest

from producer.catalog import NoMatchError, load_catalog, propose
from producer.cli import main
from producer.feel import load_profile
from producer.finalize import finalize_song
from producer.generate import ORDER, write_instrument
from producer.sanity import check_song
from producer.sheet import new_song
from producer.theory import transpose_key

LIBRARY = Path(__file__).parent.parent / "library"


@pytest.mark.parametrize(
    "word, expected",
    [("ballad", "slowburn-ballad"), ("driving", "driving-rock"), ("hypnotic", "dark-hypnotic")],
)
def test_full_song_from_each_pilot_lane(word, expected, tmp_path):
    entries = load_catalog(LIBRARY)
    reference = next(e for e in entries if e.song.id == expected)
    key = transpose_key(reference.song.key, 2)  # one tone away from the reference

    proposal = propose(entries, [word], key=key)
    assert proposal.reference.song.id == expected
    assert proposal.key == key

    songs = tmp_path / "songs"
    folder = new_song(proposal, songs, "e2e-song", seed=11)
    for instrument in ORDER:
        write_instrument(folder, instrument, LIBRARY)
    assert check_song(folder) == []

    out = tmp_path / "out"
    files = finalize_song(folder, out, load_profile())
    data = json.loads((folder / "song.json").read_text())
    assert files
    for path in files:
        section = next(k for k in data["sections"] if f"-{k}-" in path.stem)
        mid = mido.MidiFile(path)  # reloads cleanly
        assert mid.ticks_per_beat == 480
        assert sum(msg.time for msg in mid.tracks[0]) == data["sections"][section]["bars"] * 4 * 480
    assert main(["validate", str(songs)]) == 0


def test_style_with_no_match_errors_helpfully():
    with pytest.raises(NoMatchError) as error:
        propose(load_catalog(LIBRARY), ["reggae"])
    message = str(error.value)
    assert "reggae" in message
    assert "ballad" in message  # it lists the styles the library does know
