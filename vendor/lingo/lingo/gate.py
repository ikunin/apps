"""`lingo check`: every unit of every surface in every language, held to mechanics, terms, limits and the lock.
Pure: units, terms and tables in, findings out."""
import fnmatch
import re
from collections import defaultdict

from . import compliance, lock as locks, mechanics
from .languages import OTHER_APPS, base

#: Report order: the breakages first, the long tail of "missing" last so it never hides them.
CATEGORIES = ["mechanics", "terms", "length", "stale", "vocabulary", "consistency", "register", "orphan", "missing"]
#: Fields where term compliance means nothing (a comma list of search words).
NO_TERMS = {"keywords"}


def finding(severity, category, unit, message, language=None):
    return {"severity": severity, "category": category, "surface": unit.surface, "key": unit.key,
            "form": unit.form, "language": language or unit.language, "message": message}


class Index:
    """The source units by (surface, key, form), and which (surface, key, language) have a translation."""

    def __init__(self, units, source):
        self.source = {(u.surface, u.key, u.form): u for u in units if u.language == source}
        self.by_key = {}
        for (surface, key, _form), unit in self.source.items():
            self.by_key.setdefault((surface, key), unit)
        self.present = {(u.surface, u.key, u.language) for u in units}
        self.forms = defaultdict(set)
        for u in units:
            self.forms[(u.surface, u.key, u.language)].add(u.form)

    def reference(self, unit):
        for form in (unit.form, "other", None):
            found = self.source.get((unit.surface, unit.key, form))
            if found:
                return found
        return self.any_source(unit.surface, unit.key)

    def any_source(self, surface, key):
        return self.by_key.get((surface, key))


def missing(index, languages):
    found, done = [], set()
    for (surface, key, _form), unit in sorted(index.source.items(), key=lambda i: (i[0][0], i[0][1])):
        if not unit.translatable or mechanics.wordless(unit.text) or (surface, key) in done:
            continue
        done.add((surface, key))
        found += [finding("error", "missing", unit, "missing", language) for language in languages
                  if (surface, key, language) not in index.present]
    return found


def plurals(index, languages):
    found = []
    for (surface, key, language), forms in index.forms.items():
        if language in languages and None not in forms:
            gaps = mechanics.missing_plurals(language, forms)
            unit = index.any_source(surface, key)
            if gaps and unit:
                found.append(finding("error", "mechanics", unit, f"plural forms {gaps} missing", language))
    return found


def _length(unit, table):
    limit = table.get(unit.field) if unit.field else None
    if limit and len(unit.text) > limit:
        return [finding("error", "length", unit, f"{len(unit.text)} characters, {unit.field} allows {limit}")]
    return []


def own(terms, app):
    """The project's own app is not "another app": its family name (`app-just-talk` for `justtalk`) loses its scope."""
    if not app:
        return terms
    mine = lambda t: t["id"].replace("-", "") == "app" + app
    return {k: (dict(t, scope=None) if t.get("scope") == "family" and mine(t) else t) for k, t in terms.items()}


