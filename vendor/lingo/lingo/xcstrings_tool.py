"""`lingo xcstrings sync|merge|check`: GrandGamesKit's `Scripts/l10n.py`, same arguments and exit codes, so that
script can become a shim that calls this.

    lingo xcstrings sync  CATALOG STRINGSDATA_DIR...    add the keys the last build extracted; mark the vanished stale
    lingo xcstrings merge CATALOG LANGUAGE < table.json  merge one language's translations (refuses a bad one whole)
    lingo xcstrings check [--project project.yml] CATALOG... [--stringsdata DIR]...
"""
import json
import os
import re
import sys

from . import mechanics
from .adapters.xcstrings import expanded, extracted, load, put, save, source_text, source_values, values
from .languages import LANGUAGES, SOURCE


def sync(catalog_path, directories):
    found = extracted(directories)
    if not found:
        sys.exit(f"no .stringsdata under {directories}: build first")
    catalog = load(catalog_path)
    strings = catalog["strings"]
    added = [key for key in found if key not in strings]
    for key in added:
        strings[key] = {"comment": found[key]} if found[key] else {}
    stale = 0
    for key, entry in strings.items():
        if key in found:
            if entry.get("extractionState") == "stale":
                entry.pop("extractionState")
        elif entry.get("extractionState") != "manual":
            entry["extractionState"] = "stale"
            stale += 1
    save(catalog_path, catalog)
    print(f"{catalog_path}: {len(added)} added, {stale} stale, {len(strings)} keys")


def _resolve(strings, key):
    if key in strings:
        return key, None
    matches = [k for k in strings if k.startswith(key)]
    if len(matches) != 1:
        return None, f"no such key: {key!r}" if not matches else f"ambiguous prefix: {key!r}"
    return matches[0], None


def merge_problem(strings, key, value, language):
    """(resolved key, problem or None) for one entry of a merge table."""
    key, problem = _resolve(strings, key)
    if problem:
        return None, problem
    if strings[key].get("shouldTranslate") is False:
        return key, f"marked do-not-translate: {key!r}"
    forms = value if isinstance(value, dict) else {None: value}
    if language != SOURCE and None not in forms:
        missing = mechanics.missing_plurals(language, forms)
        if missing:
            return key, f"plural forms {missing} missing for {key!r}"
    bad = [v for f, v in forms.items() if not mechanics.intact(source_text(key, strings[key]), v, f)]
    if bad:
        return key, f"format specifiers {mechanics.specifiers(key)} -> {mechanics.specifiers(bad[0])} in {key!r}"
    return key, None


def merge(catalog_path, language, table):
    """`table` maps a key (or a unique prefix of a long one) to its translation: a string, or {"one": …, …}."""
    catalog = load(catalog_path)
    strings, problems, accepted = catalog["strings"], [], []
    for key, value in table.items():
        key, problem = merge_problem(strings, key, value, language)
        if problem:
            problems.append(problem)
        else:
            accepted.append((key, value))
    if problems:
        for problem in problems:
            print("  !", problem, file=sys.stderr)
        sys.exit(f"{len(problems)} problem(s); nothing written")
    for key, value in accepted:
        put(strings[key], language, value if isinstance(value, dict) else {None: value})
    save(catalog_path, catalog)
    translatable = [k for k, v in strings.items() if v.get("shouldTranslate") is not False]
    done = [k for k in translatable if language in strings[k].get("localizations", {})]
    print(f"{language}: {len(done)}/{len(translatable)} translated")


def compare_entry(where, key, entry, localization, language, problems):
    """One language of one key: its value held to the source, and each counted substitution's own words."""
    compare(where, source_values(key, entry), localization, language, problems)
    english = entry.get("localizations", {}).get(SOURCE, {})
    raw = [localization.get("stringUnit", {})] + [u.get("stringUnit", {}) for u in
                                                  localization.get("variations", {}).get("plural", {}).values()]
    used = "".join(u.get("value", "") for u in raw)  # one that writes the number itself needs no substitution
    for name, source_sub in sorted(english.get("substitutions", {}).items()):
        sub = localization.get("substitutions", {}).get(name)
        if f"%#@{name}@" not in used:
            continue
        if sub is None:
            problems.append(f"{where}: substitution {name!r} missing")
        else:
            compare(f"{where} [{name}]", values(source_sub), sub, language, problems)


