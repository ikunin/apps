"""The `lingo` command line: argument parsing and printing only; every decision is in the modules it calls."""
import argparse
import datetime
import json
import os
import sys

from . import compliance, config, gate, inventory, lock as locks, report, strings_tool, termbase, translate, vendor, xcstrings_tool
from .adapters import android
from .limits import LimitsUnavailable


def _project(args):
    return config.load(args.project, args.config)


def _dump(data):
    print(json.dumps(data, ensure_ascii=False, indent=1))


def cmd_scan(args):
    project = _project(args)
    rows = inventory.scan(project.units(args.surface), project.source, project.languages,
                          locks.load(project.lock_path))
    if args.json:
        return _dump(rows)
    print(f"{'surface':<12}{'lang':<7}{'units':>6}{'done':>6}{'missing':>8}{'stale':>6}")
    for r in rows:
        print(f"{r['surface']:<12}{r['language']:<7}{r['units']:>6}{r['translated']:>6}{r['missing']:>8}{r['stale']:>6}")


def cmd_check(args):
    project = _project(args)
    try:
        table, extra = project.limits_table, []
    except LimitsUnavailable as error:
        table = {}
        extra = [{"severity": "error", "category": "length", "surface": "-", "key": "limits", "form": None,
                  "language": "-", "message": str(error)}]
    findings = extra + gate.run(project.units(args.surface), project.source, project.languages, project.terms(),
                                locks.load(project.lock_path), table, project.app,
                                project.allowed_words, project.no_terms, project.register,
                                project.quiet,
                                project.regional, project.absent) + _android_findings(project)
    if args.json:
        _dump(findings)
    else:
        print("\n".join(report.render(findings, 0 if args.all else 20)))
    return 1 if report.failed(findings) else 0


def _android_findings(project):
    """lingo.yml's Android exports: what cannot be converted, and a generated file present but out of date."""
    if not project.android:
        return []
    pairs, problems = android.outputs(project)
    old = [p for p in android.stale(pairs) if os.path.isdir(os.path.dirname(p))]
    return [{"severity": "error", "category": "android", "surface": "android", "key": key, "form": None,
             "language": "-", "message": message}
            for key, message in [("convert", p) for p in problems] +
            [(os.path.relpath(p, project.root), "out of date: run `lingo android`") for p in old]]


def cmd_export(args):
    """Every unit's current text, read-only: {"units": [{surface, key, language, form, text}]} (merge's shape), and
    "verbatim": {language: [source text a translation keeps as written]} (proper names, terms decided as the source)."""
    project = _project(args)
    languages = [l for l in [*project.languages, *project.regional] if not args.lang or l in args.lang]
    _dump({"units": [{"surface": u.surface, "key": u.key, "language": u.language, "form": u.form, "text": u.text}
                     for u in project.units(args.surface) if not args.lang or u.language in args.lang],
           "verbatim": compliance.verbatim(gate.own(project.terms(), project.app), languages)})


def cmd_android(args):
    project = _project(args)
    if not project.android:
        sys.exit("lingo: no `android:` exports in lingo.yml")
    pairs, problems = android.outputs(project)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    if args.check:
        old = android.stale(pairs)
        print("\n".join(os.path.relpath(p, project.root) for p in old) or "up to date")
        return 1 if old else 0
    android.write(pairs)
    print(f"{len(pairs)} files written")


def cmd_extract(args):
    project = _project(args)
    found = inventory.candidates([u for u in project.units() if u.language == project.source], project.terms())
    if args.json:
        return _dump(found[:args.limit])
    for c in found[:args.limit]:
        print(f"{c['count']:>4}  {c['kind']:<7}{c['candidate']}   ({', '.join(c['seen'])})")


