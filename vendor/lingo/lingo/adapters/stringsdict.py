"""Old-style Apple plural tables: `<language>.lproj/<table>.stringsdict`, read beside the `.strings` of the same table
(and over it: iOS takes a key's stringsdict entry first).

An entry is a sentence (`NSStringLocalizedFormatKey`, "Deliver %1$#@cargo@ at %2$@") and a plural per counted word
(`cargo`: one/few/many/other). lingo shows what the user reads: under `<key>`, each form the sentence with that form
of the word in place ("Deliver %1$d cargos at %2$@"), as a catalogue's plural reads. A sentence counting two words
cannot be shown so: its sentence is the unit `<key>` and each word the plural unit `<key>#<word>`.
Written back into the language's own sentence when the forms fit it, else as one counted sentence (`%2$#@n@`, each
form the whole text). plistlib writes what Xcode writes (comments above `<plist>` kept); a file with comments inside
(the source's developer notes) is never rewritten."""
import os
import plistlib
import re

from ..mechanics import SPECIFIER

FORMAT = "NSStringLocalizedFormatKey"
_SKELETON = ("NSStringFormatSpecTypeKey", "NSStringFormatValueTypeKey")
_COMMENT = re.compile(r"<!--\s*(.*?)\s*-->\s*<key>([^<]+)</key>", re.S)
_UNNUMBERED = re.compile(r"%(?!\d+\$)(?!%)(?=[-+#0-9.lhzqtL]*[@dioufFeEgGxXcspu])")


class StringsdictError(Exception):
    pass


def read(path):
    """(raw text, {key: entry}) of a table; ("", {}) when it does not exist."""
    if not os.path.exists(path):
        return "", {}
    with open(path, "rb") as handle:
        raw = handle.read()
    return raw.decode("utf-8"), plistlib.loads(raw)


def _words(entry):
    return {word: plural for word, plural in entry.items() if isinstance(plural, dict)}


def _single(entry):
    """(word, plural, token) when the sentence counts exactly one word, else None."""
    words = _words(entry)
    if len(words) != 1:
        return None
    (word, plural), = words.items()
    token = re.search(rf"%(?:\d+\$)?#@{re.escape(word)}@", entry.get(FORMAT, ""))
    return (word, plural, token.group()) if token else None


def _position(token):
    return re.match(r"%(\d+\$)?", token).group(1) or ""


def composed(entry):
    """{form: the sentence with that form of its one counted word in place}, or None (two words, or none)."""
    single = _single(entry)
    if not single:
        return None
    word, plural, token = single
    position = _position(token)
    return {form: entry[FORMAT].replace(token, _UNNUMBERED.sub("%" + position, text, count=1) if position else text)
            for form, text in plural.items() if form not in _SKELETON}


def _numbers(entry):
    """{token: the number it stands for} of a sentence's counted words (`%1$#@songs@` → `%1$lld`)."""
    found = {}
    for word, plural in _words(entry).items():
        for token in re.findall(rf"%(?:\d+\$)?#@{re.escape(word)}@", entry.get(FORMAT, "")):
            found[token] = f"%{_position(token)}{plural.get('NSStringFormatValueTypeKey', 'd')}"
    return found


def expanded(entry):
    """The sentence with each counted word written as the number it stands for, as a catalogue shows it."""
    text = entry.get(FORMAT, "")
    for token, number in _numbers(entry).items():
        text = text.replace(token, number)
    return text


def collapsed(text, entry):
    """`expanded` undone with the entry's own tokens."""
    for token, number in _numbers(entry).items():
        text = text.replace(number, token, 1)
    return text


def entries(raw, table):
    """[(unit key, form or None, text, comment)] of a table."""
    notes = {key: note for note, key in _COMMENT.findall(raw)}
    found = []
    for key, entry in table.items():
        forms = composed(entry)
        if forms is not None:
            found += [(key, form, text, notes.get(key, "")) for form, text in forms.items()]
            continue
        sentence = entry.get(FORMAT, "")
        found.append((key, None, expanded(entry), notes.get(key, "")))
        context = f"a counted word in: {sentence}" + (f" ({notes[key]})" if key in notes else "")
        found += [(f"{key}#{word}", form, text, context) for word, plural in _words(entry).items()
                  for form, text in plural.items() if form not in _SKELETON]
    return found


def _fitted(entry, forms):
    """The entry with `forms` written into its own sentence, when every form keeps the text around the word."""
    single = _single(entry)
    if not single:
        return None
    word, plural, token = single
    prefix, _, suffix = entry[FORMAT].partition(token)
    position = _position(token)
    words = {}
    for form, text in forms.items():
        if not (text.startswith(prefix) and text.endswith(suffix) and len(text) >= len(prefix) + len(suffix)):
            return None
        middle = text[len(prefix):len(text) - len(suffix)]
        words[form] = middle.replace(f"%{position}", "%", 1) if position else middle
    return dict(entry, **{word: dict(plural, **words)})


