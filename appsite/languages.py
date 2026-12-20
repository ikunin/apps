"""The eleven languages, and the words that are the same for every app.

Navigation labels, language names and the governing-language clause are
*chrome*: they say nothing about what an app does, so they belong to the kit
rather than to each app's text tables. The translated ones are in nav.py,
where lingo reads them. An app that adds a page of its own supplies
that page's label itself — see `Page` in chrome.py.

An app's own prose does NOT belong here. Legal text has to be read and owned
per app; a sentence that has to change for one app must not change for the
others. `appsite.boilerplate` ships a starting point to copy, not a shared
source to depend on. That distinction is the whole design: structure is
single-sourced, prose is owned.
"""

from dataclasses import dataclass

from . import nav as _nav


@dataclass(frozen=True)
class Language:
    code: str
    name: str      # endonym, for the language switcher
    locale: str    # what App Store Connect calls it
    nav: dict      # page kind -> label
    governing: str = ""   # translations say which version wins; "" for the original


# The labels and the clause are translated text, so they live in nav.py, a
# surface lingo reads and checks; this file keeps only what is not translated.
_ENDONYM_LOCALE = (
    ("en", "English", "en-US"), ("de", "Deutsch", "de-DE"),
    ("fr", "Français", "fr-FR"), ("es", "Español", "es-ES"),
    ("it", "Italiano", "it"), ("pt", "Português", "pt-BR"),
    ("ja", "日本語", "ja"), ("ko", "한국어", "ko"), ("el", "Ελληνικά", "el"),
    ("uk", "Українська", "uk"), ("ru", "Русский", "ru"),
)


def _language(code, name, locale):
    text = _nav.TEXT[code]
    nav = {key: text[key] for key in ("home", "support", "privacy", "terms")}
    nav.update(impressum="Impressum", apps=text["apps"], soon=text["soon"],
               close=text["close"])
    # The English original is never told that it is a translation.
    return Language(code, name, locale, nav,
                    "" if code == "en" else text["governing"])


# Order matters: it is the order of the language switcher and of the hreflang
# links, and English comes first because it is the original.
LANGUAGES = {code: _language(code, name, locale)
             for code, name, locale in _ENDONYM_LOCALE}

#: The word the governing-language clause links on. Deliberately "English" in
#: every language: it names the language you are about to be sent to.
ORIGINAL_LINK_LABEL = "English"
