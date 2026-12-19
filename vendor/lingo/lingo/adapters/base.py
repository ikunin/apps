"""The adapter interface: a surface lists its units and writes a language's values back, keeping the file's format.

A new format (Android strings.xml, web JSON, .strings, a Python dict site table) is one subclass registered in
`lingo.adapters.ADAPTERS`; nothing else in lingo knows file formats.
"""
import fnmatch
import json
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Unit:
    surface: str
    key: str
    language: str
    text: str
    form: str = None          # plural category, for a counted string
    field: str = None         # App Store field name, for length limits ("subtitle", "purchase_description")
    comment: str = ""         # what the developer said the string is for
    translatable: bool = True


class Adapter:
    """`name` is the surface's name in lingo.yml, `root` the project folder, `spec` its lingo.yml mapping,
    `locales` the store-locale → language map, `source` the source language."""
    kind = None
    source_only = False
    counts = False            # can hold plural forms for a string the source does not count (ru/uk)

    def __init__(self, name, root, spec, locales, source="en"):
        self.name, self.root, self.spec, self.locales, self.source = name, root, spec, locales, source

    def path(self, relative=None):
        return os.path.join(self.root, relative if relative is not None else self.spec["path"])

    def stored(self, language):
        """The name a language goes by on disk (`files: {pt-BR: pt}` in lingo.yml); the language itself by default."""
        return self.spec.get("files", {}).get(language, language)

    def language_of(self, name):
        """The language a name on disk stands for: `stored` reversed."""
        return {stored: language for language, stored in self.spec.get("files", {}).items()}.get(name, name)

    def locale_of(self, language):
        return next((loc for loc, lang in self.locales.items() if lang == language), language)

    def _translatable(self, key):
        """False for a key lingo.yml's `source_only` globs name (a text kept in the source language on purpose)."""
        return not any(fnmatch.fnmatchcase(key, glob) for glob in self.spec.get("source_only", []))

    def units(self):
        raise NotImplementedError

    def write(self, language, values):
        """`values`: {(key, form): text}. Writes only those; everything else in the file stays byte-identical."""
        raise NotImplementedError


def json_style(raw):
    """(indent, trailing newline) of a JSON file as written, so a rewrite makes no noise."""
    indent = 2
    for line in raw.splitlines()[1:]:
        stripped = line.lstrip(" ")
        if stripped and len(stripped) != len(line):
            indent = len(line) - len(stripped)
            break
    return indent, raw.endswith("\n")


def read_json(path):
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    return json.loads(raw), json_style(raw)


def write_json(path, data, style):
    indent, newline = style
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=indent) + ("\n" if newline else ""))
