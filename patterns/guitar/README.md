# Guitar phrase library

28 patterns, each as a **4 bar** and an **8 bar** phrase: 56 MIDI files. 9 arpeggios, 9 strums, 10 riffs. `index.json` lists every file with its meter, grid, tags, notes and file paths.

```
arpeggios/4-bar/<id>.mid    arpeggios/8-bar/<id>.mid
strums/4-bar/<id>.mid       strums/8-bar/<id>.mid
riffs/4-bar/<id>.mid        riffs/8-bar/<id>.mid
```

## What these are

Archetypes any guitarist knows, written as original MIDI. They are not transcriptions and follow no recording (rule 3). Take the feel and form, then write the song's own notes. Do not paste one in as the part.

## Where the notes go

| Rule | Value |
| --- | --- |
| Resolution | 480 ticks per beat, 120 bpm in the file (the song's tempo replaces it) |
| Position | On the pattern's grid: 240 ticks (eighths), 120 (sixteenths), 160 (triplets), 480 (quarters). No feel offset, no strum spread: the engine applies feel at finalize |
| 4 bar chords | Am, F, C, G (one per bar) |
| 8 bar chords | Am, F, C, G, Am, F, G, Am |
| Chord change | On the bar line. Every note is released 10 ticks before it, because Electric Mint does not process overlapping chords |
| Voicings | Am 45 52 57 60 64, F 41 48 53 57 60, C 48 55 60 64 67, G 43 50 55 59 62 (slots: root, fifth, three treble strings) |
| 3/4 | `reverse-roll` and `waltz` only |

## How long and how loud

| Part | Duration | Velocity |
| --- | --- | --- |
| Arpeggio notes | Ring until the next chord, or until the same string is struck again (cut 10 ticks short) | Bass strings 94, bar start 104. Treble 76 on a beat, 68 off it |
| Down strokes | All five strings, ring to the next stroke | Accent `D` 104, soft `d` 84 |
| Up strokes | Top three strings only | `U` 74, soft `u` 66 |
| Chops | Half a grid step, top three strings | 92 |
| Palm-mute riffs | 0.8 of a grid step (short, staccato) | Beat 1 108 to 110, others 78 to 92 |
| Open riffs | 0.9 to 1.9 steps, or held to the chord change | 84 to 110 |
| Bars 5 to 8 (8 bar only) | Same | 8 louder than bars 1 to 4 |
| Last bar (fill) | Last beat replaced | Crescendo into the loop point |

## The fills (last bar of every phrase)

- **Arpeggios:** the last beat climbs the treble strings, each note 6 louder than the one before.
- **Strums:** the last beat becomes accented downs (`D D` or `D u D D`), so the loop lands on beat 1.
- **Riffs:** `chug` replaces the last beat with four sixteenths rising 84, 92, 100, 110. `scale` plays four falling pentatonic notes instead (pentatonic-descent, pedal-descent). `anthem-held` has no fill.

## Riffs and chords

Riffs are written on A and moved to each chord's root: Am 0, F down 4, C up 3, G down 2 semitones. A one bar riff moves every bar. A two bar riff (`pentatonic-descent`, `anthem-held`) moves every two bars, using the chord at the start of each pair (Am, C in 4 bars; Am, C, Am, G in 8 bars). If a shift would drop a note below MIDI 40 it goes up an octave.

## Limits

- Pattern-engine guitars (Strummed Acoustic, Electric Storm, Electric Mint) ignore velocity. NI's Electric Mint manual says so. The accents here are intent only; keyswitches and the pitch wheel do the real shaping.
- Those instruments run their own patterns from held chords and keyswitches. These files are literal notes, so they show where and how long to hold chords, but they do not drive the instruments' own strum patterns.
- The research gave principles, not numbers. The velocity, length and fill values are authored conventions, not measured ones.
- Nothing here has been heard or tried in Maschine. The check covers length, range, tempo, meter, overlap and clean chord changes.

## Using them in a song

```sh
producer write guitar songs/my-song --pattern pop-rock                       # every section the reference plays guitar in
producer write guitar songs/my-song --section verse-a=forward-roll --section chorus-a=palm-mute-eighths
```

- `--section KEY=ID` beats `--pattern`, and is written even where the reference has no guitar. Sections with no choice still come from the reference song.
- A section must be 4, 8, 12, 16 ... bars. An 8 bar phrase is used when the length divides by 8, otherwise the 4 bar one, repeated to fill the section. Six-bar sections are refused.
- Each bar is moved onto the section's chord (root and major or minor third), with the voicing kept together and shifted by octaves into range. A two bar riff keeps the first chord of each pair of bars.
- The 3/4 patterns (`reverse-roll`, `waltz`) need a 3/4 song, and the 4/4 ones refuse a 3/4 song.
- The choice is recorded in `song.json` under `sheet.guitar_patterns`.
- No random variation is added. The same choice always writes the same notes.
- `producer check` still requires density to rise with energy, so match the pattern to the section. Sparse patterns: `anthem-held` about 4 notes a bar, arpeggios 8. Mid: `push-offbeats` 10, `palm-mute-eighths` 16. Dense: strums 20 to 35. A dense strum on every section is flagged.

## Rebuild

```sh
python tools/patterns/guitar_patterns.py          # rewrite and check
python tools/patterns/guitar_patterns.py --check  # check only
```

The first command removes any single-bar `.mid` files left in `arpeggios/`, `strums/` and `riffs/` from the first pass.

## Sources

- Arpeggios: [TrueFire](https://learn.truefire.com/fingerpicking-patterns-for-guitar), [Guitar Practice](https://guitar-practice.pages.dev/posts/fingerpicking-patterns-essential/), [JustinGuitar forum](https://community.justinguitar.com/t/old-faithful-picking-pattern/223239)
- Strums: [Wikipedia: Strum](https://en.wikipedia.org/wiki/Strum), [Guitar Chalk](https://www.guitarchalk.com/classic-rock-strumming-patterns/), [Guitar World](https://www.guitarworld.com/lessons/beginner-lessons/pendulum-strumming)
- Riffs: [Guitar World](https://www.guitarworld.com/lessons/learn-20-essential-rock-rhythm-guitar-styles), [MusicRadar](https://www.musicradar.com/news/learn-6-rhythm-guitar-styles-including-acdc-metallica-the-who-pantera-guns-n-roses-and-iron-maiden)
- MIDI programming: [Splice: make a MIDI guitar sound real](https://splice.com/blog/make-guitar-patterns), [Sound On Sound: realistic strumming](https://www.soundonsound.com/techniques/producing-realistic-guitar-strumming-effects-using-creatornotator)
- Instrument behaviour: [NI Electric Mint manual](https://docs.native-instruments.com/online-guides/electric-mint-manual/en/using-electric-mint)
