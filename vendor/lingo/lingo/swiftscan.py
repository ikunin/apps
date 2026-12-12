"""The text a Swift app shows, read from its source: every literal a localizing API is given. Pure; no I/O.

Moved from tappymusic `Tools/i18n/check_localization.py` (the SwiftUI forms, debug-only code, interpolation shapes)
and SpeedyCards `tools/check_localization.py` (`NSLocalizedString` keys, keys computed at run time).

A `.strings` app fails silently: a key missing from a language falls back to the key, which is the English sentence,
so an untranslated string renders as good English. Only reading the code finds a string no table has.
"""
import re

#: `\\(name)` in a Swift literal is a format specifier in a `.strings` file, and which one depends on the interpolated
#: type, which is not knowable from here: any of them satisfies the key.
SPECIFIER = r"%(?:\d+\$)?(?:lld|ld|d|u|@|\.?\d*f|#@[A-Za-z_]+@)"

#: How a translatable string is written. `String(localized:)` and `NSLocalizedString` are explicit; the rest take a
#: `LocalizedStringKey`, so a bare literal in one of them is localized whether or not its author meant it.
LITERAL = r'"((?:[^"\\]|\\.)*)"'
FORMS = [re.compile(pattern) for pattern in (
    r"String\(\s*localized:\s*" + LITERAL,
    r"NSLocalizedString\(\s*" + LITERAL,
    r"LocalizedStringKey\(\s*" + LITERAL,
    r"\bText\(\s*" + LITERAL + r"\s*[,)]",
    r"\bLabel\(\s*" + LITERAL,
    r"\bButton\(\s*" + LITERAL + r"\s*[,)]",
    r"\bToggle\(\s*" + LITERAL,
    r"\bPicker\(\s*" + LITERAL,  # a settings row's label: once missed here while already translated by hand
    r"\.navigationTitle\(\s*" + LITERAL,
    r"\.accessibilityLabel\(\s*" + LITERAL,
    r"\.accessibilityHint\(\s*" + LITERAL,
    r"\.confirmationDialog\(\s*" + LITERAL,
    r"\.alert\(\s*" + LITERAL,
)] + [re.compile(r"\bsection\w*\(\s*header:\s*" + LITERAL, re.IGNORECASE)]


def without_debug_only(source):
    """The source minus `#if DEBUG` blocks: no player reads them, so no translator should be asked to."""
    kept, depth = [], 0
    for line in source.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith("#if DEBUG") or (depth and stripped.startswith("#if")):
            depth += 1
        elif depth and stripped.startswith("#endif"):
            depth -= 1
        elif depth == 0:
            kept.append(line)
    return "".join(kept)


def scan(source):
    """Every translatable literal in one Swift file's text, as written (escapes kept)."""
    source = without_debug_only(source)
    return {key for form in FORMS for key in form.findall(source) if key}


def split_interpolations(key):
    """The literal parts of a key, or None when an interpolation never closes (a quote inside one truncated the
    capture: unreadable, not missing). Interpolations nest (`\\(Int(x.rounded()))`), so this counts brackets."""
    parts, literal, index = [], [], 0
    while index < len(key):
        if key.startswith("\\(", index):
            depth, index = 1, index + 2
            while index < len(key) and depth:
                depth += {"(": 1, ")": -1}.get(key[index], 0)
                index += 1
            if depth:
                return None
            parts.append("".join(literal))
            literal = []
            continue
        literal.append(key[index])
        index += 1
    parts.append("".join(literal))
    return parts


def matcher(key):
    """A key's shape once interpolation has become format specifiers; None when unreadable. A literal per cent may
    be written `%%` in a strings file."""
    literals = split_interpolations(key)
    if literals is None:
        return None
    escaped = [re.escape(part).replace("%", "(?:%%|%)") for part in literals]
    return re.compile("^" + SPECIFIER.join(escaped) + "$")


def satisfies(key, keys):
    """Whether a table's `keys` answer the code's `key` (an unreadable key is never blamed)."""
    if key in keys:
        return True
    shape = matcher(key)
    return shape is None or any(shape.match(candidate) for candidate in keys)


def computed(key):
    """A key assembled at run time (`"theme.name.\\(id)"`): its literal parts are identifier pieces, not words, so
    no table can hold it as written."""
    parts = split_interpolations(key)
    return bool(parts) and len(parts) > 1 and all(re.fullmatch(r"[A-Za-z0-9_.]*", part) for part in parts) \
        and "." in "".join(parts)
