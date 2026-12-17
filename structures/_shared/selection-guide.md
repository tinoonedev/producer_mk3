# Selecting a structure

How the producer agent goes from a vague idea to a proposed structure and BPM.

## 1. Intake: four questions, no more

Ask only what the brief has not already said.

1. **Mood and energy.** Quiet and sad, angry, hypnotic, epic, playful?
2. **Length and tempo.** Radio-length (about 3 to 4 minutes), short and sharp, or long and immersive? Slow, mid, fast?
3. **The voice.** Whisper-to-scream, belting, half-spoken, tender?
4. **References.** Which of the lanes in this folder (or which bands) does the user want to sound near?

## 2. Map the brief to a lane

| If the brief says | Start with |
| --- | --- |
| earnest, anthemic, builds to a big chorus | `pearl-jam` |
| raw, short, quiet-then-loud, punk | `nirvana` |
| heavy, dark, odd time, riff-driven | `soundgarden` |
| groove, powerful voice, big chorus, power ballad | `audioslave` |
| anxious, atmospheric, loops, cinematic, experimental | `radiohead` |
| slow, spacey, epic, long solo | `pink-floyd` |
| crowd anthem, ska, bluesy rock nacional, 12/8 ballad | `patricio-rey` |
| sparse, hypnotic, dub, bass-led, post-punk | `sumo` |
| jam, jazzy harmony, poetic ballad, psychedelic groove | `spinetta-y-los-socios-del-desierto` |

For a search by genre, see [genre-index.md](genre-index.md). By form (12-bar blues, loop-build, through-composed and so on), see [forms-primer.md](forms-primer.md). By tempo or length, see [by-tempo-and-length.md](by-tempo-and-length.md). The machine-readable list is [../index.json](../index.json).

## 3. Propose two options, recommend one

- Name two structures (they can come from different lanes) and recommend one.
- For each, give: BPM (a single number inside the range), meter, total bars, approximate length, the energy curve in one line, and one sentence on why it fits the brief.
- Explain the BPM choice in terms of the singer's phrasing and the groove, not just the range.
- Say which sections carry the emotional peak.
- Then stop and let the user decide. Adjustments are normal: bar counts, section order, adding or dropping a solo, a longer intro.

## 4. After approval

1. Write the song sheet (key, BPM, chords, sections, energy). See [section-vocabulary.md](section-vocabulary.md) for the field mapping.
2. Create instruments one at a time following [arrangement-rules.md](arrangement-rules.md) and the lane README.
3. After each instrument, ask the user to listen and adjust before the next one.

## 5. Blending lanes

A user may want, for example, Sumo's dub groove with a Pearl Jam chorus. Take the structure from one lane, say which parts you borrow from the other, and keep the energy curve valid. Do not stack more than two lanes.

## 6. When nothing fits

Say so. Take the closest structure, name what is different, and offer a custom structure built from the same vocabulary. Add it to the library afterwards only if the user approves.
