"""Every word a translated page publishes went through lingo.

lingo checks the text where it is kept: the dicts, the listing, the
catalogues. What it cannot see is the page that comes out of the build. A
sentence hard-coded in a template, a data table nobody made a surface of, a
fallback that rendered the English: each builds cleanly and ships in English on
a French page. So this reads the pages back.

On every translated page, a text that is word for word the English page's is
English left behind, unless one of three things says it is meant to be:

  · **lingo kept it.** The same unit carries it in its English source and in
    this language's translation, so a translator left it on purpose (a game's
    title, a proper name inside a sentence). A match with some other unit does
    not count: that is a coincidence, not a decision.
  · **The kit put it there verbatim.** The app's name, the copyright line, the
    device labels, "Impressum", the operator's data. Values, not text.
  · **The markup says it is in another language** (`lang="de"` on the
    Impressum's German body, `lang="en"` on the word "English").

Data is not language either: an address, a domain, a number.

lingo itself runs here too (`lingo check` and `lingo export`), for the app's
own surfaces and for the kit's, so a stale or broken translation stops the
build instead of being published.
"""

import html
import json
import os
import re
import subprocess
from html.parser import HTMLParser

from . import stores
from .languages import LANGUAGES

#: The kit's own surfaces: this checkout of the kit, which holds l10n/lingo.yml.
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "source", "track", "wbr"}
_NOT_PROSE = {"script", "style", "code", "pre"}
_DATA = re.compile(r"^[\w.+-]+@[\w.-]+$"                 # an address
                   r"|^(https?://)?[\w-]+(\.[\w-]+)+(/\S*)?$")  # a domain or URL
_NUMBERED = re.compile(r"^\d+(\.\d+)*\.?\s+")          # "3. " before a heading
_EDGES = re.compile(r"^[\W_]+|[\W_]+$")                # "♪ ", " ·", quotes, dashes
_LETTERS = re.compile(r"[^\W\d_]{2}")


class _Texts(HTMLParser):
    """The text nodes a reader of this language meets, whitespace collapsed.

    Skips what is not prose (scripts, code) and anything inside an element
    whose `lang` is not the page's own.
    """

    def __init__(self, language):
        super().__init__()
        self.language = language
        self.stack = []        # (tag, skipped)
        self.found = []

    def handle_starttag(self, tag, attrs):
        if tag in _VOID:
            return
        lang = dict(attrs).get("lang")
        foreign = tag in _NOT_PROSE or (lang is not None and lang != self.language)
        inherited = bool(self.stack) and self.stack[-1][1]
        self.stack.append((tag, foreign or inherited))

    def handle_endtag(self, tag):
        if not any(open_tag == tag for open_tag, _ in self.stack):
            return
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        if self.stack and self.stack[-1][1]:
            return
        text = " ".join(data.split())
        if text:
            self.found.append(text)


def texts(markup, language):
    parser = _Texts(language)
    parser.feed(markup)
    return parser.found


def _plain(text):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def kept(units, source="en"):
    """{language: [(translation, source)]} for every translated unit, as plain
    text, beside its own source: what `left_behind` asks "did lingo keep it?"
    of. A language with a region (pt-BR) is filed under the page's code (pt)."""
    sources = {(u["surface"], u["key"], u.get("form")): _plain(u["text"])
               for u in units if u["language"] == source}
    found = {}
    for unit in units:
        if unit["language"] == source:
            continue
        original = sources.get((unit["surface"], unit["key"], unit.get("form")))
        if original is not None:
            found.setdefault(unit["language"].split("-")[0], []).append(
                (_plain(unit["text"]), original))
    return found


def verbatim(site):
    """The values the kit renders the same in every language."""
    values = {_plain(site.chrome.brand), site.name, "Impressum",
              _plain(site.chrome.copyright)}
    values |= {html.unescape(label) for label, _ in stores.PLATFORMS.values()}
    values |= {str(v) for v in site.impressum.values() if isinstance(v, str)}
    return {" ".join(v.split()) for v in values if v}


def _only(text, allowed):
    """True when the text is nothing but allowed values and punctuation:
    "Impressum — Grand Soirée" is two of them and a dash."""
    rest = text
    for value in sorted(allowed, key=len, reverse=True):
        # Whole words only: a short value ("D", a country code) must not eat
        # the letters out of an English sentence and wave it through.
        rest = re.sub(r"(?<!\w)" + re.escape(value) + r"(?!\w)", " ", rest)
    return not _LETTERS.search(rest)


