"""`lingo scan`, `lingo terms extract`, `lingo impact`: read-only views over a project's units. Pure functions."""
import re
from collections import Counter, defaultdict

from . import compliance, lock as locks, mechanics
from .gate import Index

STOPWORDS = set("a an the and or of to in on for with your you my our is are be it this that at by from as all "
                "one two any per new more no not can will get".split())
TITLE = re.compile(r"(?<![\w'’])([A-Z][\w'’]+(?:\s+(?:of\s+|the\s+|&\s+)?[A-Z][\w'’]+)+)")


def scan(units, source, languages, lock):
    """[{surface, language, units, translated, missing, stale}] per surface and target language."""
    index, rows = Index(units, source), []
    keys = defaultdict(set)
    for unit in index.source.values():
        if unit.translatable:
            keys[unit.surface].add(unit.key)
    for surface in sorted(keys):
        for language in languages:
            if language == source:
                continue
            present = {k for k in keys[surface] if (surface, k, language) in index.present}
            stale = {u.key for u in units if u.surface == surface and u.language == language and u.key in present
                     and locks.stale(lock, surface, u.key, language, index.reference(u).text, u.form)}
            rows.append({"surface": surface, "language": language, "units": len(keys[surface]),
                         "translated": len(present), "missing": len(keys[surface]) - len(present),
                         "stale": len(stale)})
    return rows


def _known(terms):
    known = set()
    for term in terms.values():
        known |= {term["id"].lower(), term["source"].lower()} | {a.lower() for a in term.get("aliases") or []}
    return known


def candidates(source_units, terms, minimum=3):
    """Candidate terms in the source: Title Case names, short title/menu strings, recurring two-word phrases."""
    found, where = Counter(), defaultdict(list)
    hint = {}

    def add(text, kind, unit):
        found[text] += 1
        hint.setdefault(text, kind)
        if len(where[text]) < 3:
            where[text].append(f"{unit.surface}:{unit.key}")

    for unit in source_units:
        words = unit.text.split()
        if 1 <= len(words) <= 3 and all(w[:1].isupper() for w in words if w.isalpha()) and unit.text.isprintable():
            add(unit.text.strip(), "title", unit)
        for name in set(TITLE.findall(unit.text)):
            add(name, "name", unit)
        tokens = [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'’-]+", mechanics.SPECIFIER.sub(" ", unit.text))]
        for pair in {(a, b) for a, b in zip(tokens, tokens[1:]) if a not in STOPWORDS and b not in STOPWORDS}:
            add(" ".join(pair), "phrase", unit)
    known = _known(terms)
    return sorted(({"candidate": c, "kind": hint[c], "count": n, "seen": where[c]} for c, n in found.items()
                   if c.lower() not in known and (hint[c] != "phrase" or n >= minimum)),
                  key=lambda c: (-c["count"], c["candidate"]))


def impact_term(units, terms, term_id, source, languages):
    """Every (surface, key, language) whose source names the term, and whether its translation already complies."""
    term = terms[term_id]
    index, rows = Index(units, source), []
    by_target = {(u.surface, u.key, u.language, u.form): u for u in units}
    for (surface, key, form), unit in sorted(index.source.items(), key=lambda i: (i[0][0], i[0][1])):
        if not unit.translatable or not compliance.names(term, unit.text):
            continue
        for language in languages:
            target = by_target.get((surface, key, language, form))
            if target is None:
                rows.append(_row(unit, language, "missing", ""))
                continue
            broken = compliance.check(unit.text, target.text, language, {term_id: term})
            rows.append(_row(unit, language, "must change" if broken else "ok", target.text))
    return rows


def impact_source(units, text, source, languages):
    """Every translation whose source contains `text` (case-insensitive): what a source edit puts back in work."""
    index, rows = Index(units, source), []
    by_target = {(u.surface, u.key, u.language, u.form): u for u in units}
    for (surface, key, form), unit in sorted(index.source.items(), key=lambda i: (i[0][0], i[0][1])):
        if unit.translatable and text.casefold() in unit.text.casefold():
            for language in languages:
                target = by_target.get((surface, key, language, form))
                rows.append(_row(unit, language, "must change" if target else "missing", target.text if target else ""))
    return rows


def _row(unit, language, status, text):
    return {"surface": unit.surface, "key": unit.key, "form": unit.form, "language": language, "status": status,
            "source": unit.text, "text": text}
