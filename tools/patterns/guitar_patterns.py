"""Builds patterns/guitar/: 4 and 8 bar guitar phrases (arpeggios, strums, riffs).

Archetypes any guitarist knows, written as original MIDI. Not transcriptions:
no file follows a recording. The guitar pass should take their feel and form,
then write the song's own notes (rule 3).

Phrase rules (authored conventions; the research found no published numbers):
  * 480 ticks per beat, 120 bpm, notes quantised to the pattern's grid.
    No feel offsets and no strum spread: the engine applies feel at finalize.
  * Chords change on bar lines. Every note is released GAP ticks before the
    next chord (pattern-engine guitars do not process overlapping chords).
  * 4 bars: Am F C G. 8 bars: Am F C G Am F G Am.
  * Velocity: bass strings and downstrokes louder than treble strings and
    upstrokes; beat 1 is the accent. In 8 bars, bars 5 to 8 are LIFT louder.
  * The last bar of every phrase carries a fill into the loop point.
  * Pattern-engine guitars ignore velocity: accents are intent only.
  * Guitar range 40 to 88, no pitch re-struck while sounding.

Run from the repo root:  python tools/patterns/guitar_patterns.py
Add --check to re-read the written files and verify them without writing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import mido

TPB = 480
BPM = 120
LOW, HIGH = 40, 88
GAP = 10  # ticks between a note-off and the next chord or same-pitch strike
LIFT = 8  # velocity added to bars 5 to 8 of an 8 bar phrase
VMAX = 120
OUT = Path(__file__).resolve().parents[2] / "patterns" / "guitar"

# Five string slots per chord: 0 root bass, 1 second bass (fifth), 2/3/4 treble.
CHORDS = {
    "Am": [45, 52, 57, 60, 64],
    "F": [41, 48, 53, 57, 60],
    "C": [48, 55, 60, 64, 67],
    "G": [43, 50, 55, 59, 62],
}
SHIFT = {"Am": 0, "F": -4, "C": 3, "G": -2}  # semitones from A, for riffs
PHRASES = {4: ["Am", "F", "C", "G"], 8: ["Am", "F", "C", "G", "Am", "F", "G", "Am"]}


# ------------------------------------------------------------------ writer
def render(events, bars, beats):
    """events: (start_tick, pitches, length_ticks, velocity)."""
    total = bars * beats * TPB
    notes = []  # [on, off, pitch, vel]
    for start, pitches, length, vel in events:
        for p in pitches:
            assert LOW <= p <= HIGH, f"pitch {p} out of range"
            notes.append([start, min(start + length, total), p, min(vel, VMAX)])
    for n in notes:  # never strike a pitch while it is still sounding
        later = [m[0] for m in notes if m[2] == n[2] and m[0] > n[0]]
        if later:
            n[1] = min(n[1], min(later) - GAP)
        assert n[1] > n[0], f"note collapsed: {n}"
    msgs = []
    for on, off, p, v in notes:
        msgs.append((on, 1, mido.Message("note_on", note=p, velocity=v)))
        msgs.append((off, 0, mido.Message("note_off", note=p, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
    track.append(mido.MetaMessage("time_signature", numerator=beats, denominator=4, time=0))
    last = 0
    for t, _, m in msgs:
        track.append(m.copy(time=t - last))
        last = t
    track.append(mido.MetaMessage("end_of_track", time=total - last))
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    mid.tracks.append(track)
    return mid


def clip_to_unit(events, unit_ticks):
    """Release every note GAP ticks before the end of its chord unit."""
    out = []
    for s, p, l, v in events:
        unit_end = (s // unit_ticks + 1) * unit_ticks
        out.append((s, p, min(l, unit_end - GAP - s), v))
    return out


# ------------------------------------------------------------ arpeggios
# A step is a slot or a list of slots played together; None is a rest.
ARPEGGIOS = [
    dict(id="forward-roll", name="Forward roll (p-i-m-a, twice a bar)", meter=4, grid=240,
         steps=[0, 2, 3, 4, 0, 2, 3, 4], ring=8, tags=["folk", "ballad", "pop"],
         note="The plainest arpeggio. Even, rising, restarts each half bar."),
    dict(id="reverse-roll", name="Rolling six (p-i-m-a-m-i), 3/4", meter=3, grid=240,
         steps=[0, 2, 3, 4, 3, 2], ring=6, tags=["folk", "ballad", "waltz"],
         note="Six eighths per bar, up and back. Needs a 3/4 song."),
    dict(id="alternating-bass", name="Alternating bass (two bass strings)", meter=4, grid=240,
         steps=[0, 2, 3, 4, 1, 2, 3, 4], ring=8, tags=["folk", "country", "pop-rock"],
         note="Thumb swaps between root and fifth. More lift than the forward roll."),
    dict(id="travis", name="Travis pattern", meter=4, grid=240,
         steps=[0, 3, 1, 4, 0, 3, 1, 4], ring=6, tags=["country", "folk", "blues"],
         note="Bass on every beat, melody strings on the offbeats."),
    dict(id="old-faithful", name="p-i-m-i-a-i-m-i", meter=4, grid=240,
         steps=[0, 2, 3, 2, 4, 2, 3, 2], ring=8, tags=["ballad", "pop"],
         note="Index returns between every note: a gentle, rocking shimmer."),
    dict(id="up-and-back", name="Up and back (low to high to low)", meter=4, grid=240,
         steps=[0, 1, 2, 3, 4, 3, 2, 1], ring=8, tags=["ballad", "ambient"],
         note="Wide sweep across all five strings, one bar."),
    dict(id="pinch", name="Pinch pattern (bass and top together)", meter=4, grid=240,
         steps=[[0, 4], 2, 3, 2, [1, 4], 2, 3, 2], ring=8, tags=["fingerstyle", "ballad"],
         note="Pinches on beats 1 and 3 give a pulse; the middle strings fill."),
    dict(id="sixteenth-ostinato", name="Sixteenth-note ostinato", meter=4, grid=120,
         steps=[0, 2, 3, 4, 2, 3, 4, 3] * 2, ring=6, tags=["post-rock", "indie", "driving"],
         note="Fast, even, hypnotic. Works with delay; keep dynamics flat."),
    dict(id="triplet-ballad", name="Triplet arpeggio (12/8 feel in 4/4)", meter=4, grid=160,
         steps=[0, 3, 4, 2, 3, 4, 1, 3, 4, 2, 3, 4], ring=6, tags=["slow-ballad", "blues", "soul"],
         note="Three per beat on a triplet grid; the way the engine writes 12/8."),
]
ARP_FILL = {2: [3, 4], 3: [2, 3, 4], 4: [1, 2, 3, 4]}  # keyed by steps in a beat


def build_arpeggio(a, nbars):
    beats, grid, steps = a["meter"], a["grid"], a["steps"]
    bar_t = beats * TPB
    assert len(steps) * grid == bar_t, a["id"]
    per_beat = TPB // grid
    events = []
    for b, chord in enumerate(PHRASES[nbars]):
        voicing, base = CHORDS[chord], b * bar_t
        lift = LIFT if nbars == 8 and b >= 4 else 0
        fill = b == nbars - 1
        st = list(steps)
        if fill:
            st[-per_beat:] = ARP_FILL[per_beat]
        for i, step in enumerate(st):
            for slot in step if isinstance(step, list) else [step]:
                if slot < 2:
                    vel = 104 if i == 0 else 94
                else:
                    vel = 76 if (i * grid) % TPB == 0 else 68
                if fill and i >= len(st) - per_beat:
                    vel += 6 * (i - (len(st) - per_beat) + 1)  # crescendo into the loop
                events.append((base + i * grid, [voicing[slot]], a["ring"] * grid, vel + lift))
    return render(clip_to_unit(events, bar_t), nbars, beats)


# ---------------------------------------------------------------- strums
# D down on all strings (accent), d soft down, U up on the top three, u soft
# up, C short chop on the top three, . rest.
STRUMS = [
    dict(id="quarters-down", name="Quarter-note downs", meter=4, grid=480, pattern="D d d d",
         fill_grid=240, fill="D . d . D . D u", tags=["ballad", "slow-rock"],
         note="One stroke per beat. The calmest rhythm; leave space for bass."),
    dict(id="eighths-all-down", name="Steady eighths, all downstrokes", meter=4, grid=240,
         pattern="D d d d d d d d", fill="D d d d D d D D", tags=["hard-rock", "punk", "driving"],
         note="Every eighth a downstroke: tight and relentless."),
    dict(id="eighths-down-up", name="Steady eighths, down-up", meter=4, grid=240,
         pattern="D u d u d u d u", fill="D u d u D u D D", tags=["pop-rock", "folk-rock"],
         note="The pendulum. Relaxed; downs on beats, ups on the ands."),
    dict(id="pop-rock", name="Pop-rock (d, du, udu)", meter=4, grid=240,
         pattern="D . d u . u d u", fill="D . d u . u D D", tags=["pop-rock", "folk-rock", "indie"],
         note="The most common rock strum: beat 2 held, beat 3 only its up."),
    dict(id="down-down-up", name="Down, down-up, down, down-up", meter=4, grid=240,
         pattern="D . d u d . d u", fill="D . d u d . D D", tags=["rock", "country-rock"],
         note="Beats 1 and 3 held through, the up-strokes lift into 2 and 4."),
    dict(id="driving-sixteenth-end", name="Downs with a sixteenth fill on beat 4", meter=4, grid=120,
         pattern="D . . . d . . . d . . . D u D u", fill="D . . . d . . . D . D . D u D D",
         tags=["indie", "build"],
         note="Three clean downs, then a quick down-up-down-up into the next bar."),
    dict(id="offbeat-chop", name="Offbeat chops", meter=4, grid=240,
         pattern=". C . C . C . C", fill=". C . C . C D D", tags=["ska", "reggae", "rock-steady"],
         note="Short upstroke chops on every and. Leave beats to bass and drums."),
    dict(id="waltz", name="Waltz strum, 3/4", meter=3, grid=240,
         pattern="D . d u d u", fill="D . d u D D", tags=["waltz", "ballad"],
         note="Down on 1, then a lighter down-up pair on 2 and 3. Needs a 3/4 song."),
    dict(id="shuffle", name="Triplet shuffle strum", meter=4, grid=160,
         pattern="D . u D . u D . u D . u", fill="D . u D . u D . u D u D",
         tags=["blues", "shuffle", "boogie"],
         note="Down on the beat, up on the last triplet: the long-short swing."),
]
STROKE_VEL = {"D": 104, "d": 84, "U": 74, "u": 66, "C": 92}


def build_strum(s, nbars):
    beats, grid = s["meter"], s["grid"]
    bar_t = beats * TPB
    fill_grid = s.get("fill_grid", grid)
    events = []
    for b, chord in enumerate(PHRASES[nbars]):
        voicing, base = CHORDS[chord], b * bar_t
        lift = LIFT if nbars == 8 and b >= 4 else 0
        fill = b == nbars - 1
        toks = (s["fill"] if fill else s["pattern"]).split()
        g = fill_grid if fill else grid
        assert len(toks) * g == bar_t, s["id"]
        for i, t in enumerate(toks):
            if t == ".":
                continue
            pitches = voicing if t in "Dd" else voicing[2:]
            length = g // 2 if t == "C" else bar_t
            events.append((base + i * g, pitches, length, STROKE_VEL[t] + lift))
    return render(clip_to_unit(events, bar_t), nbars, beats)


# ------------------------------------------------------------------ riffs
# Events: (slot, pitches, length_in_slots, velocity), written on A and moved
# to each chord's root by SHIFT (an octave is added if a note would drop below
# the guitar range). A 2 bar riff changes chord every 2 bars.
A5, C5, D5 = [45, 52], [48, 55], [50, 57]
RIFFS = [
    dict(id="palm-mute-eighths", name="Palm-muted root eighths", meter=4, bars=1, grid=240,
         articulation="palm-mute", fill="chug", fill_pitches=A5, tags=["hard-rock", "driving", "punk"],
         events=[(i, A5, 0.8, 108 if i == 0 else 92 if i == 4 else 78) for i in range(8)],
         note="The engine of rock rhythm guitar. Accent beats 1 and 3."),
    dict(id="gallop", name="Gallop (eighth, two sixteenths)", meter=4, bars=1, grid=120,
         articulation="palm-mute", fill="chug", fill_pitches=A5, tags=["metal", "hard-rock", "build"],
         events=[e for b in range(4) for e in (
             (b * 4, A5, 2, 108 if b == 0 else 94), (b * 4 + 2, A5, 1, 80), (b * 4 + 3, A5, 1, 80))],
         note="Eighth then two sixteenths on every beat. Use for a push into a chorus."),
    dict(id="three-three-two", name="3-3-2 power chords climbing", meter=4, bars=1, grid=240,
         articulation="open", fill="chug", fill_pitches=D5, tags=["rock", "anthem"],
         events=[(0, A5, 3, 108), (3, C5, 3, 96), (6, D5, 2, 100)],
         note="Eight eighths split 3+3+2. Three chords, each held to the next."),
    dict(id="push-offbeats", name="Root on 1, stabs on the ands", meter=4, bars=1, grid=240,
         articulation="open", fill="chug", fill_pitches=A5, tags=["pop-rock", "indie", "new-wave"],
         events=[(0, A5, 1.4, 110)] + [(i, A5, 0.5, 88) for i in (1, 3, 5, 7)],
         note="Leaves the beats to the drums. Good under a busy vocal."),
    dict(id="octave-line", name="Octave line (A A . C D . C A)", meter=4, bars=1, grid=240,
         articulation="open", fill="chug", fill_pitches=[45, 57], tags=["hard-rock", "grunge", "alt-rock"],
         events=[(0, [45, 57], 0.9, 100), (1, [45, 57], 0.9, 84), (3, [48, 60], 0.9, 90),
                 (4, [50, 62], 1.9, 100), (6, [48, 60], 0.9, 88), (7, [45, 57], 0.9, 92)],
         note="Two-note octave shapes with the middle strings muted. Wide and clear."),
    dict(id="pentatonic-descent", name="Pentatonic descent, two bars", meter=4, bars=2, grid=240,
         articulation="open", fill="scale", tags=["blues-rock", "lead", "classic-rock"],
         events=[(i, [p], 0.9, 100 if i % 8 == 0 else 84) for i, p in enumerate(
             [64, 62, 60, 57, 60, 57, 55, 57, 60, 57, 55, 52, 55, 57, 45, 45])],
         note="A minor pentatonic, falling in a step-and-turn shape, landing on the low A."),
    dict(id="pedal-descent", name="Low pedal under a falling line", meter=4, bars=1, grid=240,
         articulation="open", fill="scale", tags=["alt-rock", "driving", "post-punk"],
         events=[e for i, p in enumerate([64, 62, 60, 57]) for e in (
             (i * 2, [45], 0.8, 84), (i * 2 + 1, [p], 0.9, 100))],
         note="Open low A rings between each note of a four-note descent."),
    dict(id="anthem-held", name="Held power chords A5, G5, E5", meter=4, bars=2, grid=240,
         articulation="open", fill=None, tags=["ballad", "anthem", "build"],
         events=[(0, [45, 52, 57], 8, 100), (8, [43, 50, 55], 4, 100), (12, [40, 47, 52], 4, 96)],
         note="Whole-bar chords for sections where the drums and vocal carry the energy."),
    dict(id="sixteenth-chug-332", name="Sixteenth chug in 3-3-2-3-3-2", meter=4, bars=1, grid=120,
         articulation="palm-mute", fill="chug", fill_pitches=A5, tags=["metal", "hard-rock", "heavy"],
         events=[(0, A5, 2, 110), (3, A5, 2, 90), (6, A5, 2, 90),
                 (8, A5, 2, 110), (11, A5, 2, 90), (14, A5, 2, 94)],
         note="Hits fall on 16th slots 0, 3, 6, 8, 11, 14. Rests between keep it punchy."),
    dict(id="power-quarters-climb", name="Power chords climbing in quarters", meter=4, bars=1, grid=480,
         articulation="open", fill="chug", fill_pitches=[52, 59], tags=["rock", "intro", "build"],
         events=[(0, A5, 0.95, 104), (1, C5, 0.95, 94), (2, D5, 0.95, 94), (3, [52, 59], 0.95, 100)],
         note="A, C, D, E in power chords, one per beat. A simple intro or turnaround."),
]
SCALE_FILL = [64, 62, 60, 57]  # four sixteenths falling through A minor pentatonic


def shifted(pitches, shift):
    out = [p + shift for p in pitches]
    while min(out) < LOW:
        out = [p + 12 for p in out]
    return out


def build_riff(r, nbars):
    beats, grid, rb = r["meter"], r["grid"], r["bars"]
    unit_t = rb * beats * TPB
    chords = PHRASES[nbars]
    events = []
    for u in range(nbars // rb):
        shift = SHIFT[chords[u * rb]]
        base = u * unit_t
        lift = LIFT if nbars == 8 and u * rb >= 4 else 0
        fill = u == nbars // rb - 1 and r["fill"]
        cut = unit_t - TPB  # start of the last beat of the unit
        unit = []
        for slot, pitches, length, vel in r["events"]:
            s, l = int(slot * grid), int(length * grid)
            if fill and s >= cut:
                continue  # replaced by the fill
            if fill:
                l = min(l, cut - GAP - s)
            unit.append((base + s, shifted(pitches, shift), l, vel + lift))
        if fill == "chug":
            for k, vel in enumerate((84, 92, 100, 110)):
                unit.append((base + cut + k * 120, shifted(r["fill_pitches"], shift), 96, vel + lift))
        elif fill == "scale":
            for k, (p, vel) in enumerate(zip(SCALE_FILL, (88, 94, 100, 108))):
                unit.append((base + cut + k * 120, shifted([p], shift), 96, vel + lift))
        events += unit
    return render(clip_to_unit(events, unit_t), nbars, beats)


# ------------------------------------------------------------------ files
KINDS = (("arpeggios", ARPEGGIOS, build_arpeggio, lambda x: 1),
         ("strums", STRUMS, build_strum, lambda x: 1),
         ("riffs", RIFFS, build_riff, lambda x: x["bars"]))


def rel(kind, nbars, pid):
    return f"{kind}/{nbars}-bar/{pid}.mid"


def describe():
    index = {"bpm": BPM, "ticks_per_beat": TPB, "key": "A minor",
             "phrases": {str(n): PHRASES[n] for n in PHRASES},
             "chord_voicings": CHORDS, "riff_root_shift": SHIFT,
             "velocity": {"lift_bars_5_to_8": LIFT, "release_gap_ticks": GAP},
             "arpeggios": [], "strums": [], "riffs": []}
    for kind, specs, _, _ in KINDS:
        for sp in specs:
            e = dict(id=sp["id"], name=sp["name"], beats=sp["meter"], grid_ticks=sp["grid"],
                     tags=sp["tags"], note=sp["note"],
                     files={str(n): rel(kind, n, sp["id"]) for n in PHRASES})
            if kind == "arpeggios":
                e["steps"] = sp["steps"]
            elif kind == "strums":
                e["strokes"] = sp["pattern"]
                e["fill_strokes"] = sp["fill"]
            else:
                e["articulation"] = sp["articulation"]
                e["riff_bars"] = sp["bars"]
                e["fill"] = sp["fill"]
            index[kind].append(e)
    return index


def check(path, beats, bars, unit_bars):
    mid = mido.MidiFile(path)
    assert mid.ticks_per_beat == TPB, path
    t, on, ts, tempo = 0, {}, False, False
    unit_t = unit_bars * beats * TPB
    for m in mid.tracks[0]:
        t += m.time
        if m.type == "time_signature":
            assert (m.numerator, m.denominator) == (beats, 4), path
            ts = True
        elif m.type == "set_tempo":
            assert round(mido.tempo2bpm(m.tempo)) == BPM, path
            tempo = True
        elif m.type == "note_on" and m.velocity > 0:
            assert LOW <= m.note <= HIGH, (path, m.note)
            assert 1 <= m.velocity <= VMAX, (path, m.velocity)
            assert m.note not in on, f"{path}: pitch {m.note} re-struck while sounding"
            on[m.note] = t
        elif m.type in ("note_off", "note_on"):
            start = on.pop(m.note)
            unit_end = (start // unit_t + 1) * unit_t
            assert t <= unit_end - GAP, f"{path}: note {m.note} runs into the next chord"
    assert not on and ts and tempo, path
    assert t == bars * beats * TPB, f"{path}: length {t} != {bars * beats * TPB}"


def main():
    check_only = "--check" in sys.argv
    count = 0
    for kind, specs, builder, unit_of in KINDS:
        if not check_only:  # drop the single-bar files from the first pass
            for old in (OUT / kind).glob("*.mid"):
                old.unlink()
        for sp in specs:
            for n in PHRASES:
                path = OUT / rel(kind, n, sp["id"])
                if not check_only:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    builder(sp, n).save(path)
                check(path, sp["meter"], n, unit_of(sp))
                count += 1
    if not check_only:
        (OUT / "index.json").write_text(json.dumps(describe(), indent=2) + "\n")
    print(f"{count} phrases {'checked' if check_only else 'written and checked'} in {OUT}")


if __name__ == "__main__":
    main()
