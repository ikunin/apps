"""A flat JSON catalog per language keyed by its English text (JustTalk's shared/i18n/<code>.json): the keys are the
source, a counted string's value is {category: text}, and the source's own plural forms live in one file
(`plurals:`, e.g. shared/i18n/en-plurals.json; keys starting with "_" are notes). `files: {pt-BR: pt}` maps a
language to its file name. Only files named for a language lingo knows are read (not glossary.json).

A write changes only the values given and keeps key order and the file's indentation.
"""
import os

from ..languages import LANGUAGES
from .base import Adapter, Unit, read_json, write_json


class KeyedJsonAdapter(Adapter):
    kind = "keyed-json"
    counts = True

    def _file(self, language):
        return os.path.join(self.path(), self.stored(language) + ".json")

    def _languages(self):
        names = (self.language_of(name[:-5]) for name in os.listdir(self.path()) if name.endswith(".json"))
        return sorted(name for name in names if name in LANGUAGES and name != self.source)

    def _plurals(self):
        if not self.spec.get("plurals"):
            return {}
        data, _ = read_json(self.path(self.spec["plurals"]))
        return {key: forms for key, forms in data.items() if not key.startswith("_")}

    def units(self):
        found, keys = [], {}
        for language in self._languages():
            data, _ = read_json(self._file(language))
            for key, value in data.items():
                keys.setdefault(key, None)
                found += _units(self.name, key, language, value)
        plurals = self._plurals()
        for key in list(keys) + [k for k in plurals if k not in keys]:
            found += _units(self.name, key, self.source, plurals.get(key, key))
        return found

    def write(self, language, updates):
        data, style = read_json(self._file(language))
        for (key, form), text in updates.items():
            if form is None:
                data[key] = text
            else:
                data[key] = dict(data[key]) if isinstance(data.get(key), dict) else {}
                data[key][form] = text
        write_json(self._file(language), data, style)


def _units(surface, key, language, value):
    if isinstance(value, dict):
        return [Unit(surface, key, language, text, form=form) for form, text in value.items()]
    return [Unit(surface, key, language, value)]