def left_behind(english, translated, language, kept_here, allowed):
    """The texts of a translated page that are the English page's, unexplained."""
    original = set(texts(english, "en"))
    # A unit lingo keeps whole (its translation is its source: German's
    # "Support") is a piece a composed text may be built of, like a value.
    pieces = set(allowed) | {mine for mine, theirs in kept_here if mine == theirs}
    found = []
    for text in texts(translated, language):
        # The page's decoration is not the text: a credit's "♪ … ·", a
        # title's quotes. A term or a unit holds the name, not the punctuation.
        bare = _EDGES.sub("", _NUMBERED.sub("", text))
        if text not in original or not _LETTERS.search(bare) or _DATA.match(bare):
            continue
        if _only(bare, pieces):
            continue
        if any(bare in mine and bare in theirs for mine, theirs in kept_here):
            continue
        found.append(text)
    return found


def _html_lang(markup):
    match = re.search(r'<html lang="([^"]+)"', markup)
    return match.group(1) if match else None


def check_pages(site, units, terms=None):
    """Every translated page against its English page.

    `terms` is lingo's `verbatim` table ({language: [text]}): the proper names
    and the terms decided to stay as their source in that language.
    """
    problems = []
    keep = kept(units)
    values = verbatim(site)
    decided = {}
    for code, found in (terms or {}).items():
        decided.setdefault(code.split("-")[0], set()).update(found)
    for language in site.languages:
        if language == "en" or not os.path.isdir(os.path.join(site.out, language)):
            continue
        for name in sorted(os.listdir(os.path.join(site.out, language))):
            english_path = os.path.join(site.out, name)
            if not name.endswith(".html") or not os.path.exists(english_path):
                continue
            with open(english_path, encoding="utf-8") as handle:
                english = handle.read()
            with open(os.path.join(site.out, language, name), encoding="utf-8") as handle:
                translated = handle.read()
            # Only a page that says it is English against one that says it is
            # this language: anything else is not a translation of the other.
            if _html_lang(english) != "en" or _html_lang(translated) != language:
                continue
            allowed = values | decided.get(language, set())
            for text in left_behind(english, translated, language,
                                    keep.get(language, []), allowed):
                shown = text if len(text) <= 80 else text[:77] + "…"
                problems.append(
                    f"{site.out}/{language}/{name}: “{shown}” is the English page's "
                    "text and no lingo unit or term keeps it — translate it through lingo, or decide it as a term kept as written")
    return problems


# ------------------------------------------------------------- lingo runs ---

def _lingo(root):
    return os.path.join(root, "vendor", "lingo", "bin", "lingo")


def projects(app="."):
    """(label, folder) for each lingo project whose text this site publishes:
    the app's own, and the kit's."""
    return [("app", os.path.abspath(app)), ("kit", KIT)]


def run_lingo(binary, folder, *args):
    return subprocess.run([binary, *args], cwd=folder, capture_output=True, text=True)


def check_lingo(app=".", run=run_lingo):
    """`lingo check` in each project, and every unit for the page check.

    Returns (problems, units, terms), terms being lingo's `verbatim` table
    merged over both projects. `units` is None when this lingo copy cannot
    export its terms yet: the page check is then skipped and says so, while
    `lingo check` still stops the build. (Every app's copy reaches 0b75c34
    at its next lingo-bump; then the skip can go.) The app's vendored lingo runs both, so the kit
    is checked by the same lingo the app is pinned to.
    """
    binary = _lingo(os.path.abspath(app))
    if not os.path.exists(binary):
        return [f"{binary}: missing — the app's lingo copy (lingo-bump)"], [], {}
    problems, units, terms = [], [], {}
    exports = True
    for label, folder in projects(app):
        if not os.path.exists(os.path.join(folder, "l10n", "lingo.yml")):
            problems.append(f"{label}: {folder}/l10n/lingo.yml missing — "
                            "every published word goes through lingo")
            continue
        result = run(binary, folder, "check")
        if result.returncode != 0:
            tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
            problems.append(f"{label}: lingo check failed\n        " + "\n        ".join(tail))
        exported = run(binary, folder, "export")
        payload = json.loads(exported.stdout) if exported.returncode == 0 else {}
        if "verbatim" not in payload:
            exports = False
            continue
        units += payload["units"]
        for code, found in payload["verbatim"].items():
            terms.setdefault(code, set()).update(found)
    return problems, (units if exports else None), terms


def main(site, app="."):
    """(problems, ok lines) for check.main."""
    problems, units, terms = check_lingo(app)
    if problems:
        return problems, []
    if units is None:
        return [], ["lingo check passes for the app's text and the kit's",
                    "SKIPPED the translated-page check: this app's lingo copy is "
                    "older than 0b75c34 and cannot export its units (lingo-bump)"]
    problems = check_pages(site, units, terms)
    return problems, ["lingo check passes for the app's text and the kit's",
                      "no translated page carries English that lingo did not keep"]
