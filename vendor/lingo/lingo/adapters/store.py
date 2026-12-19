"""App Store surfaces: fastlane's listing folders, the in-app-purchase JSON files, the screenshot captions JSON."""
import glob
import os

from .. import limits
from .base import Adapter, Unit, read_json, write_json

#: Fields of fastlane's review_information folder that are prose (the rest are a name, a phone number…).
REVIEW_TEXT = {"notes": "review_notes"}


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    return raw[:-1] if raw.endswith("\n") else raw


def write_text(path, text):
    """`text` into a listing's .txt file, keeping the file's own final newline (a new file gets one)."""
    newline = True
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            newline = handle.read().endswith("\n")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text.rstrip("\n") + ("\n" if newline else ""))


class FastlaneMetadataAdapter(Adapter):
    """`fastlane/metadata/<locale>/<field>.txt`, plus `review_information/notes.txt` (source only: the reviewer
    reads English)."""
    kind = "fastlane-metadata"

    def units(self):
        found = []
        for locale, language in self.locales.items():
            for field in limits.listing_fields():
                path = os.path.join(self.path(), locale, f"{field}.txt")
                if os.path.exists(path):
                    found.append(Unit(self.name, field, language, read_text(path), field=field))
        for name, field in REVIEW_TEXT.items():
            path = os.path.join(self.path(), "review_information", f"{name}.txt")
            if os.path.exists(path):
                found.append(Unit(self.name, f"review_information/{name}", self.source, read_text(path),
                                  field=field, translatable=False))
        return found

    def write(self, language, updates):
        folder = os.path.join(self.path(), self.locale_of(language))
        os.makedirs(folder, exist_ok=True)
        for (key, _form), text in updates.items():
            write_text(os.path.join(folder, f"{key}.txt"), text)


class IapJsonAdapter(Adapter):
    """`fastlane/iap/<productId>.json`: {"productId", "localizations": {locale: {"name", "description"}}}.
    Key: `<productId>/name` or `<productId>/description`."""
    kind = "iap-json"
    FIELDS = {"name": "iap_name", "description": "purchase_description"}

    def _files(self):
        return sorted(glob.glob(os.path.join(self.path(), "*.json")))

    def units(self):
        found = []
        for path in self._files():
            data, _ = read_json(path)
            product = data.get("productId", os.path.splitext(os.path.basename(path))[0])
            for locale, fields in data.get("localizations", {}).items():
                language = self.locales.get(locale, locale)
                found += [Unit(self.name, f"{product}/{name}", language, fields[name], field=field)
                          for name, field in self.FIELDS.items() if name in fields]
        return found

    def write(self, language, updates):
        locale = self.locale_of(language)
        for path in self._files():
            data, style = read_json(path)
            product = data.get("productId", os.path.splitext(os.path.basename(path))[0])
            mine = {k.split("/", 1)[1]: t for (k, _f), t in updates.items() if k.split("/", 1)[0] == product}
            if mine:
                data.setdefault("localizations", {}).setdefault(locale, {}).update(mine)
                write_json(path, data, style)


class CaptionsJsonAdapter(Adapter):
    """Screenshot captions: {locale: …} under `at` (default "captions"; "." for the file's root). A locale holds
    {shot: caption} (GrandArcade), {shot: {title, highlight, sub}} (SpeedyCards), or a list of those in the order
    of the file's `shots` (videosqueezer, HarborRush). Key: `<shot>` or `<shot>/<part>`."""
    kind = "captions-json"

    def _locales(self, data):
        at = self.spec.get("at", "captions")
        return data if at == "." else data.setdefault(at, {})

    def _shots(self, data, node):
        """A list's item names: the file's `shots` when they line up, else the positions."""
        shots = data.get("shots", [])
        return [str(s) for s in shots] if len(shots) == len(node) else [str(i) for i in range(len(node))]

    def _flat(self, data, node, prefix=""):
        items = zip(self._shots(data, node), node) if isinstance(node, list) else node.items()
        for name, value in items:
            if isinstance(value, str):
                yield prefix + name, value, "caption" if not prefix or name == "title" else f"caption_{name}"
            elif isinstance(value, (dict, list)):
                yield from self._flat(data, value, f"{prefix}{name}/")

    def units(self):
        data, _ = read_json(self.path())
        return [Unit(self.name, key, self.locales.get(locale, locale), text, field=field)
                for locale, node in self._locales(data).items() if isinstance(node, (dict, list))
                for key, text, field in self._flat(data, node)]

    def write(self, language, updates):
        data, style = read_json(self.path())
        locales = self._locales(data)
        shape = next(iter(locales.values()), {})
        target = locales.setdefault(self.locale_of(language), [{} for _ in shape] if isinstance(shape, list) else {})
        for (key, _form), text in updates.items():
            *path, leaf = key.split("/")
            node = target
            for name in path:
                node = node[self._shots(data, node).index(name)] if isinstance(node, list) else node.setdefault(name, {})
            node[leaf] = text
        write_json(self.path(), data, style)
