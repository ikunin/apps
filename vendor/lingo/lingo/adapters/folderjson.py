"""Flat JSON catalogs, one folder per language: `<path>/<lang>/<file>` (the business pilot's
`locales/de/board.json`). Keys are ids; a counted string spells its forms as `key#form`
(`cards#one`, `cards#other`). Only folders named for a language lingo knows are read.

A write changes only the values given and keeps key order and the file's indentation; a new key is appended.
"""
import os

from ..languages import LANGUAGES
from .base import Adapter, Unit, read_json, write_json


class FolderJsonAdapter(Adapter):
    kind = "folder-json"
    counts = True

    def _file(self, language):
        return os.path.join(self.path(), self.stored(language), self.spec["file"])

    def _languages(self):
        names = (self.language_of(name) for name in os.listdir(self.path()) if os.path.isdir(os.path.join(self.path(), name)))
        return sorted(name for name in names if name in LANGUAGES or name == self.source)

    def units(self):
        found = []
        for language in self._languages():
            if not os.path.exists(self._file(language)):
                continue
            data, _ = read_json(self._file(language))
            for name, text in data.items():
                if isinstance(text, str):
                    key, _, form = name.partition("#")
                    found.append(Unit(self.name, key, language, text, form=form or None, translatable=self._translatable(key)))
        return found

    def write(self, language, updates):
        path = self._file(language)
        data, style = read_json(path) if os.path.exists(path) else ({}, (2, True))
        for (key, form), text in updates.items():
            data[f"{key}#{form}" if form else key] = text
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write_json(path, data, style)