def compare(where, source, localization, language, problems):
    found = {form: expanded(value, localization) for form, value in values(localization).items()}
    if None in source and None not in found:
        source = {form: source[None] for form in found}
    if None not in found:
        problems += [f"{where}: plural form {f!r} missing" for f in mechanics.missing_plurals(language, found)]
    for form, value in found.items():
        reference = source.get(form) or source.get("other") or next(iter(source.values()))
        problems += [f"{where}: {p}" for p in mechanics.problems(reference, value, language, form)]


def known_regions(path):
    regions, inside = [], False
    for line in open(path, encoding="utf-8"):
        inline = re.match(r"^\s*knownRegions:\s*\[(.*)\]\s*$", line)
        if inline:
            return [item.strip() for item in inline.group(1).split(",") if item.strip()]
        if re.match(r"^\s*knownRegions:\s*$", line):
            inside = True
            continue
        if inside:
            item = re.match(r"^\s+- (\S+)\s*$", line)
            if not item:
                break
            regions.append(item.group(1))
    return regions


def _arguments(argv):
    project, catalogs, stringsdata = None, [], []
    args = iter(argv)
    for arg in args:
        if arg == "--project":
            project = next(args)
        elif arg == "--stringsdata":
            stringsdata.append(next(args))
        else:
            catalogs.append(arg)
    return project, catalogs, stringsdata


def catalog_problems(path):
    problems, counted = [], 0
    strings = load(path)["strings"]
    for key, entry in sorted(strings.items()):
        if entry.get("shouldTranslate") is False or entry.get("extractionState") == "stale":
            continue
        localizations = entry.get("localizations", {})
        for language in LANGUAGES[1:]:
            where = f"{os.path.basename(path)}: {language}: {key!r}"
            if language not in localizations:
                problems.append(f"{where}: missing")
                continue
            compare_entry(where, key, entry, localizations[language], language, problems)
            counted += 1
    stale = [k for k, e in strings.items() if e.get("extractionState") == "stale"]
    if stale:
        problems.append(f"{path}: {len(stale)} stale keys (no longer in the code): {stale[:5]}")
    return problems, counted


def check(argv):
    project, catalogs, stringsdata = _arguments(argv)
    problems, counted = [], 0
    if project and sorted(known_regions(project)) != sorted(LANGUAGES):
        problems.append(f"{project}: knownRegions {known_regions(project)} are not the eleven {LANGUAGES}")
    for path in catalogs:
        found, n = catalog_problems(path)
        problems, counted = problems + found, counted + n
    if stringsdata:
        known = set().union(*(load(p)["strings"] for p in catalogs))
        problems += [f"{k!r} is in the code and in no catalogue: sync the catalogue (`lingo xcstrings sync`, or the app's make target)"
                     for k in sorted(set(extracted(stringsdata)) - known)]
    print(f"{len(catalogs)} catalogue(s), {len(LANGUAGES) - 1} languages, {counted} translations checked")
    # Anything else is listed before "missing", so thousands of those never hide a broken specifier.
    problems.sort(key=lambda problem: problem.endswith(": missing"))
    missing = sum(problem.endswith(": missing") for problem in problems)
    if missing:
        print(f"{missing} missing translations, {len(problems) - missing} other problems")
    if problems:
        for problem in problems[:80]:
            print("  ✗", problem)
        if len(problems) > 80:
            print(f"  … and {len(problems) - 80} more")
        sys.exit(f"\n{len(problems)} problems")
    print("Every string has a translation in every language.")


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    command, rest = argv[0], argv[1:]
    if command == "sync":
        sync(rest[0], rest[1:])
    elif command == "merge":
        merge(rest[0], rest[1], json.load(sys.stdin))
    elif command == "check":
        check(rest)
    else:
        sys.exit(__doc__)
