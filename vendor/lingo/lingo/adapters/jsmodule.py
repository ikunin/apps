"""A web game's language tables: `<path>/<file>.js`, each `export default {` with one `"key": "value",` per line
(skipling's js/lang). `files:` maps a language to its file's name where they differ ({pt-BR: pt}).

Strings are JSON strings; a rewrite touches only the lines whose value changed, and a new key goes in above the
closing brace.
"""
import json
import os
import re

from .base import Adapter, Unit

_ENTRY = re.compile(r'^(\s*)("(?:[^"\\]|\\.)*")(\s*:\s*)("(?:[^"\\]|\\.)*")(,?\s*)$')
_OTHER = re.compile(r"^\s*(//.*)?$|^export default \{\s*$|^\};?\s*$")


class JsModuleError(Exception):
    pass


def parse(lines, path="<module>"):
    """{key: (line index, value)}; any line that is not an entry, a comment or the braces is an error."""
    entries = {}
    for index, line in enumerate(lines):
        match = _ENTRY.match(line)
        if match:
            entries[json.loads(match.group(2))] = (index, json.loads(match.group(4)))
        elif not _OTHER.match(line):
            raise JsModuleError(f"{path}:{index + 1}: not a `\"key\": \"value\",` line")
    return entries


class JsModuleAdapter(Adapter):
    kind = "js-module"

    def _file(self, language):
        return os.path.join(self.path(), self.stored(language) + ".js")

    def _languages(self):
        return sorted(self.language_of(name[:-3]) for name in os.listdir(self.path()) if name.endswith(".js"))

    def _lines(self, language):
        with open(self._file(language), encoding="utf-8") as handle:
            return handle.read().split("\n")

    def units(self):
        return [Unit(self.name, key, language, value)
                for language in self._languages()
                for key, (_, value) in parse(self._lines(language), self._file(language)).items()]

    def write(self, language, updates):
        if not os.path.exists(self._file(language)):
            raise JsModuleError(f"{self._file(language)} does not exist: create it (and wire it in) by hand first")
        lines = self._lines(language)
        entries = parse(lines, self._file(language))
        added = []
        for (key, _form), text in updates.items():
            if key not in entries:
                added.append(f'  {json.dumps(key, ensure_ascii=False)}: {json.dumps(text, ensure_ascii=False)},')
            elif entries[key][1] != text:
                index = entries[key][0]
                head, name, colon, _, tail = _ENTRY.match(lines[index]).groups()
                lines[index] = head + name + colon + json.dumps(text, ensure_ascii=False) + tail
        if added:
            closing = max(i for i, line in enumerate(lines) if line.startswith("}"))
            last = max(i for i, _ in entries.values())
            if not lines[last].rstrip().endswith(","):
                lines[last] = lines[last].rstrip() + ","
            lines[closing:closing] = added
        with open(self._file(language), "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
