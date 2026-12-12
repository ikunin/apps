"""The app's configuration, and the document every page is poured into.

One `Site` per app, built once in that app's `site_config.py`. Everything the
kit needs to know about an app is here; nothing about a particular app is
anywhere else in the kit.
"""

import os
from dataclasses import dataclass, field

from .blocks import ZOOM_CLOSE
from .chrome import Chrome, plain
from .languages import LANGUAGES


@dataclass(frozen=True)
class Site:
    chrome: Chrome
    #: Directory the pages are written to, relative to the app repository root.
    out: str = "site"
    #: Where the App Store listing text lives. fastlane's layout; TappyMusic
    #: mirrors it under Marketing/.
    metadata: str = os.path.join("fastlane", "metadata")
    theme_color: str = "#07060d"
    #: Either may be empty, and then that <link> is not written. The portfolio
    #: at the root of the Pages site has one SVG mark and no touch icon; an app
    #: has both, so its pages do not move.
    favicon: str = "img/favicon-32.png"
    favicon_sizes: str = "32x32"
    apple_touch: str = "img/apple-touch-icon.png"
    stylesheet: str = "style.css"
    #: CSS custom properties to override the kit's defaults — `{"accent":
    #: "#fed508"}`. Empty means the kit's palette, unchanged.
    palette: dict = field(default_factory=dict)
    #: § 5 DDG provider identification: name, street, postcode, city, country,
    #: phone, email, app — and optionally vat and subject. One operator, one
    #: address; see appsite/impressum.py for why this is shared and not owned.
    #: `authority` and `authority_url` name the data-protection supervisory
    #: authority; every privacy page needs them (`legal.website`).
    impressum: dict = field(default_factory=dict)
    #: Language codes this site is built in, in switcher order. The default is
    #: every language the kit knows.
    languages: tuple = tuple(LANGUAGES)
    #: The App Store listing, if the app is live. It becomes a button at the
    #: top of every page and the button on this app's portfolio card; empty
    #: writes neither, so an unreleased app carries no dead link.
    store: str = ""
    #: An app that ships as SEVERAL App Store records — iPhone, Mac, Apple TV —
    #: has a listing per platform, and one badge can only point at one of them.
    #: Give them all: (("ios", url), ("mac", url), ("tv", url)), in the order
    #: they should be offered. Left empty, `store` behaves exactly as it always
    #: has, which is what every single-platform app wants.
    stores: tuple = ()
    #: Where the other apps are, relative to this site's root — "../" when the
    #: sites are published side by side. Becomes one link in the header of
    #: every page. Empty writes nothing.
    more_apps: str = ""

    def __post_init__(self):
        # One source for the language list. An app sets `languages` on the
        # Site; the Chrome needs the same list for the switcher and the
        # hreflang links. Pushing it down here means the two cannot be set
        # inconsistently — the failure mode being a switcher that links to
        # pages the build never produced. Unconditional: the default is
        # every language the kit knows, so this is a no-op for every app
        # that predates the field. Frozen dataclass, hence __setattr__.
        if not self.chrome.languages:
            object.__setattr__(self.chrome, "languages", tuple(self.languages))
        # Same push-down, same reason: an app states its platforms once.
        if not self.chrome.stores:
            object.__setattr__(self.chrome, "stores", tuple(self.stores))

    def directory(self, language):
        return self.out if language == "en" else os.path.join(self.out, language)

    def document(self, language, current, *, title, description, main):
        """A complete page. `main` is the whole <main> element."""
        header, footer, alternates, root = self.chrome.render(
            language, current, store=self.store, more_apps=self.more_apps)
        # A page that exists in one language declares no alternates, and must
        # not leave a blank line in <head> where they would have been.
        alternates = f"{alternates}\n" if alternates else ""
        # The word every enlarged screenshot's close button is labelled by,
        # once per page and only on a page that has one, so the others stay
        # byte-identical (blocks.zoomable).
        if f'aria-labelledby="{ZOOM_CLOSE}"' in main:
            word = LANGUAGES[language].nav["close"]
            main += f'<span hidden id="{ZOOM_CLOSE}">{word}</span>\n'
        icons = ""
        if self.favicon:
            icons += (f'<link rel="icon" href="{root}{self.favicon}" '
                      f'sizes="{self.favicon_sizes}">\n')
        if self.apple_touch:
            icons += f'<link rel="apple-touch-icon" href="{root}{self.apple_touch}">\n'
        return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="{self.theme_color}">
{icons}<link rel="stylesheet" href="{root}{self.stylesheet}">
{alternates}</head>
<body>

{header}
{main}
{footer}
</body>
</html>
"""

    def write(self, language, name, markup):
        directory = self.directory(language)
        os.makedirs(directory, exist_ok=True)
        with open(os.path.join(directory, name), "w", encoding="utf-8") as handle:
            handle.write(markup)

    @property
    def name(self):
        """The app's name as a person would type it.

        The § 5 block names the app and the header carries the same name as
        markup, so this is `impressum["app"]` with the brand as a fallback —
        an expression three call sites had written out by hand, one of which
        (`legal.mail_href`) had neither half of it and raised `KeyError` on a
        config without an `app` key, which is every config the template ships.
        """
        return plain(self.impressum.get("app") or self.chrome.brand)

    def local(self, language, name):
        """A link from a page in `language` to a sibling page.

        Beside it if that page is translated, at the root if it is not — the
        one place that rule is written down for page bodies, as `Chrome` is for
        the navigation.
        """
        translated = {page.file for page in self.chrome.pages if page.translated}
        if language == "en" or name in translated:
            return name
        return f"../{name}"
