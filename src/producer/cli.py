"""Command line: producer validate | list | export."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from producer.catalog import describe, load_catalog, propose
from producer.drumkit import (
    DEFAULT_INDEX,
    DEFAULT_KIT_DIR,
    KitError,
    build_index,
    list_entries,
    load_index,
    save_index,
)
from producer.drumpicks import DrumChoices
from producer.export import export_song
from producer.feel import build_profile, load_profile, save_profile
from producer.finalize import FinalizeError, finalize_song
from producer.generate import ORDER, OrderError, write_instrument
from producer.importplan import ImportPlanError, build_plan, write_plan
from producer.sanity import check_song
from producer.schema import SongError, load_song
from producer.sheet import new_song
from producer.validate import validate_library


def _library_dirs(library: Path) -> list[Path]:
    return sorted(p for p in library.iterdir() if p.is_dir() and not p.name.startswith("."))


def _cmd_validate(args: argparse.Namespace) -> int:
    library = Path(args.library)
    if not library.is_dir():
        print(f"error: no such library folder: {library}", file=sys.stderr)
        return 1
    results = validate_library(library)
    failed = False
    for name, errors in results.items():
        if errors:
            failed = True
            print(f"FAIL {name}")
            for error in errors:
                print(f"     {error}")
        else:
            print(f"ok   {name}")
    return 1 if failed else 0


def _cmd_list(args: argparse.Namespace) -> int:
    library = Path(args.library)
    if not library.is_dir():
        print(f"error: no such library folder: {library}", file=sys.stderr)
        return 1
    for song_dir in _library_dirs(library):
        try:
            song = load_song(song_dir / "song.json")
        except SongError as exc:
            print(f"{song_dir.name}\tunreadable: {exc}")
            continue
        print(
            f"{song.id}\t{song.bpm} bpm\t{song.key} {song.mode}\t"
            f"{song.total_bars} bars\t{song.reference_lane}"
        )
    return 0


def _cmd_export(args: argparse.Namespace) -> int:
    song_dir = Path(args.library) / args.slug
    if not song_dir.is_dir():
        print(f"error: no such song: {song_dir}", file=sys.stderr)
        return 1
    try:
        written = export_song(song_dir, Path(args.out))
    except (FileExistsError, FileNotFoundError, SongError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for path in written:
        print(path)
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    song_dir = Path(args.song_dir)
    if not (song_dir / "song.json").is_file():
        print(f"error: no song.json in {song_dir}", file=sys.stderr)
        return 1
    failures = check_song(song_dir)
    for failure in failures:
        print(f"FAIL {failure}")
    if not failures:
        print("ok")
    return 1 if failures else 0


def _cmd_propose(args: argparse.Namespace) -> int:
    library = Path(args.library)
    if not library.is_dir():
        print(f"error: no such library folder: {library}", file=sys.stderr)
        return 1
    try:
        proposal = propose(
            load_catalog(library), args.style, bpm=args.bpm, key=args.key, mode=args.mode
        )
    except ValueError as exc:  # NoMatchError and bad key names
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(describe(proposal))
    return 0


def _cmd_new(args: argparse.Namespace) -> int:
    library = Path(args.library)
    if not library.is_dir():
        print(f"error: no such library folder: {library}", file=sys.stderr)
        return 1
    try:
        proposal = propose(
            load_catalog(library), args.style, bpm=args.bpm, key=args.key, mode=args.mode
        )
        folder = new_song(
            proposal, Path(args.songs_dir), args.slug, title=args.title, seed=args.seed
        )
    except (ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"created {folder}")
    print(describe(proposal))
    return 0


def _cmd_feel_build(args: argparse.Namespace) -> int:
    grooves = Path(args.grooves_dir)
    out = Path(args.out)
    if not grooves.is_dir():
        print(f"error: no such folder: {grooves}", file=sys.stderr)
        return 1
    if out.exists():
        print(f"error: {out} already exists; choose another --out", file=sys.stderr)
        return 1
    profile = build_profile(grooves)
    if not profile["files"]:
        print(f"error: no MIDI files found under {grooves}", file=sys.stderr)
        return 1
    save_profile(profile, out)
    print(f"read {profile['files']} files, wrote {out}")
    for voice, classes in profile["voices"].items():
        for cls, cell in classes.items():
            off, vel = cell["offset_beats"], cell["velocity"]
            print(
                f"  {voice:6} {cls:9} n={cell['n']:6} "
                f"offset {off['mean']:+.4f} sd {off['sd']:.4f} beat; "
                f"velocity {vel['mean']:.0f} sd {vel['sd']:.0f}"
            )
    return 0


def _key_value(items: list[str] | None, flag: str) -> dict[str, str]:
    """Parse repeated KEY=ID options."""
    found: dict[str, str] = {}
    for item in items or []:
        key, sep, value = item.partition("=")
        if not sep or not key or not value:
            raise ValueError(f"{flag} needs KEY=ID, got {item!r}")
        found[key] = value
    return found


def _variants(items: list[str] | None) -> dict[str, int]:
    """Parse repeated --variant [KEY=]N options; a bare N means every section."""
    found: dict[str, int] = {}
    for item in items or []:
        key, sep, number = item.rpartition("=")
        key = key if sep else "*"
        if not key or not number.isdigit():
            raise ValueError(f"--variant needs N or KEY=N with N a whole number, got {item!r}")
        found[key] = int(number)
    return found


def _drum_choices(args: argparse.Namespace, grooves: dict[str, str]) -> DrumChoices | None:
    """The drum picks from the command line, or None when no drum option was given."""
    only_drums = (args.fill, args.variant, args.no_fill, args.extended, args.kit_dir, args.drum_index)
    if not grooves and not any(only_drums):
        return None
    return DrumChoices(
        grooves=grooves,
        fills=_key_value(args.fill, "--fill"),
        variants=_variants(args.variant),
        no_fill=args.no_fill,
        extended=args.extended,
        kit_dir=Path(args.kit_dir) if args.kit_dir else None,
        index_path=Path(args.drum_index) if args.drum_index else None,
    )


def _cmd_write(args: argparse.Namespace) -> int:
    song_dir = Path(args.song_dir)
    try:
        choices: dict[str, str] = {}
        if args.pattern:
            choices["*"] = args.pattern
        choices.update(_key_value(args.section, "--section"))
        drums = None
        if args.instrument == "drums":
            drums = _drum_choices(args, choices)
        elif any((args.fill, args.variant, args.no_fill, args.extended, args.kit_dir, args.drum_index)):
            raise ValueError("--fill, --variant, --no-fill, --extended, --kit-dir and --drum-index are only for drums")
        files, warnings = write_instrument(
            song_dir, args.instrument, Path(args.library), redo=args.redo,
            guitar_patterns=(choices or None) if args.instrument != "drums" else None,
            patterns_dir=Path(args.patterns_dir), drums=drums,
        )
    except (OrderError, ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for path in files:
        print(path)
    for warning in warnings:
        print(f"warning: {warning}")
    return 0


def _cmd_drum_index(args: argparse.Namespace) -> int:
    try:
        index = build_index(Path(args.kit_dir))
        save_index(index, Path(args.out))
    except (KitError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    entries = index["entries"]
    grooves = sum(1 for e in entries if e["kind"] == "groove")
    safe = sum(1 for e in entries if e["pad_safe"])
    print(
        f"indexed {len(entries)} files ({grooves} grooves, {len(entries) - grooves} fills, "
        f"{safe} use only pads 36 to 51); skipped {len(index['skipped'])}; wrote {args.out}"
    )
    return 0


def _cmd_drums_list(args: argparse.Namespace) -> int:
    try:
        index = load_index(Path(args.index))
    except KitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    found = list_entries(
        index, style=args.style, bpm=args.bpm, energy=args.energy, kind=args.kind,
        meter=args.meter, extended=args.extended, any_tempo=args.any_tempo,
    )[: args.limit]
    for e in found:
        tag = "" if e["pad_safe"] else "  extended"
        print(f"{e['id']:26} {e['kind']:6} {e['style']:16} {e['bpm']:>3} bpm {e['bars']} bar  {e['label']}{tag}")
    if not found:
        print("no patterns match; try --any-tempo or --extended", file=sys.stderr)
    elif any(not e["pad_safe"] for e in found):
        print("warning: 'extended' files use notes outside pads 36 to 51; where they land in Maschine is unverified", file=sys.stderr)
    return 0


def _cmd_finalize(args: argparse.Namespace) -> int:
    out = Path(args.out)
    try:
        files = finalize_song(Path(args.song_dir), out, load_profile(), looseness=args.looseness)
    except (FinalizeError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(files)} MIDI files, the song sheet and the setup sheet to {out}")
    return 0


def _cmd_import_plan(args: argparse.Namespace) -> int:
    finalized = Path(args.finalized)
    try:
        plan = build_plan(Path(args.song_dir), finalized)
        path = finalized / f"{plan['slug']}-import-plan.json"
        write_plan(plan, path)
    except (ImportPlanError, ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(plan['steps'])} steps to {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="producer")
    sub = parser.add_subparsers(dest="command", required=True)

    p_propose = sub.add_parser("propose", help="propose a structure, BPM and key for a style")
    p_propose.add_argument("style", nargs="*", help="style words, e.g. ballad 90s")
    p_propose.add_argument("--bpm", type=int)
    p_propose.add_argument("--key")
    p_propose.add_argument("--mode", choices=["major", "minor"])
    p_propose.add_argument("--library", default="library")
    p_propose.set_defaults(func=_cmd_propose)

    p_new = sub.add_parser("new", help="start a new song folder from a proposal")
    p_new.add_argument("slug")
    p_new.add_argument("--style", nargs="+", default=[], help="style words, e.g. ballad 90s")
    p_new.add_argument("--bpm", type=int)
    p_new.add_argument("--key")
    p_new.add_argument("--mode", choices=["major", "minor"])
    p_new.add_argument("--seed", type=int, default=0)
    p_new.add_argument("--title")
    p_new.add_argument("--songs-dir", default="songs")
    p_new.add_argument("--library", default="library")
    p_new.set_defaults(func=_cmd_new)

    p_feel = sub.add_parser("feel-build", help="measure human drum feel from a folder of grooves")
    p_feel.add_argument("grooves_dir")
    p_feel.add_argument("--out", required=True)
    p_feel.set_defaults(func=_cmd_feel_build)

    p_write = sub.add_parser("write", help="write one instrument for every section of a song")
    p_write.add_argument("instrument", choices=ORDER)
    p_write.add_argument("song_dir")
    p_write.add_argument("--library", default="library")
    p_write.add_argument("--redo", action="store_true", help="write a new take of this instrument")
    p_write.add_argument("--pattern", help="guitar or drums: a pattern id for every section the reference plays")
    p_write.add_argument(
        "--section", action="append", metavar="KEY=ID",
        help="guitar or drums: a pattern id for one section (repeatable; beats --pattern)",
    )
    p_write.add_argument("--patterns-dir", default="patterns/guitar")
    p_write.add_argument("--fill", action="append", metavar="KEY=ID", help="drums only: a kit fill for one section")
    p_write.add_argument("--variant", action="append", metavar="[KEY=]N", help="drums only: variant number, for one section or all")
    p_write.add_argument("--no-fill", action="store_true", help="drums only: no fills")
    p_write.add_argument("--extended", action="store_true", help="drums only: allow kit files that use notes outside pads 36 to 51")
    p_write.add_argument("--kit-dir", help=f"drums only: the kit's MIDI Files folder (default {DEFAULT_KIT_DIR})")
    p_write.add_argument("--drum-index", help=f"drums only: the drum index (default {DEFAULT_INDEX})")
    p_write.set_defaults(func=_cmd_write)

    p_dindex = sub.add_parser("drum-index", help="index the Abbey Road kit's MIDI in place (copies nothing)")
    p_dindex.add_argument("--kit-dir", default=str(DEFAULT_KIT_DIR))
    p_dindex.add_argument("--out", default=str(DEFAULT_INDEX))
    p_dindex.set_defaults(func=_cmd_drum_index)

    p_drums = sub.add_parser("drums", help="browse the indexed kit patterns")
    drums_sub = p_drums.add_subparsers(dest="drums_command", required=True)
    p_dlist = drums_sub.add_parser("list", help="list grooves and fills, best match first")
    p_dlist.add_argument("--index", default=str(DEFAULT_INDEX))
    p_dlist.add_argument("--style")
    p_dlist.add_argument("--bpm", type=int, help="song tempo: keeps patterns within 15 percent")
    p_dlist.add_argument("--energy", type=int, help="section energy 1 to 5: ranks by density")
    p_dlist.add_argument("--kind", choices=["groove", "fill"])
    p_dlist.add_argument("--meter", type=int, help="beats per bar")
    p_dlist.add_argument("--extended", action="store_true", help="include files that use notes outside pads 36 to 51")
    p_dlist.add_argument("--any-tempo", action="store_true")
    p_dlist.add_argument("--limit", type=int, default=40)
    p_dlist.set_defaults(func=_cmd_drums_list)

    p_final = sub.add_parser("finalize", help="humanize a song and write named files plus a setup sheet")
    p_final.add_argument("song_dir")
    p_final.add_argument("--out", required=True)
    p_final.add_argument("--looseness", type=float, default=0.6)
    p_final.set_defaults(func=_cmd_finalize)

    p_plan = sub.add_parser("import-plan", help="write the ordered Maschine import steps for a finalized song")
    p_plan.add_argument("song_dir")
    p_plan.add_argument("--finalized", required=True, help="the folder `finalize` wrote")
    p_plan.set_defaults(func=_cmd_import_plan)

    p_check = sub.add_parser("check", help="validate and musically check one song folder")
    p_check.add_argument("song_dir")
    p_check.set_defaults(func=_cmd_check)

    p_validate = sub.add_parser("validate", help="check every song in the library")
    p_validate.add_argument("library", nargs="?", default="library")
    p_validate.set_defaults(func=_cmd_validate)

    p_list = sub.add_parser("list", help="list the songs in the library")
    p_list.add_argument("library", nargs="?", default="library")
    p_list.set_defaults(func=_cmd_list)

    p_export = sub.add_parser("export", help="export one song as named MIDI files")
    p_export.add_argument("slug")
    p_export.add_argument("--out", required=True)
    p_export.add_argument("--library", default="library")
    p_export.set_defaults(func=_cmd_export)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
