"""The termbase: layered term decisions (core < apple < package < project). Loading, validation, merging, recording.

A layer is a YAML file `{terms: [entry, …]}`. An entry in a higher layer may name only an `id` that a lower layer
defines plus the `languages` it decides; per language, the higher layer's decision replaces the lower one whole.
"""
import datetime
import os
import re

import yaml

KINDS = {"proper-name", "descriptive-name", "ui", "apple", "domain"}
STATUSES = {"proposed", "verified", "approved", "rejected"}
#: Statuses a translator must follow; `approved` fails the gate when broken, `verified` warns.
BINDING = {"approved", "verified"}
TERM_FIELDS = {"id", "source", "definition", "kind", "seen", "scope", "aliases", "languages", "note", "not_in"}
LANGUAGE_FIELDS = {"text", "gender", "forms", "status", "visible", "evidence", "by", "on", "rejected", "note"}

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILTIN_LAYERS = [os.path.join(HERE, "termbase", "core.yaml"), os.path.join(HERE, "apple", "terms.yaml")]


class TermbaseError(Exception):
    pass


class _Loader(yaml.SafeLoader):
    """YAML 1.1 reads `on:`, `yes`, `no` as booleans; a decision's `on:` date key must stay a string."""


_Loader.yaml_implicit_resolvers = {k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:bool"]
                                   for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
_Loader.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|True|false|False)$"),
                              list("tTfF"))


def read_layer(path):
    """The entries of one layer file; a missing optional file is an empty layer."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        try:
            data = yaml.load(handle, Loader=_Loader) or {}
        except yaml.YAMLError as error:
            raise TermbaseError(f"{path}: not valid YAML: {error}") from error
    if not isinstance(data, dict) or not isinstance(data.get("terms", []), list):
        raise TermbaseError(f"{path}: expected a mapping with a `terms:` list")
    return data.get("terms") or []


def _language_problems(where, language, decision):
    found = [f"{where}: {language}: unknown field {k!r}" for k in decision if k not in LANGUAGE_FIELDS]
    status = decision.get("status", "proposed")
    if status not in STATUSES:
        found.append(f"{where}: {language}: status {status!r} is not one of {sorted(STATUSES)}")
    if status != "rejected" and not isinstance(decision.get("text"), str):
        found.append(f"{where}: {language}: `text` is required")
    if not isinstance(decision.get("forms", {}), dict):
        found.append(f"{where}: {language}: `forms` must map a case/number to a form")
    if not isinstance(decision.get("rejected", []), list):
        found.append(f"{where}: {language}: `rejected` must be a list")
    evidence = decision.get("evidence", [])
    if not isinstance(evidence, list) or any(not isinstance(e, dict) or not (e.get("url") or e.get("note"))
                                             for e in evidence):
        found.append(f"{where}: {language}: each `evidence` item needs a url or a note")
    if status in BINDING and not (decision.get("by") and evidence):
        found.append(f"{where}: {language}: a {status} term needs `by` and at least one `evidence` item")
    return found


def entry_problems(where, entry, complete=True):
    """What is wrong with one entry. `complete` asks for source and kind (a merged entry, or a base layer's)."""
    if not isinstance(entry, dict) or not entry.get("id"):
        return [f"{where}: every entry needs an `id`"]
    where = f"{where}: {entry['id']}"
    found = [f"{where}: unknown field {k!r}" for k in entry if k not in TERM_FIELDS]
    if complete and not entry.get("source"):
        found.append(f"{where}: `source` is required")
    if complete and entry.get("kind") not in KINDS:
        found.append(f"{where}: kind {entry.get('kind')!r} is not one of {sorted(KINDS)}")
    languages = entry.get("languages", {}) or {}
    if not isinstance(languages, dict):
        return found + [f"{where}: `languages` must map a language to its decision"]
    for language, decision in languages.items():
        if not isinstance(decision, dict):
            found.append(f"{where}: {language}: expected a mapping")
        else:
            found += _language_problems(where, language, decision)
    return found


def _normalised(decision):
    decision = dict(decision)
    if isinstance(decision.get("on"), (datetime.date, datetime.datetime)):
        decision["on"] = decision["on"].isoformat()
    decision.setdefault("status", "proposed")
    return decision


def merge(layers):
    """[(name, entries)] lowest first → {id: entry}, each entry and decision tagged with the layer it came from."""
    merged, problems = {}, []
    for name, entries in layers:
        seen = set()
        for entry in entries:
            known = isinstance(entry, dict) and entry.get("id") in merged
            problems += entry_problems(name, entry, complete=not known)
            if not isinstance(entry, dict) or not entry.get("id"):
                continue
            if entry["id"] in seen:
                problems.append(f"{name}: {entry['id']}: defined twice in one layer")
            seen.add(entry["id"])
            target = merged.setdefault(entry["id"], {"languages": {}})
            for key, value in entry.items():
                if key != "languages":
                    target[key] = value
            target["layer"] = name
            for language, decision in (entry.get("languages") or {}).items():
                if isinstance(decision, dict):
                    target["languages"][language] = dict(_normalised(decision), layer=name)
    if problems:
        raise TermbaseError("\n".join(problems))
    return merged


def load(paths):
    """Builtin layers, then `paths` (package layers, then the project's), merged."""
    return merge([(path, read_layer(path)) for path in BUILTIN_LAYERS + list(paths)])


def record(path, term_id, language, decision, base=None):
    """Write one language decision for `term_id` into the layer at `path` (created if absent). When the id is new
    to every layer, `base` gives its source and kind."""
    entries = read_layer(path)
    entry = next((e for e in entries if e.get("id") == term_id), None)
    if entry is None:
        entry = {"id": term_id, **{k: v for k, v in (base or {}).items() if k != "id"}}
        entries.append(entry)
    entry.setdefault("languages", {})
    entry["languages"][language] = {k: v for k, v in decision.items() if v not in (None, [], {})}
    problems = entry_problems(path, entry, complete=False)
    if problems:
        raise TermbaseError("\n".join(problems))
    raw = "terms:\n"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            raw = handle.read()
    text = splice(raw, entry, language)
    if (yaml.load(text, Loader=_Loader) or {}).get("terms") != entries:
        raise TermbaseError(f"{path}: could not place {term_id}/{language} without disturbing the file; edit it by hand")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _block(data, indent):
    dumped = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120, default_flow_style=False)
    return "".join(" " * indent + line + "\n" for line in dumped.splitlines())


