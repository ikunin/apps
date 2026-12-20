"""A project's `l10n/lingo.yml`: languages, surfaces, registers, limits. Loaded and validated once."""
import functools
import os
from dataclasses import dataclass, field

import yaml

from . import limits as field_limits, termbase
from .adapters import ADAPTERS
from .languages import LOCALES

REGISTERS = {"informal", "formal"}
#: Listing fields the appstore-aso skill writes per market; translate leaves them alone unless asked.
ASO_FIELDS = ["keywords", "subtitle", "promotional_text"]
EXAMPLE = """source: en
languages: [de, el, es, fr, it, ja, ko, pt-BR, ru, uk]
surfaces:
  app: {adapter: xcstrings, path: Sources/Resources/Localizable.xcstrings, register: informal}
"""


class ConfigError(Exception):
    pass


@dataclass
class Project:
    root: str
    source: str
    languages: list
    surfaces: dict                      # name → Adapter
    registers: dict                     # name → informal | formal
    termbase_paths: list
    lock_path: str
    limits: dict = field(default_factory=dict)
    aso_fields: list = field(default_factory=lambda: list(ASO_FIELDS))
    app: str = None
    allowed_words: list = field(default_factory=list)
    no_terms: list = field(default_factory=list)
    regional: list = field(default_factory=list)   # fr-CA, en-GB…: checked as their base language where they exist
    absent: dict = field(default_factory=dict)   # language → surface:key globs left empty there on purpose
    quiet: dict = field(default_factory=dict)   # category → surface:key globs: warnings judged right (plural you, homonyms)
    language_registers: dict = field(default_factory=dict)   # language → register, over informal surfaces
    android: list = field(default_factory=list)   # exports: {from: [surface…], res: dir} or {from: […], json: dir}

    def units(self, surfaces=None):
        return [u for name, adapter in self.surfaces.items() if not surfaces or name in surfaces
                for u in adapter.units()]

    @functools.cached_property
    def limits_table(self):
        """App Store limits with the project's overrides (raises LimitsUnavailable when the table is absent)."""
        return field_limits.limits(self.limits)

    def register(self, surface, language):
        """A formal surface stays formal (legal text); otherwise the language's register (`registers: {fr: formal}`,
        an app that says vous throughout), else the surface's."""
        own = self.registers.get(surface, "informal")
        return own if own == "formal" else self.language_registers.get(language, own)

    def terms(self):
        return termbase.load(self.termbase_paths)


def _registers(table):
    bad = sorted(language for language, register in table.items() if register not in REGISTERS)
    if bad:
        raise ConfigError(f"registers: {bad} must be one of {sorted(REGISTERS)}")
    return dict(table)


def _surface(name, spec, root, locales, source):
    if not isinstance(spec, dict) or spec.get("adapter") not in ADAPTERS:
        raise ConfigError(f"surface {name!r}: `adapter` must be one of {sorted(ADAPTERS)}")
    if "path" not in spec:
        raise ConfigError(f"surface {name!r}: `path` is required")
    if spec.get("register", "informal") not in REGISTERS:
        raise ConfigError(f"surface {name!r}: register must be one of {sorted(REGISTERS)}")
    return ADAPTERS[spec["adapter"]](name, root, spec, locales, source)


def _android(exports, surfaces, root):
    """`android:` one export or a list: `from` names surfaces (a later one overrides), and `res` or `json`."""
    exports = [exports] if isinstance(exports, dict) else list(exports or [])
    for export in exports:
        kinds = [k for k in ("res", "json") if k in export]
        wrong = [s for s in export.get("from", []) if s not in surfaces]
        inside = os.path.realpath(root) + os.sep
        targets = [os.path.realpath(os.path.join(root, str(export[k]))) for k in ("res", "json", "kotlin") if k in export]
        if not targets or not all(t.startswith(inside) for t in targets):
            raise ConfigError(f"android: {export!r} must write inside the project")
        if not str(export.get("kotlin", ".kt")).endswith(".kt"):
            raise ConfigError(f"android: {export!r}: `kotlin` is a .kt file")
        if "kotlin" in export and ("res" not in export or not export.get("package")):
            raise ConfigError(f"android: {export!r}: `kotlin` goes with `res` and needs `package` (the app's R package)")
        if len(kinds) != 1 or not export.get("from") or wrong:
            raise ConfigError(f"android: {export!r} needs `from` (surfaces of lingo.yml{', not ' + str(wrong) if wrong else ''})"
                              " and one of `res` or `json`")
    return exports


def load(root, config_path=None):
    """The project at `root`, configured by `config_path` (default `<root>/l10n/lingo.yml`)."""
    root = os.path.abspath(root)
    config_path = config_path or os.path.join(root, "l10n", "lingo.yml")
    if not os.path.exists(config_path):
        raise ConfigError(f"no {config_path}: a project adopts lingo with one, e.g.\n{EXAMPLE}")
    with open(config_path, encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data.get("languages"), list) or not isinstance(data.get("surfaces"), dict):
        raise ConfigError(f"{config_path}: `languages` (a list) and `surfaces` (a mapping) are required")
    source = data.get("source", "en")
    locales = dict(LOCALES, **(data.get("locales") or {}))
    surfaces = {name: _surface(name, spec, root, locales, source) for name, spec in data["surfaces"].items()}
    paths = [os.path.join(root, p) for p in data.get("packages", [])]
    paths.append(os.path.join(root, data.get("termbase", "l10n/termbase.yaml")))
    return Project(root=root, source=source, languages=data["languages"], surfaces=surfaces,
                   registers={n: s.get("register", "informal") for n, s in data["surfaces"].items()},
                   termbase_paths=paths, lock_path=os.path.join(root, data.get("lock", "l10n/lingo.lock.json")),
                   limits=data.get("limits") or {}, aso_fields=data.get("aso_fields", list(ASO_FIELDS)),
                   app=data.get("app"), allowed_words=data.get("allowed_words") or [],
                   no_terms=data.get("no_terms") or [], quiet=data.get("quiet") or {}, absent=data.get("absent") or {}, regional=data.get("regional") or [], language_registers=_registers(data.get("registers") or {}),
                   android=_android(data.get("android"), surfaces, root))
