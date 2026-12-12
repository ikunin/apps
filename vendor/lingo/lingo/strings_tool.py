"""`lingo strings check`: an app's `.lproj` tables against each other and against the text its Swift code shows.

    lingo strings check --resources DIR [--table Localizable] [--development Base] [--languages de,el,…]
                        [--sources DIR]... [--skip-computed] [--extra] [--keys-json FILE|-]

With `--development`, that table is the contract: every language carries exactly its keys (`--extra` also fails a
key it no longer has: a reworded source leaves the old translation behind), and every key the code asks for must be
in it. Without one, the keys are the English sentences the code writes (`en.lproj` may stay sparse), and every
language must answer each of them. `--keys-json` adds keys the code computes from data, `{key: where}`.
Exit 0 when every language is complete, 1 otherwise. Moved from SpeedyCards and tappymusic `check_localization.py`.
"""
import argparse
import glob
import json
import os
import plistlib
import sys

from . import swiftscan
from .adapters.strings import parse, unescape


def read_table(path):
    """{key: value} of one `.strings` file (UTF-8, or UTF-16 as Apple allows), or None when there is none."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("utf-16")
    return {key: value for key, value, _, _ in parse(text.lstrip("﻿"), path)}


def answered(directory, table):
    """The keys a language answers and its blank values: a `.stringsdict` entry counts as an answer too."""
    values = read_table(os.path.join(directory, f"{table}.strings"))
    plural = os.path.join(directory, f"{table}.stringsdict")
    if values is None and not os.path.exists(plural):
        return None, []
    keys = set(values or {})
    if os.path.exists(plural):
        with open(plural, "rb") as handle:
            keys |= set(plistlib.load(handle))
    return keys, sorted(k for k, v in (values or {}).items() if not v.strip())


def used_keys(sources, skip_computed):
    """{key: {file}} of every literal the code localizes, as a table writes it."""
    found = {}
    for root in sources:
        for path in sorted(glob.glob(os.path.join(root, "**", "*.swift"), recursive=True)):
            with open(path, encoding="utf-8", errors="replace") as handle:
                for literal in swiftscan.scan(handle.read()):
                    if not (skip_computed and swiftscan.computed(literal)):
                        found.setdefault(unescape(literal), set()).add(os.path.basename(path))
    return found


def _arguments(argv):
    p = argparse.ArgumentParser(prog="lingo strings check")
    p.add_argument("--resources", required=True)
    p.add_argument("--table", default="Localizable")
    p.add_argument("--development")
    p.add_argument("--languages", help="comma-separated; default: every .lproj but the development one and en")
    p.add_argument("--sources", action="append", default=[])
    p.add_argument("--skip-computed", action="store_true")
    p.add_argument("--extra", action="store_true")
    p.add_argument("--keys-json")
    return p.parse_args(argv)


def _languages(args):
    if args.languages:
        return args.languages.split(",")
    names = [os.path.basename(p)[:-len(".lproj")] for p in glob.glob(os.path.join(args.resources, "*.lproj"))]
    return sorted(n for n in names if n not in (args.development, "en", "Base"))


def _list(label, keys, limit, used=None):
    for key in keys[:limit]:
        print(f"         {label}{key!r}" + (f"  ({', '.join(sorted(used[key]))})" if used else ""))


def _language(args, language, contract, used):
    """Problems of one language: printed; True when it fails."""
    keys, blank = answered(os.path.join(args.resources, f"{language}.lproj"), args.table)
    if keys is None:
        print(f"  FAIL {language}: no {args.table}.strings")
        return True
    if contract is not None:
        missing = sorted(set(contract) - keys)
        extra = sorted(keys - set(contract)) if args.extra else []
    else:
        missing, extra = sorted(k for k in used if not swiftscan.satisfies(k, keys)), []
    if not (missing or extra or blank):
        print(f"  ok   {language}: {len(keys)} keys")
        return False
    print(f"  FAIL {language}: {len(missing)} missing, {len(extra)} extra, {len(blank)} blank")
    _list("missing ", missing, 10 if contract is not None else len(missing), None if contract is not None else used)
    _list("extra   ", extra, 10)
    _list("blank   ", blank, 10)
    return True


def check(argv):
    args = _arguments(argv)
    used = used_keys(args.sources, args.skip_computed)
    if args.keys_json:
        with (sys.stdin if args.keys_json == "-" else open(args.keys_json, encoding="utf-8")) as handle:
            used.update({key: {where} for key, where in json.load(handle).items()})
    contract = None
    if args.development:
        contract = read_table(os.path.join(args.resources, f"{args.development}.lproj", f"{args.table}.strings"))
        if not contract:
            sys.exit(f"localization: no development table {args.development}.lproj/{args.table}.strings")
    languages = _languages(args)
    if not languages or (contract is None and not used):
        sys.exit("localization: found no strings or no languages (wrong directory?)")
    print(f"Localization ({len(contract if contract is not None else used)} keys, {len(languages)} languages)")
    failed = [language for language in languages if _language(args, language, contract, used)]
    if contract is not None:
        unknown = sorted(k for k in used if not swiftscan.satisfies(k, set(contract)))
        if unknown:
            print(f"\n  FAIL code asks for {len(unknown)} key(s) no table defines:")
            _list("", unknown, len(unknown), used)
            failed.append("sources")
        else:
            print(f"\n  ok   all {len(used)} keys used in code are defined")
    unreadable = sorted(k for k in used if swiftscan.matcher(k) is None)
    if unreadable:
        print(f"\n  note  {len(unreadable)} string(s) too nested to verify:")
        _list("", unreadable, len(unreadable))
    if failed:
        print(f"\n{len(failed)} problem area(s): {', '.join(failed)}")
        sys.exit(1)
    print("\nall languages complete.")


def main(argv):
    if argv[:1] != ["check"]:
        sys.exit(__doc__)
    check(argv[1:])
