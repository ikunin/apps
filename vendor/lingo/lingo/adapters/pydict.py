"""Text held in a Python module as a dict literal: `NAME = {"en": {…}, "de": {…}}` (the appsite `site_text_*.py`
modules and `T` in `make_site_translations.py`).

Read with `ast`, never imported. A write replaces only the string constants whose text changed, at their exact
place in the file, so the code and comments around the data stay as written. With `translations:` (JustTalk)
the module holds the source language only and each other language is `<translations>/<lang>.json`, whose
`section` mirrors the source's shape.

Key: the path inside a language, `sections/0/1` (the variable's name when a language holds one string).
`field:` names the App Store limit every value is held to (`purchase_description` for IAP descriptions).
"""
import ast
import glob
import os
import re

from .base import Adapter, Unit, read_json, write_json


class PythonDictError(Exception):
    pass


def _walk(node, prefix=""):
    """(key path, Constant node) of every string inside a literal's node."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        yield prefix.rstrip("/"), node
    elif isinstance(node, ast.Dict):
        for key, value in zip(node.keys, node.values):
            if isinstance(key, ast.Constant):
                yield from _walk(value, f"{prefix}{key.value}/")
    elif isinstance(node, (ast.List, ast.Tuple)):
        for index, value in enumerate(node.elts):
            yield from _walk(value, f"{prefix}{index}/")


def _flat(value, prefix=""):
    """(key path, text) of every string inside plain data (a JSON translation)."""
    if isinstance(value, str):
        yield prefix.rstrip("/"), value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _flat(item, f"{prefix}{key}/")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _flat(item, f"{prefix}{index}/")


def literal(text, quote):
    """`text` as a one-line Python string literal in the file's quote style."""
    body = text.replace("\\", "\\\\").replace(quote, "\\" + quote).replace("\n", "\\n").replace("\t", "\\t")
    return quote + body + quote


def wrapped(text, quote, column, indent, width):
    """`text` as implicitly concatenated literals, broken between words so no line passes `width` (the first
    line starts at `column`, the others at `indent`): a value the file wrapped stays wrapped."""
    lines, current, used = [], "", column
    for word in re.findall(r"\S+\s*|\s+", text):
        piece = literal(current + word, quote)
        if current and used + len(piece) > width:
            lines.append(literal(current, quote))
            current, used = word, len(indent)
        else:
            current += word
    lines.append(literal(current, quote))
    return ("\n" + indent).join(lines)


def languages(source, name, path="<module>"):
    """{language: Dict node} of the module's `name = {…}`."""
    for statement in ast.parse(source).body:
        if isinstance(statement, ast.Assign) and any(getattr(t, "id", None) == name for t in statement.targets):
            if not isinstance(statement.value, ast.Dict):
                break
            return {k.value: v for k, v in zip(statement.value.keys, statement.value.values)
                    if isinstance(k, ast.Constant)}
    raise PythonDictError(f"{path}: no `{name} = {{…}}` dict literal")


def _width(lines):
    """The width a wrapped value is filled to: its longest ordinary line. A line far past the others (left by an
    earlier edit) is not the file's width, or every rewrite would copy it."""
    lengths = sorted(map(len, lines))
    usual = lengths[len(lengths) // 2] * 1.5
    return max(n for n in lengths if n <= usual)


def replace(source, changes):
    """`source` with each Constant node in `changes` ({node: new text}) rewritten in place; a value written over
    several lines is re-wrapped to the same indent and width."""
    data = source.encode("utf-8")
    starts = [0]
    for line in data.split(b"\n"):
        starts.append(starts[-1] + len(line) + 1)
    for node, text in sorted(changes.items(), key=lambda item: (item[0].lineno, item[0].col_offset), reverse=True):
        begin = starts[node.lineno - 1] + node.col_offset   # ast offsets count UTF-8 bytes
        end = starts[node.end_lineno - 1] + node.end_col_offset
        quote = '"' if data[begin:end].lstrip(b"rRbBuU")[:1] == b'"' else "'"
        new = literal(text, quote)
        if node.end_lineno > node.lineno:
            spanned = data[starts[node.lineno - 1]:starts[node.end_lineno] - 1].decode("utf-8").split("\n")
            last = spanned[-1]
            column = len(data[starts[node.lineno - 1]:begin].decode("utf-8"))
            new = wrapped(text, quote, column, last[:len(last) - len(last.lstrip())], _width(spanned))
        data = data[:begin] + new.encode("utf-8") + data[end:]
    return data.decode("utf-8")


class PythonDictAdapter(Adapter):
    kind = "python-dict"

    def _source(self):
        with open(self.path(), encoding="utf-8") as handle:
            return handle.read()

    def _tree(self, source):
        return languages(source, self.spec.get("var", "T"), self.path())

    def _json_files(self):
        folder = self.path(self.spec["translations"])
        return {self.language_of(os.path.splitext(os.path.basename(p))[0]): p
                for p in sorted(glob.glob(os.path.join(folder, "*.json")))}

    def units(self):
        tree = self._tree(self._source())
        var, field = self.spec.get("var", "T"), self.spec.get("field")
        found = [Unit(self.name, key or var, self.language_of(lang), node.value, field=field)
                 for lang, branch in tree.items() for key, node in _walk(branch)]
        if "translations" in self.spec:
            for lang, path in self._json_files().items():
                section = read_json(path)[0].get(self.spec["section"], {})
                found += [Unit(self.name, key or var, lang, text, field=field) for key, text in _flat(section)]
        return found

    def write(self, language, updates):
        var = self.spec.get("var", "T")
        wanted = {"" if key == var else key: text for (key, _form), text in updates.items()}
        if "translations" in self.spec:
            return self._write_json(language, wanted)
        source = self._source()
        branch = self._tree(source).get(self.stored(language))
        nodes = dict(_walk(branch)) if branch is not None else {}
        absent = sorted(set(wanted) - set(nodes))
        if absent:
            raise PythonDictError(f"{self.path()}: {language} has no {absent[:3]}: add the entries by hand "
                                  "(copy the source block), then translate")
        changes = {nodes[k]: t for k, t in wanted.items() if nodes[k].value != t}
        if changes:
            with open(self.path(), "w", encoding="utf-8") as handle:
                handle.write(replace(source, changes))

    def _write_json(self, language, wanted):
        path = self._json_files().get(language)
        if path is None:
            raise PythonDictError(f"no {language}.json in {self.spec['translations']}: create it by hand first")
        data, style = read_json(path)
        for key, text in wanted.items():
            *names, leaf = key.split("/")
            node = data.setdefault(self.spec["section"], {})
            for name in names:
                node = node[int(name)] if isinstance(node, list) else node.setdefault(name, {})
            node[int(leaf) if isinstance(node, list) else leaf] = text
        write_json(path, data, style)
