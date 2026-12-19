"""Markdown pages, one folder per language with the same file names: `<path>/<lang>/<name>.md` (the business
pilot's help topics). A page's units are the front-matter fields `fields:` names (default title, summary) and
its body: keys `<name>:title`, `<name>:body`. Every other front-matter line (ids, links, screens) is the
source's and is copied unchanged when a language's page is first written.
"""
import os
import re

from ..languages import LANGUAGES
from .base import Adapter, Unit

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def split(raw):
    """([(field, value)…], body) of a page. Pure."""
    found = FRONT.match(raw)
    if not found:
        return [], raw
    lines = [line.partition(":") for line in found.group(1).splitlines()]
    return [(name.strip(), value.strip()) for name, _, value in lines], raw[found.end():]


def join(front, body):
    return "---\n" + "".join(f"{name}: {value}\n" for name, value in front) + "---\n" + body


class MarkdownFolderAdapter(Adapter):
    kind = "md-folder"

    def _fields(self):
        return self.spec.get("fields", ["title", "summary"])

    def _page(self, language, name):
        return os.path.join(self.path(), self.stored(language), name + ".md")

    def _names(self):
        folder = os.path.join(self.path(), self.stored(self.source))
        return sorted(n[:-3] for n in os.listdir(folder) if n.endswith(".md"))

    def _languages(self):
        names = (self.language_of(name) for name in os.listdir(self.path()) if os.path.isdir(os.path.join(self.path(), name)))
        return sorted(name for name in names if name in LANGUAGES or name == self.source)

    def units(self):
        found = []
        for language in self._languages():
            for name in self._names():
                if not os.path.exists(self._page(language, name)):
                    continue
                front, body = split(open(self._page(language, name), encoding="utf-8").read())
                found += [Unit(self.name, f"{name}:{field}", language, value)
                          for field, value in front if field in self._fields()]
                found.append(Unit(self.name, f"{name}:body", language, body))
        return found

    def write(self, language, updates):
        for name in sorted({key.rpartition(":")[0] for key, _ in updates}):
            target = self._page(language, name)
            raw = open(target if os.path.exists(target) else self._page(self.source, name), encoding="utf-8").read()
            front, body = split(raw)
            front = [(field, updates.get((f"{name}:{field}", None), value)) for field, value in front]
            body = updates.get((f"{name}:body", None), body)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(join(front, body))
