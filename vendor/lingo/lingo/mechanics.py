"""Mechanics: does a translation keep what the code needs and read in its own script? Pure functions.

Moved from GrandGamesKit `Scripts/l10n.py` (specifiers, intact, passthrough, out_of_script) with
videosqueezer's stricter script rule (Han is foreign outside ja/ko; Latin is never flagged).
"""
import re

from .languages import FOREIGN, NATIVE, base, plural_forms

#: Every format specifier, positional or not; `%arg` is how a substitution writes its number. The space flag is
#: left out: "25 % faster" is a percent sign, not `% f`.
#: A named placeholder (`{name}`, `{coins}`), as JS and Python templates write them; order is free.
PLACEHOLDER = re.compile(r"\{(?:[A-Za-z_][A-Za-z0-9_]*|[0-9]+)(?::[A-Za-z0-9_.,%-]+)?\}")   # {n}, {0}, {sum:eur}
SPECIFIER = re.compile(r"%(?:arg|(?:\d+\$)?[-+#0]*\d*(?:\.\d+)?(?:ll|l|h|hh|z|t|q)?[@dioufFeEgGxXcsplu%])")


def specifiers(text):
    """The specifiers in argument order: a translation may reorder them only by position (`%2$@ … %1$lld`); a bare
    reorder hands the Int to `%@` and crashes. Lengths kept (`%d` for `%lld` reads half the number); `%%` kept,
    after the arguments."""
    arguments, literals, following = {}, [], 0
    for match in SPECIFIER.findall(text):
        if match == "%%":
            literals.append(match)
            continue
        position = re.match(r"^%(\d+)\$", match)
        if position:
            index = int(position.group(1))
        else:
            following += 1
            index = following
        arguments[index] = re.sub(r"^%\d+\$", "%", match)
    return [arguments[i] for i in sorted(arguments)] + literals


def intact(source, value, form=None):
    """A translation keeps the source's specifiers; a plural's `one` may leave out a lone count ("a coin"), and a
    plural form may show the count its source form leaves out (pt-BR `one` covers 0 and 1)."""
    if specifiers(value) == specifiers(source):
        return True
    if form and not specifiers(source) and len(specifiers(value)) == 1:
        return re.fullmatch(r"%(?:ll|l|h|hh|z|q)?[diu]", specifiers(value)[0]) is not None
    return form == "one" and len(specifiers(source)) == 1 and specifiers(value) == []


def out_of_script(language, value, source=""):
    """Scripts in `value` that `language` does not write in (Latin never counts), unless the source writes them too
    (a source that quotes "Даниэль" keeps it in every language)."""
    native = NATIVE.get(base(language), set())
    return sorted(name for name, pattern in FOREIGN.items()
                  if name not in native and pattern.search(value) and not pattern.search(source))


def _strip(text, protected):
    for name in protected:
        text = re.sub(re.escape(name), " ", text, flags=re.IGNORECASE)
    return text


def passthrough(source, translated, protected=()):
    """A translation identical to a source of three words or more is a paste-through; shorter ones are exempt
    ("Roulette", "Jackpot", "OK" are the same word in several languages), and so are words that are proper names
    (`protected`), which stay in the source language by rule."""
    if source != translated:
        return False
    words = re.sub(r"[^\w\s]", " ", _strip(masked(SPECIFIER.sub(" ", source)), protected)).split()
    return len([w for w in words if not w.isdigit()]) > 2


def wordless(text):
    """True when `text` has nothing to translate: empty, or only specifiers, placeholders and punctuation."""
    return not re.search(r"[^\W\d_]", masked(SPECIFIER.sub(" ", text)))


SUBSTITUTION = re.compile(r"%(?:\d+\$)?#@[A-Za-z_][A-Za-z0-9_]*@")   # %1$#@cargo@: a stringsdict/xcstrings variable


def masked(text):
    """`text` with its named placeholders and substitution variables blanked: they are code, never words."""
    return PLACEHOLDER.sub(" ", SUBSTITUTION.sub(" ", text))


