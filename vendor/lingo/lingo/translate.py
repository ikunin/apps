"""`lingo translate batch|merge`: hand a translator one language's work with its context and required terms, and
take the result back only when all of it passes (a bad batch is refused whole, nothing written)."""
import os
from collections import defaultdict

from . import compliance, gate, lock as locks, mechanics
from .languages import plural_forms

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def styleguide(language):
    path = os.path.join(HERE, "styleguides", f"{language}.md")
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


def _reference(sources, form):
    """The source unit a translated form is held to: the same form, else `other`, else the only one."""
    return sources.get(form) or sources.get("other") or next(iter(sources.values()))


def _grouped(units):
    """{(surface, key): {form: unit}}"""
    groups = defaultdict(dict)
    for unit in units:
        groups[(unit.surface, unit.key)][unit.form] = unit
    return groups


def _reasons(sources, targets, language, terms, lock, protected, no_terms=gate.NO_TERMS):
    if not targets:
        return ["missing"]
    reasons = []
    for form, target in targets.items():
        reference = _reference(sources, form)
        reasons += [f["message"] for f in gate.translation(target, reference, terms, lock, protected, no_terms)
                    if f["severity"] == "error"]
    if None not in targets and mechanics.missing_plurals(language, targets):
        reasons.append(f"plural forms {mechanics.missing_plurals(language, targets)} missing")
    return reasons


def _item(project, sources, targets, language, terms, reasons):
    first = next(iter(sources.values()))
    plural = None not in sources
    must, open_terms = compliance.required(gate.applying(terms, first), " ".join(u.text for u in sources.values()),
                                           language)
    item = {"surface": first.surface, "key": first.key,
            "source": {f: u.text for f, u in sources.items()} if plural else first.text,
            "current": (targets[None].text if None in targets else {f: u.text for f, u in targets.items()}) if targets else None,
            "reasons": reasons, "comment": first.comment, "field": first.field,
            "limit": project.limits_table.get(first.field) if first.field else None,
            "register": project.register(first.surface, language), "terms": must}
    if plural or (targets and None not in targets):   # ru/uk may count where English does not
        item["forms_required"] = sorted(plural_forms(language))
    if open_terms:
        item["blocked"] = open_terms
    return item


def batch(project, language, terms, lock, surfaces=None, include_aso=False, everything=False):
    """The units of `language` that need a translator: missing, stale, or failing the gate (all with `everything`)."""
    units, terms = project.units(surfaces), gate.own(terms, project.app)
    protected = compliance.protected_names(terms)
    sources = _grouped(u for u in units if u.language == project.source and u.translatable
                       and not mechanics.wordless(u.text))
    targets = _grouped(u for u in units if u.language == language)
    items = []
    for (surface, key), source_forms in sorted(sources.items()):
        field = next(iter(source_forms.values())).field
        if field in project.aso_fields and not include_aso:
            continue
        mine = targets.get((surface, key), {})
        reasons = _reasons(source_forms, mine, language, terms, lock, protected,
                           gate.NO_TERMS | set(project.no_terms))
        if reasons or everything:
            items.append(_item(project, source_forms, mine, language, terms, reasons))
    return {"language": language, "styleguide": styleguide(language), "units": items,
            "blocked": sum("blocked" in i for i in items)}


def _validate(entry, sources, language, terms, limit_table, protected, counts=False, no_terms=gate.NO_TERMS):
    """Problems with one returned translation (empty: fine). `counts`: the surface may count a string the source
    does not (ru/uk "about %lld tickets")."""
    text = entry.get("text")
    plural = None not in sources or (counts and isinstance(text, dict))
    if plural != isinstance(text, dict):
        return ["a counted string takes {form: text}" if plural else "expected a string"]
    forms = text if plural else {None: text}
    problems = [f"plural forms {mechanics.missing_plurals(language, forms)} missing"] \
        if plural and mechanics.missing_plurals(language, forms) else []
    for form, value in forms.items():
        reference = _reference(sources, form)
        problems += mechanics.problems(reference.text, value, language, form, protected)
        if reference.field not in no_terms:
            problems += [f["message"] for f in compliance.check(reference.text, value, language,
                                                                gate.applying(terms, reference))
                         if f["severity"] == "error"]
        limit = limit_table.get(reference.field) if reference.field else None
        if limit and len(value) > limit:
            problems.append(f"{len(value)} characters, {reference.field} allows {limit}")
    return problems


def merge(project, language, entries, terms, lock):
    """Validate every entry, then write them all and accept their sources into the lock; returns the problems
    (non-empty: nothing was written)."""
    if language not in [*project.languages, *project.regional]:
        return [f"{language!r} is not one of this project's languages ({', '.join(project.languages)}): nothing written"]
    units, terms = project.units(), gate.own(terms, project.app)
    sources = _grouped(u for u in units if u.language == project.source)
    protected, problems, writes = compliance.protected_names(terms), [], defaultdict(dict)
    for entry in entries:
        where = f"{entry.get('surface')}: {entry.get('key')!r}"
        found = sources.get((entry.get("surface"), entry.get("key")))
        if not found:
            problems.append(f"{where}: no such unit")
            continue
        if not next(iter(found.values())).translatable:
            problems.append(f"{where}: source only / do-not-translate")
            continue
        bad = _validate(entry, found, language, terms, project.limits_table, protected,
                        project.surfaces[entry["surface"]].counts, gate.NO_TERMS | set(project.no_terms))
        problems += [f"{where}: {p}" for p in bad]
        forms = entry["text"] if isinstance(entry.get("text"), dict) else {None: entry.get("text")}
        for form, value in forms.items():
            writes[entry["surface"]][(entry["key"], form)] = value
    if problems:
        return problems
    for surface, values in writes.items():
        project.surfaces[surface].write(language, values)
        for key, form in values:
            locks.accept(lock, surface, key, language, _reference(sources[(surface, key)], form).text, form)
    locks.save(project.lock_path, lock)
    return []
