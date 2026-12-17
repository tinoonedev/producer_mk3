# Adding a structure or a lane

## A new structure in an existing lane

1. Copy `structure.template.json` to `<lane>/<id>.json`. The id starts with the lane's two-letter prefix.
2. Fill in the sections, a `family` (see `_shared/forms-primer.md`) and two or three `tips`. `total_bars` and `approx_minutes` must be consistent with the sections and the `structure` list (see the checks below).
3. Add a row and a section table to the lane's `README.md`, in the same format as the others.
4. Add the file to `index.json`, to the genre sections of `_shared/genre-index.md`, to `_shared/forms-primer.md` and to `_shared/by-tempo-and-length.md`.

## A new lane

1. Create `<lane>/` and copy the layout of an existing lane README (sections 1 to 6 and the checklist).
2. Describe the lane in your own words: how it is built (form, groove, energy), never what the notes are.
3. Mark how sure you are about the profile. If the lane comes from the user's own references, say they should confirm it by ear.
4. Add the lane to the table in `_shared/selection-guide.md` and to the top-level `README.md`.

## Checks (every structure)

- Every name in `structure` exists in `sections`.
- `bars` is a positive integer, `energy` is 1 to 5, and `instruments` uses only `drums`, `bass`, `keys`, `guitar`.
- `total_bars` equals the sum of `bars` over the `structure` list.
- There is at least a two-step spread in energy. The peak is 4 or 5, or 3 for a deliberately restrained structure.
- `bpm.min` is below `bpm.max` and both are from 40 to 220.
- No chords, riffs or melodies from any recording appear anywhere.
