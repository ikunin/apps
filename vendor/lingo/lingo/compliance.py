"""Term compliance: a translation of a sentence that names a decided term uses the decided words. Pure functions.

Source matching is case-insensitive and word-bounded, with an English plural tolerated ("prize counters").
Target matching ignores case and accents and is bounded on the left only, so an inflected ending still matches
("Trophäenkabinetts"); Japanese and Korean attach particles, so they match anywhere. A form the left-bounded
match cannot see (a changed stem: "Магазина призов") belongs in the decision's `forms`.
"""
import re
import unicodedata

from .languages import base, compounds, inflects, word_bounded
from .mechanics import masked
from .termbase import BINDING


def _pattern(phrase, plural=False):
    words = r"\s+".join(re.escape(w) for w in phrase.split())
    return re.compile(r"(?<!\w)" + words + (r"(?:s|es)?" if plural else "") + r"(?!\w)", re.IGNORECASE)


def names(term, text):
    """Whether source `text` names `term` (its source or an alias)."""
    return any(_pattern(s, plural=True).search(text) for s in [term["source"]] + list(term.get("aliases") or []))


def fold(text):
    """Case and accents dropped: a capitalised Greek word loses its tonos, an enclitic adds one ("εισιτήριά")."""
    stripped = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", stripped).casefold()


def plain(text):
    return text.replace("&nbsp;", " ").replace("\u2019", "'")


def contains(text, phrase, language, whole=False):
    """Whether target `text` contains `phrase` (left-bounded where the language has word boundaries; there, case
    and accents do not count; compounding languages may put it at a word's end. Japanese and Korean compare
    exactly: dakuten are marks too). An `&nbsp;` is a space and ’ an apostrophe."""
    text, phrase = plain(text), plain(phrase)
    if not word_bounded(language):
        return " ".join(phrase.split()).casefold() in " ".join(text.split()).casefold()
    words = (r"[\s-]+" if compounds(language) else r"\s+").join(re.escape(w) for w in fold(phrase).split())
    end = r"s?(?!\w)" if whole else ""   # whole: the English word itself (or its plural), not "dit" in Italian "dito"
    return re.search(("" if compounds(language) else r"(?<!\w)") + words + end, fold(text)) is not None


_KANA_RUN = "\u30a0-\u30ff"   # katakana and the long-vowel mark


def rejected_in(text, variant, language):
    """Whether a rejected variant is really in `text`, not just inside a longer word: a katakana variant counts
    only as a whole katakana run (ライン, not the one in オンライン); in a language whose nouns change only by a
    plural ending (fr, es, it, pt, en) only as a whole word (cap, caps; not capitaine). Elsewhere a left-bounded
    prefix, so inflected forms (ru, uk, el, de) are still caught."""
    if not word_bounded(language):
        kana = f"[{_KANA_RUN}]"
        edge = lambda c: re.match(kana, c) is not None
        before = f"(?<!{kana})" if edge(variant[0]) else ""
        after = f"(?!{kana})" if edge(variant[-1]) else ""
        return re.search(before + re.escape(" ".join(plain(variant).split())) + after,
                         " ".join(plain(text).split())) is not None
    return contains(text, variant, language, whole=not inflects(language))


def accepted(decision):
    """The words a decision allows: its text and every form."""
    return [decision["text"]] + [f for f in (decision.get("forms") or {}).values() if f]


def _finding(severity, term, message):
    return {"severity": severity, "term": term["id"], "message": message}


def _proper_name(term, target, language):
    if not contains(target, term["source"], language):
        return [_finding("error", term, f"proper name {term['source']!r} must appear as is")]
    return []


def _untranslated(term, target, language, decision):
    """A descriptive name is translated by rule: its source words in the target are a leftover (an error once the
    language has a binding decision, a warning before), unless the decision keeps the source words."""
    if term.get("kind") != "descriptive-name" or not contains(target, term["source"], language, whole=True):
        return []
    if decision and any(contains(word, term["source"], language) for word in accepted(decision)):
        return []
    binding = bool(decision) and decision.get("status") in BINDING
    return [_finding("error" if binding else "warning", term,
                     f"{term['source']!r} left in the source language")]


def _decision(term, language):
    decided = term.get("languages") or {}
    return decided.get(language) or decided.get(base(language))       # fr-CA reads fr's decision