def cmd_show(args):
    terms = _project(args).terms() if args.project_terms else termbase.load([])
    if args.id:
        if args.id not in terms:
            sys.exit(f"no term {args.id!r}")
        return _dump(terms[args.id])
    for term in terms.values():
        decided = ", ".join(f"{lang}:{d.get('status')}" for lang, d in sorted(term["languages"].items()))
        print(f"{term['id']:<24}{term['kind']:<17}{term['source']:<24}{decided}")


def _decision(args):
    return {"text": args.text, "status": args.status, "visible": args.visible, "gender": args.gender,
            "forms": dict(f.split("=", 1) for f in args.form), "rejected": args.reject,
            "evidence": [{"url": u, "note": args.note or ""} for u in args.evidence] or
                        ([{"note": args.note}] if args.note else []),
            "by": args.by, "on": args.on or datetime.date.today().isoformat()}


def cmd_set(args):
    project = _project(args)
    layer = args.layer or project.termbase_paths[-1]
    base = {"source": args.source, "kind": args.kind} if args.source else None
    if base is None and args.id not in project.terms():
        sys.exit(f"{args.id!r} is in no layer: give --source and --kind to create it")
    termbase.record(layer, args.id, args.lang, _decision(args), base)
    project.terms()  # the merged termbase must still validate
    print(f"{args.id} {args.lang}: {args.status} {args.text!r} → {layer}")


def cmd_impact(args):
    project = _project(args)
    units, languages = project.units(), [lang for lang in project.languages if lang != project.source]
    if args.term:
        terms = project.terms()
        if args.term not in terms:
            sys.exit(f"no term {args.term!r}")
        rows = inventory.impact_term(units, terms, args.term, project.source, languages)
    else:
        rows = inventory.impact_source(units, args.source, project.source, languages)
    if args.json:
        return _dump(rows)
    for r in rows:
        text = r["text"] if len(r["text"]) <= 70 else r["text"][:67] + "…"
        print(f"  {r['status']:<12}{r['surface']}: {r['language']}: {r['key'][:50]!r}  {text!r}")
    print(f"{sum(r['status'] != 'ok' for r in rows)} of {len(rows)} must change")


def cmd_batch(args):
    project = _project(args)
    _dump(translate.batch(project, args.lang, project.terms(), locks.load(project.lock_path), args.surface,
                          args.include_aso, args.all))


def cmd_merge(args):
    project = _project(args)
    payload = json.load(sys.stdin)
    entries = payload.get("units", []) if isinstance(payload, dict) else payload
    problems = translate.merge(project, args.lang, entries, project.terms(), locks.load(project.lock_path))
    for problem in problems:
        print("  ✗", problem, file=sys.stderr)
    if problems:
        sys.exit(f"{len(problems)} problem(s); nothing written")
    print(f"{args.lang}: {len(entries)} unit(s) merged, lock updated")


def cmd_lock(args):
    """Baseline: accept every present translation against today's source (adopting lingo on a translated app)."""
    project = _project(args)
    lock, index = locks.load(project.lock_path), gate.Index(project.units(), project.source)
    count = 0
    for unit in project.units():
        reference = index.reference(unit)
        if unit.language != project.source and reference and (args.force or locks.accepted_hash(
                lock, unit.surface, unit.key, unit.language, unit.form) is None):
            locks.accept(lock, unit.surface, unit.key, unit.language, reference.text, unit.form)
            count += 1
    locks.save(project.lock_path, lock)
    print(f"{count} translation(s) recorded in {project.lock_path}")


SURFACES = "a surface of lingo.yml; repeat it for several, leave it out for all"


