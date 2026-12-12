"""Xcode string catalogues (`.xcstrings`), an app's or a Swift package's. Format helpers moved from GrandGamesKit's
`Scripts/l10n.py`; the legacy `sync|merge|check` commands over them are in `lingo.xcstrings_tool`."""
import json
import os

from .base import Adapter, Unit


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def save(path, catalog):
    """Written the way Xcode writes a catalogue (sorted, ` : `), so a later Xcode sync makes no noise; a file that
    already uses `": "` (morsehero's) keeps it."""
    separator = " : "
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            separator = " : " if '" : ' in handle.read(4096) else ": "
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True, separators=(",", separator)) + "\n")


def source_text(key, entry, source="en"):
    """What a translation is held to: the source value when the catalogue gives one, with each substitution
    (`%#@calls@`) written as the number it stands for; else the key itself."""
    english = entry.get("localizations", {}).get(source)
    if not english or "stringUnit" not in english:
        return key
    return expanded(english["stringUnit"]["value"], english)


def expanded(text, localization):
    """`text` with each substitution (`%#@calls@`) of `localization` written as the number it stands for."""
    for name, sub in localization.get("substitutions", {}).items():
        position = f"{sub['argNum']}$" if "argNum" in sub else ""
        text = text.replace(f"%#@{name}@", f"%{position}" + sub.get("formatSpecifier", "lld"))
    return text


def collapsed(text, localization):
    """`expanded` undone: each number a substitution of `localization` stands for, written back as `%#@name@`."""
    for name, sub in localization.get("substitutions", {}).items():
        position = f"{sub['argNum']}$" if "argNum" in sub else ""
        text = text.replace(f"%{position}" + sub.get("formatSpecifier", "lld"), f"%#@{name}@")
    return text


def values(localization):
    """{form or None: value} of one localization, plural or not; a substitution reads as the number it stands for."""
    if "stringUnit" in localization:
        return {None: expanded(localization["stringUnit"].get("value", ""), localization)}
    plural = localization.get("variations", {}).get("plural", {})
    return {form: u["stringUnit"].get("value", "") for form, u in plural.items()}


def source_values(key, entry, source="en"):
    localizations = entry.get("localizations", {})
    found = values(localizations[source]) if source in localizations else {None: key}
    return {None: source_text(key, entry, source)} if None in found else found


def string_unit(value):
    return {"stringUnit": {"state": "translated", "value": value}}


def put(entry, language, forms):
    """Set `language`'s value(s) on a catalogue entry: {None: text} or {form: text, …} (forms merged into the
    language's existing plural, so one corrected form can be written alone)."""
    localizations = entry.setdefault("localizations", {})
    if None in forms:
        substitutions = localizations.get(language, {}).get("substitutions")
        localizations[language] = string_unit(collapsed(forms[None], {"substitutions": substitutions or {}}))
        if substitutions:
            localizations[language]["substitutions"] = substitutions
        return
    existing = localizations.get(language, {}).get("variations", {}).get("plural", {})
    plural = dict(existing, **{form: string_unit(text) for form, text in forms.items()})
    localizations[language] = {"variations": {"plural": plural}}


def extracted(directories):
    """{key: comment} of the Localizable table, from every `.stringsdata` under the given build directories."""
    keys = {}
    for directory in directories:
        for root, _, files in os.walk(directory):
            for name in files:
                if name.endswith(".stringsdata"):
                    for entry in load(os.path.join(root, name)).get("tables", {}).get("Localizable", []):
                        if entry.get("key"):
                            keys.setdefault(entry["key"], entry.get("comment", ""))
    return keys


class XcstringsAdapter(Adapter):
    kind = "xcstrings"
    counts = True

    def units(self):
        found = []
        for key, entry in load(self.path())["strings"].items():
            if entry.get("extractionState") == "stale":
                continue
            translatable = entry.get("shouldTranslate") is not False
            common = dict(surface=self.name, key=key, comment=entry.get("comment", ""), translatable=translatable)
            for form, text in source_values(key, entry, self.source).items():
                found.append(Unit(language=self.source, text=text, form=form, **common))
            for language, localization in entry.get("localizations", {}).items():
                if language != self.source:
                    found += [Unit(language=language, text=t, form=f, **common) for f, t in values(localization).items()]
        return found

    def write(self, language, updates):
        catalog = load(self.path())
        by_key = {}
        for (key, form), text in updates.items():
            by_key.setdefault(key, {})[form] = text
        for key, forms in by_key.items():
            put(catalog["strings"][key], language, forms)
        save(self.path(), catalog)
