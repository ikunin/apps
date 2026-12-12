"""Old-style Apple tables: `<path>/<language>.lproj/<table>.strings` (`"key" = "value";`, comments in between).

The lproj folder is named by the language itself (de, pt-BR), not by a store locale. A rewrite touches only the
values that changed; comments, order and spacing stay as written.
"""
import fnmatch
import os
import re

from .base import Adapter, Unit

_TOKEN = re.compile(r'\s*(?:(/\*.*?\*/|//[^\n]*)|"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;)', re.S)
_ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t", "r": "\r", "'": "'"}


class StringsFormatError(Exception):
    pass


def unescape(literal):
    def one(match):
        code = match.group(1)
        return chr(int(code[1:], 16)) if code[0] == "U" else _ESCAPES.get(code, "\\" + code)
    return re.sub(r"\\(U[0-9A-Fa-f]{4}|.)", one, literal, flags=re.S)


def escape(text, raw_newlines=False):
    """`raw_newlines`: the file writes line breaks as they are (multi-line literals), not as `\\n`."""
    text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    return text if raw_newlines else text.replace("\n", "\\n")


def parse(raw, path="<strings>"):
    """[(key, value, comment, (value start, value end))] in file order; anything that is not a comment or an
    entry is an error (a silently skipped line would be a lost string)."""
    entries, position, comment = [], 0, ""
    while position < len(raw):
        match = _TOKEN.match(raw, position)
        if not match or match.end() == position:
            if raw[position:].strip():
                line = raw.count("\n", 0, position) + 1
                raise StringsFormatError(f"{path}:{line}: not a `\"key\" = \"value\";` entry or a comment")
            break
        if match.group(1):
            text = match.group(1)
            comment = text[2:-2].strip() if text.startswith("/*") else text[2:].strip()
        else:
            # a comment is the entry's only when it sits right above it (a blank line makes it a section header)
            separated = raw[position:match.start(2) - 1].count("\n") > 1
            entries.append((unescape(match.group(2)), unescape(match.group(3)), "" if separated else comment,
                            match.span(3)))
            comment = ""
        position = match.end()
    return entries


class StringsAdapter(Adapter):
    kind = "strings"

    def _folder(self, language):
        """The source may live in another folder (`source_lproj: Base`, the development table)."""
        return self.spec.get("source_lproj", language) if language == self.source else self.stored(language)

    def _file(self, language):
        return os.path.join(self.path(), f"{self._folder(language)}.lproj",
                            f"{self.spec.get('table', 'Localizable')}.strings")

    def _read(self, language):
        path = self._file(language)
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as handle:
            return handle.read()

    def languages(self):
        found = {self.language_of(name[:-len(".lproj")]) for name in os.listdir(self.path())
                 if name.endswith(".lproj") and name != "Base.lproj"}
        found = {language for language in found if os.path.exists(self._file(language))}
        return sorted(found | ({self.source} if os.path.exists(self._file(self.source)) else set()))

    def units(self):
        found = [Unit(self.name, key, language, value, comment=comment, translatable=self._translatable(key))
                 for language in self.languages()
                 for key, value, comment, _ in parse(self._read(language), self._file(language))]
        # a key the source table leaves out shows itself (SwiftUI `Text("…")`): the key is the source text
        source_keys = {u.key for u in found if u.language == self.source}
        implicit = sorted({u.key for u in found} - source_keys)
        return found + [Unit(self.name, key, self.source, key, translatable=self._translatable(key)) for key in implicit]

    def _translatable(self, key):
        """False for a key lingo.yml's `source_only` globs name (a DEBUG-only string kept in the source language)."""
        return not any(fnmatch.fnmatchcase(key, glob) for glob in self.spec.get("source_only", []))

    def write(self, language, updates):
        raw = self._read(language)
        wanted = {key: text for (key, _form), text in updates.items()}
        for key, value, _, (start, end) in reversed(parse(raw, self._file(language))):
            text = wanted.pop(key, value)
            if text != value:
                raw = raw[:start] + escape(text, "\n" in raw[start:end]) + raw[end:]
        if wanted:
            raw += ("\n" if raw and not raw.endswith("\n") else "")
            raw += "".join(f'"{escape(key)}" = "{escape(text)}";\n' for key, text in wanted.items())
        os.makedirs(os.path.dirname(self._file(language)), exist_ok=True)
        with open(self._file(language), "w", encoding="utf-8") as handle:
            handle.write(raw)