def _parser():
    p = argparse.ArgumentParser(prog="lingo", description="Terms before text: one gate over every surface.")
    p.add_argument("--project", default=".", help="project folder (default: here)")
    p.add_argument("--config", help="lingo.yml (default: <project>/l10n/lingo.yml)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--surface", action="append", help=SURFACES)
    s.add_argument("--json", action="store_true")
    s.set_defaults(run=cmd_scan)
    s = sub.add_parser("check")
    s.add_argument("--surface", action="append", help=SURFACES)
    s.add_argument("--all", action="store_true", help="every finding, not 20 per group")
    s.add_argument("--json", action="store_true")
    s.set_defaults(run=cmd_check)
    terms = sub.add_parser("terms").add_subparsers(dest="action", required=True)
    s = terms.add_parser("extract")
    s.add_argument("--limit", type=int, default=60)
    s.add_argument("--json", action="store_true")
    s.set_defaults(run=cmd_extract)
    s = terms.add_parser("show")
    s.add_argument("id", nargs="?")
    s.add_argument("--builtin", dest="project_terms", action="store_false", help="lingo's own layers only")
    s.set_defaults(run=cmd_show)
    s = terms.add_parser("set")
    s.add_argument("id")
    s.add_argument("lang")
    s.add_argument("--text", required=True)
    s.add_argument("--status", required=True, choices=sorted(termbase.STATUSES))
    s.add_argument("--evidence", action="append", default=[], help="a URL (repeat)")
    s.add_argument("--note")
    s.add_argument("--by", required=True)
    s.add_argument("--on")
    s.add_argument("--visible", action="store_true")
    s.add_argument("--gender")
    s.add_argument("--form", action="append", default=[], help="case=form (repeat)")
    s.add_argument("--reject", action="append", default=[], help="a rejected variant (repeat)")
    s.add_argument("--source", help="source text, when the id is new")
    s.add_argument("--kind", choices=sorted(termbase.KINDS))
    s.add_argument("--layer", help="layer file to write (default: the project's termbase)")
    s.set_defaults(run=cmd_set)
    s = sub.add_parser("impact")
    group = s.add_mutually_exclusive_group(required=True)
    group.add_argument("--term")
    group.add_argument("--source")
    s.add_argument("--json", action="store_true")
    s.set_defaults(run=cmd_impact)
    work = sub.add_parser("translate").add_subparsers(dest="action", required=True)
    s = work.add_parser("batch")
    s.add_argument("--lang", required=True)
    s.add_argument("--surface", action="append", help=SURFACES)
    s.add_argument("--include-aso", action="store_true", help="also keywords/subtitle/promo (normally the ASO skill's)")
    s.add_argument("--all", action="store_true", help="every unit, not only those needing work")
    s.set_defaults(run=cmd_batch)
    s = work.add_parser("merge")
    s.add_argument("--lang", required=True)
    s.set_defaults(run=cmd_merge)
    s = sub.add_parser("lock", help="record today's sources for every present translation (adoption baseline)")
    s.add_argument("--force", action="store_true")
    s.set_defaults(run=cmd_lock)
    s = sub.add_parser("export", help="print every unit's current text as JSON (read-only)")
    s.add_argument("--lang", action="append", help="a language (the source too); repeat, or leave out for all")
    s.add_argument("--surface", action="append", help=SURFACES)
    s.set_defaults(run=cmd_export)
    s = sub.add_parser("android", help="write lingo.yml's Android exports (strings.xml, json tables) from the catalogues")
    s.add_argument("--check", action="store_true", help="only list files that are out of date (exit 1)")
    s.set_defaults(run=cmd_android)
    s = sub.add_parser("vendor", help="copy this lingo (committed files, limits snapshot) into APP/vendor/lingo")
    s.add_argument("app")
    s.set_defaults(run=cmd_vendor)
    return p


def cmd_vendor(args):
    print(f"vendor/lingo at {vendor.copy(args.app)}")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    refused = vendor.guard()
    if refused:
        sys.exit(f"lingo: {refused}")
    if argv[:1] == ["xcstrings"]:
        return xcstrings_tool.main(argv[1:])
    if argv[:1] == ["strings"]:
        return strings_tool.main(argv[1:])
    args = _parser().parse_args(argv)
    try:
        return args.run(args) or 0
    except (config.ConfigError, termbase.TermbaseError, LimitsUnavailable, vendor.VendorError, android.ExportError) as error:
        sys.exit(f"lingo: {error}")
