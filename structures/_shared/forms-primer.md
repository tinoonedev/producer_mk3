# Forms primer

A structure's **form family** says how the whole song is organised, whatever the band. Pick the family first when the user describes the shape of the song rather than a band.

## Families

| Family | What it is | Structures |
| --- | --- | --- |
| [chorus-first](#chorus-first) | The hook is heard in the first bars, then returns bigger. | 1 |
| [dub-groove](#dub-groove) | The groove is the song; parts drop in and out like fader moves. | 2 |
| [instrumental](#instrumental) | No vocal; the music tells the story through a theme and its transformations. | 1 |
| [jam-vamp](#jam-vamp) | A long open section or a vamp ending where the players stretch out. | 6 |
| [loop-build](#loop-build) | A repeating figure gains and loses layers rather than changing chords. | 12 |
| [odd-meter](#odd-meter) | A meter other than 4/4 is a core feature (7/4, 5/4, or mixed). | 5 |
| [suite](#suite) | Several linked movements with different grooves, moods and sometimes meters. | 2 |
| [through-composed](#through-composed) | Each part is heard once; there are no repeats. | 4 |
| [twelve-bar-blues](#twelve-bar-blues) | The unit is a 12-bar chorus; verses, solos and jams are all 12-bar choruses. | 3 |
| [verse-chorus](#verse-chorus) | Verses and choruses alternate, with an optional bridge or solo. The common case. | 44 |
| [verse-escalation](#verse-escalation) | One chord loop and no chorus; the arrangement itself tells the story. | 1 |

## chorus-first

- **What it is:** The hook is heard in the first bars, then returns bigger.
- **Energy shape:** The opening hook sits one notch below the later choruses.
- **How to arrange it:** If the opening hook is as loud as the last chorus, the song has nowhere to go.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`as-hook-first`](../audioslave/as-hook-first.json) | [audioslave](../audioslave/README.md) | 95–115 | 4/4 | 92 | 3.2–3.9 |

## dub-groove

- **What it is:** The groove is the song; parts drop in and out like fader moves.
- **Energy shape:** Energy changes by muting and unmuting parts, not by writing new ones.
- **How to arrange it:** Space is the style; do not fill it.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`su-dub-bass-led`](../sumo/su-dub-bass-led.json) | [sumo](../sumo/README.md) | 75–95 | 4/4 | 88 | 3.7–4.7 |
| [`su-minimal-dark-dub`](../sumo/su-minimal-dark-dub.json) | [sumo](../sumo/README.md) | 68–82 | 4/4 | 80 | 3.9–4.7 |

## instrumental

- **What it is:** No vocal; the music tells the story through a theme and its transformations.
- **Energy shape:** Change something audible at least every eight bars.
- **How to arrange it:** Without a vocal, the theme must be strong enough to be remembered.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pf-instrumental-journey`](../pink-floyd/pf-instrumental-journey.json) | [pink-floyd](../pink-floyd/README.md) | 70–95 | 4/4 | 112 | 4.7–6.4 |

## jam-vamp

- **What it is:** A long open section or a vamp ending where the players stretch out.
- **Energy shape:** Plan the jam in 8-bar blocks with an energy plan (for example 3, 4, 4, 5).
- **How to arrange it:** A jam with no plan wanders; give each block one change.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pr-hypnotic-vamp-jam`](../patricio-rey/pr-hypnotic-vamp-jam.json) | [patricio-rey](../patricio-rey/README.md) | 92–110 | 4/4 | 96 | 3.5–4.2 |
| [`pr-ritual-crescendo`](../patricio-rey/pr-ritual-crescendo.json) | [patricio-rey](../patricio-rey/README.md) | 85–100 | 4/4 | 96 | 3.8–4.5 |
| [`pr-rock-stomp-vamp`](../patricio-rey/pr-rock-stomp-vamp.json) | [patricio-rey](../patricio-rey/README.md) | 105–125 | 4/4 | 100 | 3.2–3.8 |
| [`pr-stadium-closer`](../patricio-rey/pr-stadium-closer.json) | [patricio-rey](../patricio-rey/README.md) | 92–108 | 4/4 | 136 | 5.0–5.9 |
| [`sg-extended-riff-jam`](../soundgarden/sg-extended-riff-jam.json) | [soundgarden](../soundgarden/README.md) | 95–115 | 4/4 | 96 | 3.3–4.0 |
| [`ss-bluesy-hard-jam`](../spinetta-y-los-socios-del-desierto/ss-bluesy-hard-jam.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 80–105 | 4/4 | 104 | 4.0–5.2 |

## loop-build

- **What it is:** A repeating figure gains and loses layers rather than changing chords.
- **Energy shape:** Energy follows the number of layers; the quietest section is the loop alone.
- **How to arrange it:** The loop must stay audible in every section; each layer changes how it sounds.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pf-pulse-drift`](../pink-floyd/pf-pulse-drift.json) | [pink-floyd](../pink-floyd/README.md) | 90–110 | 4/4 | 112 | 4.1–5.0 |
| [`pj-dark-slow-pulse`](../pearl-jam/pj-dark-slow-pulse.json) | [pearl-jam](../pearl-jam/README.md) | 62–78 | 4/4 | 88 | 4.5–5.7 |
| [`pj-two-chord-hypnosis`](../pearl-jam/pj-two-chord-hypnosis.json) | [pearl-jam](../pearl-jam/README.md) | 90–110 | 4/4 | 80 | 2.9–3.6 |
| [`rh-beat-led`](../radiohead/rh-beat-led.json) | [radiohead](../radiohead/README.md) | 100–130 | 4/4 | 96 | 3.0–3.8 |
| [`rh-cold-drift`](../radiohead/rh-cold-drift.json) | [radiohead](../radiohead/README.md) | 70–90 | 4/4 | 104 | 4.6–5.9 |
| [`rh-five-four-loop`](../radiohead/rh-five-four-loop.json) | [radiohead](../radiohead/README.md) | 90–115 | 5/4 | 88 | 3.8–4.9 |
| [`rh-loop-grow`](../radiohead/rh-loop-grow.json) | [radiohead](../radiohead/README.md) | 85–120 | 4/4 | 104 | 3.5–4.9 |
| [`sg-drone-riff-hypnosis`](../soundgarden/sg-drone-riff-hypnosis.json) | [soundgarden](../soundgarden/README.md) | 85–100 | 4/4 | 96 | 3.8–4.5 |
| [`ss-dark-psych-ostinato`](../spinetta-y-los-socios-del-desierto/ss-dark-psych-ostinato.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 80–100 | 4/4 | 96 | 3.8–4.8 |
| [`su-bass-mantra`](../sumo/su-bass-mantra.json) | [sumo](../sumo/README.md) | 105–122 | 4/4 | 80 | 2.6–3.0 |
| [`su-one-chord-chant`](../sumo/su-one-chord-chant.json) | [sumo](../sumo/README.md) | 100–125 | 4/4 | 88 | 2.8–3.5 |
| [`su-postpunk-motorik`](../sumo/su-postpunk-motorik.json) | [sumo](../sumo/README.md) | 118–140 | 4/4 | 88 | 2.5–3.0 |

## odd-meter

- **What it is:** A meter other than 4/4 is a core feature (7/4, 5/4, or mixed).
- **Energy shape:** Energy follows the usual verse-chorus shape; the meter is the colour.
- **How to arrange it:** Choose one accent grouping (such as 4+3) and keep it in every instrument.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pf-odd-meter-to-straight`](../pink-floyd/pf-odd-meter-to-straight.json) | [pink-floyd](../pink-floyd/README.md) | 110–130 | 4/4 | 64 | 2.8–3.3 |
| [`pf-slow-seven`](../pink-floyd/pf-slow-seven.json) | [pink-floyd](../pink-floyd/README.md) | 90–108 | 7/4 | 64 | 4.1–5.0 |
| [`sg-five-four-pulse`](../soundgarden/sg-five-four-pulse.json) | [soundgarden](../soundgarden/README.md) | 100–125 | 5/4 | 88 | 3.5–4.4 |
| [`sg-odd-meter-twist`](../soundgarden/sg-odd-meter-twist.json) | [soundgarden](../soundgarden/README.md) | 100–125 | 4/4 | 64 | 2.6–3.3 |
| [`ss-seven-four-groove`](../spinetta-y-los-socios-del-desierto/ss-seven-four-groove.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 100–125 | 7/4 | 68 | 3.8–4.8 |

## suite

- **What it is:** Several linked movements with different grooves, moods and sometimes meters.
- **Energy shape:** Plan the whole arc first: where the quiet act, the build and the heavy act sit.
- **How to arrange it:** Meter changes must be motivated by the lyric, and the engine may need to flatten them.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pf-atmospheric-suite`](../pink-floyd/pf-atmospheric-suite.json) | [pink-floyd](../pink-floyd/README.md) | 55–80 | 4/4 | 136 | 6.8–9.9 |
| [`rh-three-act-suite`](../radiohead/rh-three-act-suite.json) | [radiohead](../radiohead/README.md) | 80–100 | 4/4 | 108 | 4.1–5.1 |

## through-composed

- **What it is:** Each part is heard once; there are no repeats.
- **Energy shape:** Energy follows the story; every part has its own groove.
- **How to arrange it:** Do not reuse drum patterns between parts, or it will sound like a verse and chorus.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pf-nocturne`](../pink-floyd/pf-nocturne.json) | [pink-floyd](../pink-floyd/README.md) | 55–70 | 4/4 | 96 | 5.5–7.0 |
| [`rh-dread-crescendo`](../radiohead/rh-dread-crescendo.json) | [radiohead](../radiohead/README.md) | 60–80 | 4/4 | 80 | 4.0–5.3 |
| [`rh-through-composed`](../radiohead/rh-through-composed.json) | [radiohead](../radiohead/README.md) | 80–105 | 4/4 | 88 | 3.4–4.4 |
| [`ss-through-composed-poem`](../spinetta-y-los-socios-del-desierto/ss-through-composed-poem.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 70–100 | 4/4 | 88 | 3.5–5.0 |

## twelve-bar-blues

- **What it is:** The unit is a 12-bar chorus; verses, solos and jams are all 12-bar choruses.
- **Energy shape:** Each chorus is slightly louder or denser than the last; solos carry the peak.
- **How to arrange it:** Write the 12-bar shape once in the song sheet and reuse it; never shorten or extend a chorus.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pr-twelve-bar-blues`](../patricio-rey/pr-twelve-bar-blues.json) | [patricio-rey](../patricio-rey/README.md) | 80–110 | 4/4 | 68 | 2.5–3.4 |
| [`ss-heavy-twelve-bar`](../spinetta-y-los-socios-del-desierto/ss-heavy-twelve-bar.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 85–110 | 4/4 | 96 | 3.5–4.5 |
| [`ss-nocturnal-blues`](../spinetta-y-los-socios-del-desierto/ss-nocturnal-blues.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 55–72 | 4/4 | 56 | 3.1–4.1 |

## verse-chorus

- **What it is:** Verses and choruses alternate, with an optional bridge or solo. The common case.
- **Energy shape:** The chorus is the energy peak of each pass; the last chorus is the largest.
- **How to arrange it:** Verse 2 differs from verse 1 by one change. Do not let every section be the same size.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`as-acoustic-electric-split`](../audioslave/as-acoustic-electric-split.json) | [audioslave](../audioslave/README.md) | 80–100 | 4/4 | 100 | 4.0–5.0 |
| [`as-dark-minimal-groove`](../audioslave/as-dark-minimal-groove.json) | [audioslave](../audioslave/README.md) | 85–100 | 4/4 | 84 | 3.4–4.0 |
| [`as-groove-riff-anthem`](../audioslave/as-groove-riff-anthem.json) | [audioslave](../audioslave/README.md) | 100–120 | 4/4 | 88 | 2.9–3.5 |
| [`as-open-chord-anthem`](../audioslave/as-open-chord-anthem.json) | [audioslave](../audioslave/README.md) | 85–100 | 4/4 | 112 | 4.5–5.3 |
| [`as-power-ballad-build`](../audioslave/as-power-ballad-build.json) | [audioslave](../audioslave/README.md) | 68–90 | 4/4 | 92 | 4.1–5.4 |
| [`as-slow-heavy-dirge`](../audioslave/as-slow-heavy-dirge.json) | [audioslave](../audioslave/README.md) | 60–78 | 4/4 | 84 | 4.3–5.6 |
| [`as-sparse-slow-build`](../audioslave/as-sparse-slow-build.json) | [audioslave](../audioslave/README.md) | 70–85 | 4/4 | 84 | 4.0–4.8 |
| [`as-syncopated-funk-heavy`](../audioslave/as-syncopated-funk-heavy.json) | [audioslave](../audioslave/README.md) | 95–112 | 4/4 | 96 | 3.4–4.0 |
| [`nv-bleak-drone`](../nirvana/nv-bleak-drone.json) | [nirvana](../nirvana/README.md) | 60–80 | 4/4 | 80 | 4.0–5.3 |
| [`nv-collapse-ending`](../nirvana/nv-collapse-ending.json) | [nirvana](../nirvana/README.md) | 95–115 | 4/4 | 76 | 2.6–3.2 |
| [`nv-melodic-pop-punk`](../nirvana/nv-melodic-pop-punk.json) | [nirvana](../nirvana/README.md) | 140–165 | 4/4 | 64 | 1.6–1.8 |
| [`nv-punk-burst`](../nirvana/nv-punk-burst.json) | [nirvana](../nirvana/README.md) | 160–190 | 4/4 | 80 | 1.7–2.0 |
| [`nv-quiet-confessional`](../nirvana/nv-quiet-confessional.json) | [nirvana](../nirvana/README.md) | 70–95 | 4/4 | 76 | 3.2–4.3 |
| [`nv-quiet-loud`](../nirvana/nv-quiet-loud.json) | [nirvana](../nirvana/README.md) | 100–125 | 4/4 | 72 | 2.3–2.9 |
| [`nv-riff-hook`](../nirvana/nv-riff-hook.json) | [nirvana](../nirvana/README.md) | 110–135 | 4/4 | 68 | 2.0–2.5 |
| [`nv-sludge-dirge`](../nirvana/nv-sludge-dirge.json) | [nirvana](../nirvana/README.md) | 55–72 | 4/4 | 64 | 3.6–4.7 |
| [`nv-sparse-bass-led`](../nirvana/nv-sparse-bass-led.json) | [nirvana](../nirvana/README.md) | 90–110 | 4/4 | 80 | 2.9–3.6 |
| [`pf-acoustic-electric-finale`](../pink-floyd/pf-acoustic-electric-finale.json) | [pink-floyd](../pink-floyd/README.md) | 70–90 | 4/4 | 104 | 4.6–5.9 |
| [`pf-radio-ballad`](../pink-floyd/pf-radio-ballad.json) | [pink-floyd](../pink-floyd/README.md) | 68–88 | 4/4 | 68 | 3.1–4.0 |
| [`pf-slow-epic-solo`](../pink-floyd/pf-slow-epic-solo.json) | [pink-floyd](../pink-floyd/README.md) | 60–80 | 4/4 | 96 | 4.8–6.4 |
| [`pj-acoustic-build`](../pearl-jam/pj-acoustic-build.json) | [pearl-jam](../pearl-jam/README.md) | 88–108 | 4/4 | 80 | 3.0–3.6 |
| [`pj-epic-wall`](../pearl-jam/pj-epic-wall.json) | [pearl-jam](../pearl-jam/README.md) | 75–95 | 4/4 | 120 | 5.1–6.4 |
| [`pj-fast-punch`](../pearl-jam/pj-fast-punch.json) | [pearl-jam](../pearl-jam/README.md) | 150–180 | 4/4 | 80 | 1.8–2.1 |
| [`pj-interlude-ballad`](../pearl-jam/pj-interlude-ballad.json) | [pearl-jam](../pearl-jam/README.md) | 70–85 | 4/4 | 104 | 4.9–5.9 |
| [`pj-midtempo-driver`](../pearl-jam/pj-midtempo-driver.json) | [pearl-jam](../pearl-jam/README.md) | 110–135 | 4/4 | 96 | 2.8–3.5 |
| [`pj-slowburn-solo-climb`](../pearl-jam/pj-slowburn-solo-climb.json) | [pearl-jam](../pearl-jam/README.md) | 70–90 | 4/4 | 68 | 3.0–3.9 |
| [`pr-ballad-12-8`](../patricio-rey/pr-ballad-12-8.json) | [patricio-rey](../patricio-rey/README.md) | 56–72 | 4/4 | 60 | 3.3–4.3 |
| [`pr-fast-rocker`](../patricio-rey/pr-fast-rocker.json) | [patricio-rey](../patricio-rey/README.md) | 135–165 | 4/4 | 68 | 1.6–2.0 |
| [`pr-ska-offbeat-groove`](../patricio-rey/pr-ska-offbeat-groove.json) | [patricio-rey](../patricio-rey/README.md) | 120–150 | 4/4 | 92 | 2.5–3.1 |
| [`pr-slow-ritual`](../patricio-rey/pr-slow-ritual.json) | [patricio-rey](../patricio-rey/README.md) | 66–82 | 4/4 | 80 | 3.9–4.8 |
| [`rh-keys-ballad-crescendo`](../radiohead/rh-keys-ballad-crescendo.json) | [radiohead](../radiohead/README.md) | 65–85 | 4/4 | 80 | 3.8–4.9 |
| [`rh-quiet-eruption`](../radiohead/rh-quiet-eruption.json) | [radiohead](../radiohead/README.md) | 80–100 | 4/4 | 84 | 3.4–4.2 |
| [`sg-dark-acoustic-heavy`](../soundgarden/sg-dark-acoustic-heavy.json) | [soundgarden](../soundgarden/README.md) | 75–95 | 4/4 | 92 | 3.9–4.9 |
| [`sg-eerie-sparse`](../soundgarden/sg-eerie-sparse.json) | [soundgarden](../soundgarden/README.md) | 70–88 | 4/4 | 96 | 4.4–5.5 |
| [`sg-half-time-crawl`](../soundgarden/sg-half-time-crawl.json) | [soundgarden](../soundgarden/README.md) | 70–90 | 4/4 | 96 | 4.3–5.5 |
| [`sg-heavy-riff-engine`](../soundgarden/sg-heavy-riff-engine.json) | [soundgarden](../soundgarden/README.md) | 90–120 | 4/4 | 96 | 3.2–4.3 |
| [`sg-psych-slow-burn`](../soundgarden/sg-psych-slow-burn.json) | [soundgarden](../soundgarden/README.md) | 62–85 | 4/4 | 88 | 4.1–5.7 |
| [`ss-acoustic-poem-electric-release`](../spinetta-y-los-socios-del-desierto/ss-acoustic-poem-electric-release.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 70–90 | 4/4 | 96 | 4.3–5.5 |
| [`ss-poetic-ballad-lift`](../spinetta-y-los-socios-del-desierto/ss-poetic-ballad-lift.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 65–85 | 4/4 | 88 | 4.1–5.4 |
| [`ss-psych-jazz-groove`](../spinetta-y-los-socios-del-desierto/ss-psych-jazz-groove.json) | [spinetta-y-los-socios-del-desierto](../spinetta-y-los-socios-del-desierto/README.md) | 100–125 | 4/4 | 104 | 3.3–4.2 |
| [`su-new-wave-hook`](../sumo/su-new-wave-hook.json) | [sumo](../sumo/README.md) | 125–148 | 4/4 | 92 | 2.5–2.9 |
| [`su-roots-reggae-song`](../sumo/su-roots-reggae-song.json) | [sumo](../sumo/README.md) | 68–85 | 4/4 | 84 | 4.0–4.9 |
| [`su-ska-new-wave-quick`](../sumo/su-ska-new-wave-quick.json) | [sumo](../sumo/README.md) | 140–170 | 4/4 | 80 | 1.9–2.3 |
| [`su-slow-march`](../sumo/su-slow-march.json) | [sumo](../sumo/README.md) | 84–100 | 4/4 | 80 | 3.2–3.8 |

## verse-escalation

- **What it is:** One chord loop and no chorus; the arrangement itself tells the story.
- **Energy shape:** A staircase: each pass adds exactly one layer, ending at the peak.
- **How to arrange it:** The chords never change, so make each step audible and different.

| Id | Lane | BPM | Meter | Bars | ≈ Minutes |
| --- | --- | --- | --- | --- | --- |
| [`pj-verse-escalation`](../pearl-jam/pj-verse-escalation.json) | [pearl-jam](../pearl-jam/README.md) | 80–100 | 4/4 | 76 | 3.0–3.8 |

## Endings

How a song ends is part of its form. Decide the ending when you choose the structure.

| Ending | When | What to write | Examples |
| --- | --- | --- | --- |
| Hard stop | Short, urgent songs | The whole band hits the last downbeat and stops; no ring-out arrangement | `pj-fast-punch`, `as-hook-first` |
| Fade or vamp | Long, atmospheric or crowd songs | Repeat the last chords and remove one layer every four bars, drums last | `pf-slow-epic-solo`, `pr-stadium-closer`, `as-open-chord-anthem` |
| Quiet outro | Ballads | Thin to one or two instruments, then stop on a held chord | `pj-slowburn-solo-climb`, `nv-quiet-confessional` |
| Collapse | The lyric is about breaking down | The band loosens, then a clear stop | `nv-collapse-ending`, `nv-sludge-dirge` |
| Dissolve | Loop and suite forms | Layers leave in the reverse order they entered | `rh-loop-grow`, `pf-pulse-drift` |
| Return to the opening | Through-composed and suite forms | The last part answers the first in mood, with different notes | `ss-through-composed-poem`, `rh-three-act-suite` |

## Choosing between families

- A big hook and a crowd: `verse-chorus`, `chorus-first`, or `jam-vamp` for a crowd closer.
- A long lyric with no refrain: `verse-escalation` or `through-composed`.
- A groove or a figure is the idea: `loop-build`, `dub-groove` or `odd-meter`.
- The band should play, not just accompany: `twelve-bar-blues` or `jam-vamp`.
- No vocal: `instrumental`.