def _template(forms, word, position, value_type):
    """A new sentence from the forms themselves: the text every form shares before and after the counted number
    becomes the sentence (`Bring %1$#@cargo@ nach %2$@`), the rest of each form the word's form (`alle %d Frachten`).
    None when a form does not show the number."""
    number = re.compile(rf"%{re.escape(position)}[-+#0-9.]*(?:ll|l|h|hh|z|t|q)?[dioux]")
    spans = {form: number.search(text) for form, text in forms.items()}
    if not all(spans.values()):
        return None
    prefix = os.path.commonprefix([text[:spans[f].start()] for f, text in forms.items()])
    suffix = os.path.commonprefix([text[spans[f].end():][::-1] for f, text in forms.items()])[::-1]
    prefix = prefix if not prefix or prefix[-1] in " \u00a0" else prefix[:max(prefix.rfind(" "), prefix.rfind("\u00a0")) + 1]
    suffix = suffix if not suffix or suffix[0] in " \u00a0.,;:!?" else suffix[min((i for i in (suffix.find(" "), suffix.find("\u00a0")) if i >= 0), default=len(suffix)):]
    token = f"%{position}#@{word}@"
    words = {f: text[len(prefix):len(text) - len(suffix)] for f, text in forms.items()}
    words = {f: w.replace(f"%{position}", "%", 1) if position else w for f, w in words.items()}
    return {FORMAT: prefix + token + suffix,
            word: {"NSStringFormatSpecTypeKey": "NSStringPluralRuleType", "NSStringFormatValueTypeKey": value_type,
                   **words}}


def _counted_sentence(forms, word="n"):
    """One counted sentence: `%k$#@n@`, k the first integer argument, each form the whole text with numbered
    arguments."""
    sample = next(iter(forms.values()))
    numbered = lambda text: re.sub(r"%(?!\d+\$)(?!%)", lambda _, c=iter(range(1, 99)): f"%{next(c)}$", text)
    arguments = [re.sub(r"^%\d+\$", "%", s) for s in SPECIFIER.findall(numbered(sample)) if s != "%%"]
    index = next((i for i, s in enumerate(arguments, 1) if s[-1] in "dioux"), 1)
    value_type = re.sub(r"^%[-+#0-9.]*", "", arguments[index - 1]) if arguments else "d"
    return {FORMAT: f"%{index}$#@{word}@" if len(arguments) > 1 else f"%#@{word}@",
            word: {"NSStringFormatSpecTypeKey": "NSStringPluralRuleType", "NSStringFormatValueTypeKey": value_type,
                   **{form: numbered(text) if len(arguments) > 1 else text for form, text in forms.items()}}}


def _retemplated(model, forms):
    """`_template` with the model entry's counted word, its argument position and value type."""
    single = _single(model)
    if not single:
        return None
    word, plural, token = single
    return _template(forms, word, _position(token), plural.get("NSStringFormatValueTypeKey", "d"))


def updated(table, source_table, updates):
    """`table` with `updates` ({(unit key, form): text}) applied. A key's forms go into the language's own sentence
    (or the source's) when they fit it, else into one counted sentence; a plain text replaces the entry's sentence;
    `<key>#<word>` units set that word's forms."""
    by_key = {}
    for (unit, form), text in updates.items():
        by_key.setdefault(unit, {})[form] = text
    for unit, forms in by_key.items():
        key, _, word = unit.partition("#")
        model = table.get(key) or source_table.get(key) or {}
        if word:
            entry = table.setdefault(key, {FORMAT: model.get(FORMAT, "")})
            entry.setdefault(word, {k: v for k, v in model.get(word, {}).items() if k in _SKELETON}).update(forms)
        elif None in forms:
            table[key] = dict(table.get(key, {}), **{FORMAT: collapsed(forms[None], model)})
        else:
            current = dict(composed(table[key]) or {}) if key in table else {}
            forms = dict(current, **forms)
            table[key] = _fitted(model, forms) or _retemplated(model, forms) or \
                _counted_sentence(forms, (_single(model) or ["n"])[0])
    return table


def write(path, raw, table):
    if "<!--" in raw[raw.find("<plist"):]:
        raise StringsdictError(f"{path}: comments inside the dictionary would be lost; move them above <plist>")
    text = plistlib.dumps(table, sort_keys=False).decode("utf-8")
    notes = "".join(re.findall(r"<!--.*?-->\n", raw[:raw.find("<plist")], re.S)) if "<plist" in raw else ""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text.replace("<plist", notes + "<plist", 1))