def _vocabulary(unit, app, allowed=()):
    """Another app's words in this unit; a word the project's lingo.yml lists under `allowed_words` is its own too."""
    if unit.field == "review_notes":
        return []  # the reviewer is told the sibling apps apart on purpose
    own = {w.casefold() for w in allowed}
    words = [w for other, ws in OTHER_APPS.items() if other != app for w in ws if w.casefold() not in own]
    hits = [w for w in words if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", unit.text, re.IGNORECASE)]
    return [finding("warning", "vocabulary", unit, f"another app's word: {w!r}") for w in hits]


def applying(terms, unit):
    """The terms that bind this unit: not those whose `not_in` globs name it (the English word in another sense there,
    a door "lock" beside the canal lock)."""
    return {i: t for i, t in terms.items()
            if not any(fnmatch.fnmatchcase(f"{unit.surface}:{unit.key}", g) for g in t.get("not_in") or ())}


def translation(unit, reference, terms, lock, protected, no_terms=NO_TERMS):
    """Findings for one translated unit against its source unit."""
    same = base(unit.language) == base(reference.language)   # en-GB beside en: its own spelling, the same terms
    found = [finding("error", "mechanics", unit, p)
             for p in mechanics.problems(reference.text, unit.text, unit.language, unit.form, protected)
             if not (same and p == mechanics.UNTRANSLATED)]
    if unit.field not in no_terms and not same:
        found += [finding(f["severity"], "terms", unit, f["message"])
                  for f in compliance.check(reference.text, unit.text, unit.language, applying(terms, unit))]
    if locks.stale(lock, unit.surface, unit.key, unit.language, reference.text, unit.form):
        found.append(finding("error", "stale", unit, "the source changed since this translation was accepted"))
    return found


def _wording(text):
    """What makes two translations the same wording: not case (a title beside a sentence), ’ vs ', &nbsp;."""
    return " ".join(compliance.plain(text).casefold().split())


def consistency(units, index):
    """The same source sentence translated two ways in one language (across keys or surfaces): a warning."""
    seen = defaultdict(lambda: defaultdict(list))
    for unit in units:
        reference = index.reference(unit)
        if reference and unit.language != reference.language and unit.form is None:
            seen[(unit.language, " ".join(reference.text.split()))][_wording(unit.text)].append(unit)
    found = []
    for (language, source), variants in seen.items():
        if len(variants) > 1:
            first = next(iter(variants.values()))[0]
            listed = "; ".join(f"{us[0].text!r} ({', '.join(f'{u.surface}:{u.key}' for u in us[:2])})"
                               for us in variants.values())
            found.append(finding("warning", "consistency", first, f"{source!r} is translated {len(variants)} ways: "
                                                                  f"{listed}"))
    return found


def run(units, source, languages, terms, lock, limit_table, app=None, allowed=(), no_terms=(), register=None, quiet=None, regional=(), absent=None):
    """Every finding for a project's units. `no_terms`: fields the project's lingo.yml exempts from terms (a listing
    name written per storefront, not translated), on top of NO_TERMS. `quiet`: {category: [surface:key globs]}, warnings
    the project has judged right (a plural you, a source homonym); an error is never quiet. `absent`: {language:
    [surface:key globs]} left empty in that language on purpose (a note German readers do not need)."""
    terms = own(terms, app)
    index, protected = Index(units, source), compliance.protected_names(terms)
    checked = list(languages) + list(regional)   # a regional variant (fr-CA) is checked where it exists, never demanded
    found = missing(index, languages) + plurals(index, checked)
    targets = [u for u in units if u.language in checked and u.language != source and u.translatable]
    for unit in [u for u in units if u.language == source]:
        found += _length(unit, limit_table) + (_vocabulary(unit, app, allowed) if app else [])
    for unit in targets:
        reference = index.reference(unit)
        if reference is None:
            found.append(finding("warning", "orphan", unit, "no source unit for this translation"))
            continue
        if not reference.text.strip():
            continue  # an empty source (a field left blank on purpose) has nothing to hold a translation to
        found += translation(unit, reference, terms, lock, protected, NO_TERMS | set(no_terms))
        if register:
            found += [finding("warning", "register", unit, f"{word!r} is {'informal' if want == 'formal' else 'formal'}"
                              f", the surface is {want}")
                      for want in [register(unit.surface, unit.language)]
                      for word in mechanics.register_strays(unit.language, unit.text, want)]
        found += _length(unit, limit_table)
    return [f for f in found + consistency(targets, index)
            if not _quiet(f, quiet or {}) and not _absent(f, absent or {})]


def _absent(found, absent):
    return (found["category"] == "missing" or found["message"] == "empty") and any(
        fnmatch.fnmatchcase(f"{found['surface']}:{found['key']}", glob) for glob in absent.get(found["language"], ()))


def _quiet(found, quiet):
    return found["severity"] == "warning" and any(
        fnmatch.fnmatchcase(f"{found['surface']}:{found['key']}", glob) for glob in quiet.get(found["category"], ()))