def _without(text, words):
    """`text` with each of `words` blanked: a rejected variant inside another term's word (ko 독 in 구독) is that word."""
    for word in sorted(words, key=len, reverse=True):
        text = re.sub(re.escape(word), " ", text, flags=re.IGNORECASE)
    return text


def _decided(term, target, language, others=frozenset()):
    """`others`: words another term the source names allows ("Einkommen" → income beside "Einnahmen" → revenue):
    such a word is that term's, not a rejected variant of this one."""
    decision = _decision(term, language)
    rejected = {v.casefold() for v in (decision or {}).get("rejected") or []}
    found = [] if term["source"].casefold() in rejected else _untranslated(term, target, language, decision)
    if not decision:
        return found
    found += [_finding("error", term, f"rejected variant {variant!r} for {term['source']!r}")
             for variant in decision.get("rejected") or []
             if variant.casefold() not in others and rejected_in(_without(target, others), variant, language)]
    status = decision.get("status")
    if status in BINDING and not any(contains(target, word, language) for word in accepted(decision)):
        severity = "error" if status == "approved" else "warning"
        found.append(_finding(severity, term, f"{term['source']!r} must read {decision['text']!r}"
                                              f" (or one of its forms), status {status}"))
    return found


def family_strangers(terms, source, target):
    """App names of the family a translation carries that its source does not: another app's name on this page."""
    return [_finding("error", t, f"names another app: {t['source']!r}") for t in terms.values()
            if t.get("scope") == "family" and t["source"] in target and t["source"] not in source]


def check(source, target, language, terms):
    """Findings for one translated unit against the merged termbase (named placeholders are code, not words)."""
    source, target = masked(source), masked(target)
    found = family_strangers(terms, source, target)
    named = _named(terms, source)
    for term in named:
        if term.get("kind") == "proper-name":
            found += _proper_name(term, target, language)
        else:
            others = {w.casefold() for t in named if t is not term and (d := _decision(t, language))
                      and d.get("status") in BINDING for w in accepted(d)}
            found += _decided(term, target, language, others)
    return found


def _named(terms, source):
    """The terms `source` names; a word inside a proper name is not a term ("coin" in the title "Coin Tide")."""
    spelled = lambda name: r"(?<!\w)" + r"\s+".join(map(re.escape, name.split())) + r"(?!\w)"  # any space, case kept
    plain = source
    for name in sorted(protected_names(terms), key=len, reverse=True):
        plain = re.sub(spelled(name), " ", plain)
    found = [t for t in terms.values() if t.get("kind") == "proper-name" and re.search(spelled(t["source"]), source)]
    for term in sorted((t for t in terms.values() if t.get("kind") != "proper-name"), key=lambda t: -len(t["source"])):
        if names(term, plain):  # the longer term decides: "coin" inside "coin pusher" is that term's
            found.append(term)
            for spelling in [term["source"]] + list(term.get("aliases") or []):
                plain = _pattern(spelling, plural=True).sub(" ", plain)
    return found


def required(terms, source, language):
    """The decided terms a translator of `source` into `language` must use, and the undecided ones it names."""
    source = masked(source)
    must, open_terms = [], []
    for term in _named(terms, source):
        decision = (term.get("languages") or {}).get(language)
        if term.get("kind") == "proper-name":
            must.append({"id": term["id"], "source": term["source"], "text": term["source"], "kind": "proper-name"})
        elif decision and decision.get("status") in BINDING:
            must.append({"id": term["id"], "source": term["source"], "text": decision["text"],
                         "forms": decision.get("forms") or {}, "gender": decision.get("gender"),
                         "status": decision["status"], "rejected": decision.get("rejected") or []})
        else:
            open_terms.append({"id": term["id"], "source": term["source"],
                               "status": decision.get("status") if decision else "undecided"})
    return must, open_terms


def verbatim(terms, languages):
    """{language: [source text]} a translation keeps as written: every proper name, and each term whose binding
    decision in that language is its source text (a title the owner kept in English)."""
    names = protected_names(terms)
    return {language: sorted(set(names) | {t["source"] for t in terms.values()
                                           if (d := _decision(t, language)) and d.get("status") in BINDING
                                           and d.get("text") == t["source"]})
            for language in languages}


def protected_names(terms):
    """Source words that stay in the source language by rule (proper names)."""
    return [t["source"] for t in terms.values() if t.get("kind") == "proper-name"]