def _end(lines, start, deeper_than):
    """Index after the block starting at `start` whose continuation lines are indented more than `deeper_than`
    (trailing blank and comment lines are left to what follows)."""
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or len(lines[end]) - len(lines[end].lstrip()) > deeper_than):
        end += 1
    while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].lstrip().startswith("#")):
        end -= 1
    return end


def _list_indent(lines):
    """How deep the file lists its terms: 0 for `- id:` (yaml.safe_dump's way), 2 for `  - id:`. Two when empty."""
    for line in lines:
        found = re.match(r"^( *)- (\{\s*)?id:", line)
        if found:
            return len(found.group(1))
    return 2


def splice(raw, entry, language):
    """`raw` with `entry`'s decision for `language` written in place: only that language's lines change (a one-line
    entry is rewritten as a block; an id the file lacks is appended). Comments and layout elsewhere stay, and the
    file's own list indent is kept (MorseHero's termbase lists at column 0)."""
    lines = raw.split("\n")
    n = _list_indent(lines)
    item, key, lang = " " * n, " " * (n + 2), " " * (n + 4)
    pattern = re.compile("^" + item + r"- (\{\s*)?id: " + re.escape(entry["id"]) + r"\s*[,}]?\s*$|^" + item
                         + r"- \{\s*id: " + re.escape(entry["id"]) + r"\s*,")
    start = next((i for i, line in enumerate(lines) if pattern.match(line)), None)
    if start is None:
        return raw.rstrip("\n") + "\n" + _block([entry], n)
    end = _end(lines, start, n)
    if lines[start].startswith(item + "- {"):
        return "\n".join(lines[:start]) + "\n" + _block([entry], n) + "\n".join(lines[end:])
    new = _block({language: entry["languages"][language]}, n + 4).rstrip("\n").split("\n")
    head = next((i for i in range(start, end) if lines[i] == key + "languages:"), None)
    if head is None:
        lines[end:end] = [key + "languages:"] + new
    else:
        stop = _end(lines, head, n + 2)
        at = next((i for i in range(head + 1, stop) if lines[i].startswith(f"{lang}{language}:")), None)
        if at is None:
            lines[stop:stop] = new
        else:
            lines[at:_end(lines, at, n + 4)] = new
    return "\n".join(lines)