def placeholders(text):
    return sorted(PLACEHOLDER.findall(text))


#: Forms that give a register away, per language: (formal, informal). Pronouns only, so a miss is possible (an
#: imperative alone) but a hit is real; German "Sie" is matched capitalised only. Languages left out (ja, ko, pt,
#: it) show register by verb forms or courtesy capitals a pattern cannot read safely.
_W = r"(?<![\w-]){}(?![\w-])"
REGISTER_FORMS = {
    "de": (re.compile(r"(?<=[\w,] )" + _W.format(r"(?:Sie|Ihnen|Ihr(?:e[mnrs]?)?)")),  # sentence-initial: maybe "they"
           re.compile(_W.format(r"(?:du|dich|dir|dein(?:e[mnrs]?)?)"), re.IGNORECASE)),
    "fr": (re.compile(_W.format(r"(?:vous|votre|vos)"), re.IGNORECASE),
           re.compile(_W.format(r"(?:tu|toi|ton|ta|tes)"), re.IGNORECASE)),
    "es": (re.compile(_W.format(r"(?:usted|ustedes)"), re.IGNORECASE),
           re.compile(_W.format(r"(?:tú|tus|contigo)"), re.IGNORECASE)),
    "el": (re.compile(_W.format(r"σας"), re.IGNORECASE), re.compile(_W.format(r"σου"), re.IGNORECASE)),
    "ru": (re.compile(_W.format(r"(?:вы|вас|вам|вами|ваш\w*)"), re.IGNORECASE),
           re.compile(_W.format(r"(?:ты|тебя|тебе|тобой|тво\w*)"), re.IGNORECASE)),
    "uk": (re.compile(_W.format(r"(?:ви|вас|вам|вами|ваш\w*)"), re.IGNORECASE),
           re.compile(_W.format(r"(?:ти|тебе|тобі|тобою|тві\w*|тво\w*)"), re.IGNORECASE)),
}
_QUOTED = re.compile(r"«[^»]*»|“[^”]*”|„[^“”]*[“”]|\"[^\"]*\"")


def register_strays(language, text, register):
    """Words of the other register in `text` (a formal form in informal text, or the reverse); quoted UI labels
    are exempt, since a formal text quotes the app's informal label as it is."""
    forms = REGISTER_FORMS.get(base(language))
    if not forms or register not in ("formal", "informal"):
        return []
    other = forms[1] if register == "formal" else forms[0]
    return other.findall(_QUOTED.sub(" ", text))


def missing_plurals(language, forms):
    """Plural categories `language` needs that a plural variation lacks."""
    return sorted(plural_forms(language) - set(forms))


def plural_problem(language, source_forms, forms):
    """What is wrong with a translation's plural shape (None: fine). `source_forms`/`forms`: the source's and the
    translation's forms ({None} for a plain string). A plural lacks a category its language needs; a plain string
    where the source counts shows "1 дней" on iOS and is dropped by Android beside the source's <plurals>."""
    if None in forms and None not in source_forms and plural_forms(language) != {"other"}:   # ja/ko: one form either way
        return f"a plain string where the source counts: plural forms {sorted(plural_forms(language))} needed"
    gaps = missing_plurals(language, forms) if None not in forms else []
    return f"plural forms {gaps} missing" if gaps else None


UNTRANSLATED = "left in the source language"


def problems(source, value, language, form=None, protected=()):
    """What is wrong with one translated value, as short messages (empty list: fine)."""
    if not value.strip():
        return ["empty"]
    found = []
    if not intact(source, value, form):
        found.append(f"format specifiers {specifiers(source)} became {specifiers(value)}")
    if placeholders(value) != placeholders(source):
        found.append(f"placeholders {placeholders(source)} became {placeholders(value)}")
    if passthrough(source, value, protected):
        found.append(UNTRANSLATED)
    for stranger in out_of_script(language, value, source):
        found.append(f"{stranger} characters in a {language} string")
    return found
