"""The language tables every check reads: one copy.

Moved here from GrandGamesKit's `Scripts/l10n.py` (LANGUAGES, PLURAL_FORMS), videosqueezer's
`check_localization.py` (Han counts as Japanese, Korean may quote Han) and `apps/check_text.py`
(FOREIGN, NATIVE, OTHER_APPS). Those scripts become shims over lingo; this is the table they read.
"""
import re

SOURCE = "en"
#: The eleven languages the apps speak (and their App Store listings).
LANGUAGES = ["en", "de", "el", "es", "fr", "it", "ja", "ko", "pt-BR", "ru", "uk"]

#: Plural categories a counted noun needs per language; a missing one never fires and shows the wrong form.
#: Languages not listed need {"one", "other"}.
PLURAL_FORMS = {
    "ru": {"one", "few", "many", "other"},
    "uk": {"one", "few", "many", "other"},
    "el": {"one", "other"},
    "ja": {"other"},
    "ko": {"other"},
}


def plural_forms(language):
    return PLURAL_FORMS.get(language, {"one", "other"})


#: App Store / fastlane locale folder → language. A project may extend it in lingo.yml (`locales:`).
LOCALES = {
    "en-US": "en", "de-DE": "de", "el": "el", "es-ES": "es", "fr-FR": "fr", "it": "it",
    "ja": "ja", "ko": "ko", "pt-BR": "pt-BR", "ru": "ru", "uk": "uk",
    # store variants, read only by a project that lists them under `regional:`
    "fr-CA": "fr-CA", "es-MX": "es-MX", "en-GB": "en-GB", "en-AU": "en-AU", "en-CA": "en-CA",
}

#: Scripts a language should never contain unless it is native to it. Latin is omitted deliberately: brand
#: names, "Game Center", "HEVC", "MB" are Latin in every language, and flagging them makes the check useless.
FOREIGN = {
    "Cyrillic": re.compile(r"[Ѐ-ӿ]"),
    "Kana": re.compile(r"[぀-ヿ]"),
    "Han": re.compile(r"[一-鿿]"),
    "Hangul": re.compile(r"[가-힯ᄀ-ᇿ]"),
    "Greek": re.compile(r"[Ͱ-Ͽἀ-῿]"),
}
#: Which of those each language legitimately writes in. Japanese uses Han and Kana; Korean Hangul and, rarely, Han.
NATIVE = {
    "ja": {"Kana", "Han"}, "ko": {"Hangul", "Han"},
    "el": {"Greek"}, "uk": {"Cyrillic"}, "ru": {"Cyrillic"},
}

#: Words that mean one app and would be nonsense in another. Extend when an app joins the family.
#: (The family's app *names* are data: termbase/core.yaml, kind proper-name, scope family.)
OTHER_APPS = {
    "tappymusic": ["melody", "melodies", "clipart", "soundfont", "nursery"],
    "harborrush": ["harbor", "harbour", "iceberg", "berth"],
    "speedycards": ["shuffle", "solitaire", "deck of cards"],
}


def base(language):
    """"pt-BR" → "pt": the script tables are per language, not per region."""
    return language.split("-")[0]


def word_bounded(language):
    """Whether a term can be matched on word boundaries (Japanese and Korean attach particles to it)."""
    return base(language) not in {"ja", "ko", "zh"}


def inflects(language):
    """Whether a noun changes beyond a plural ending (cases, umlauts): there a word may only be matched by its start."""
    return base(language) in {"ru", "uk", "el", "de", "pl", "cs", "fi", "hu", "tr"}


def compounds(language):
    """Whether a term may end a compound word (German "Glücksmünze" for "Münze")."""
    return base(language) in {"de", "nl", "sv", "da", "nb"}
