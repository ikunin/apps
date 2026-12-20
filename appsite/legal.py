"""Support, privacy and terms: the three pages every app on the store needs.

The *structure* is here and is shared. The *words* are not, and deliberately
so — a sentence in a privacy policy that has to change for one app must not
change for the others. `appsite.boilerplate` is a starting point an app copies
once and then owns.

A page is a flat list of blocks, so the three pages differ only in the blocks
they list. An app whose terms need a section about its soundfont adds one; an
app whose terms do not, does not.
"""

import html
from urllib.parse import quote

from . import security as _security
from . import warranty as _warranty
from . import website as _website
from .languages import LANGUAGES, ORIGINAL_LINK_LABEL

#: Links every app's terms and privacy pages need, so nobody retypes them.
APPLE_EULA = ("https://www.apple.com/legal/internet-services/itunes/dev/"
              "stdeula/")
APPLE_REFUNDS = "https://reportaproblem.apple.com"
GITHUB_PRIVACY = ("https://docs.github.com/site-policy/privacy-policies/"
                  "github-general-privacy-statement")


def link(href, text):
    return f'<a href="{href}">{text}</a>'


# ----------------------------------------------------------- the mailbox ---
# One address serves all the apps, so every link into it has to say which app
# it is about; a message titled "Support" could be about any of them. The app
# does not write the address or the subject — both are built from what its
# `Site.impressum` already declares, because an address written by hand in an
# app is an address that can be a placeholder (the template's own
# support@example.com reached a published terms page that way) or carry no
# subject at all.

def mail_href(site, topic=""):
    """`mailto:` for this app's support address, its subject naming the app.

    `topic` is added to that name rather than replacing it — "SpeedyCards
    terms", not "terms" — so the app is still the first thing the mailbox
    sorts on. An app whose mail is filed under something else sets
    `impressum["subject"]` once and every link follows.
    """
    it = site.impressum
    subject = it.get("subject") or site.name
    return f'mailto:{it["email"]}?subject={quote(f"{subject} {topic}".strip())}'


def mail(site, topic="", text=None):
    """The same link, written out. Reads as the address unless given words."""
    return link(mail_href(site, topic), text or html.escape(site.impressum["email"]))


# --------------------------------------------------------------- blocks ---
# Every block takes markup, not text: escaping is the caller's decision,
# because most of this prose carries <strong>, <code> and links.

def p(markup):
    return ("p", markup)


def muted(markup):
    return ("muted", markup)


def note(markup):
    return ("note", markup)


def heading(text):
    return ("h3", html.escape(text))


def bullets(items):
    return ("ul", [html.escape(item) for item in items])


def faq(pairs):
    """Question and answer pairs. Questions are text, answers are markup."""
    return ("dl", pairs)


def subheading(text):
    """A heading inside a `part` — one level under the part's own title."""
    return ("h4", html.escape(text))


def part(title, blocks, anchor=""):
    """A boxed section of a page that applies to one audience — one platform
    of several, or "all versions". Its blocks are the page's own blocks, with
    `subheading` for the headings inside it. `anchor` lets `contents` link to
    it. For an app on several platforms whose promises differ, this is what
    keeps a reader from taking the Windows paragraph as the iPhone one."""
    return ("part", (html.escape(title), anchor, blocks))


def contents(entries):
    """A short list linking to the page's parts: (anchor, label, summary).
    The summary is markup, one line, saying what that part covers."""
    return ("toc", entries)


def _part(value):
    title, anchor, blocks = value
    ident = f' id="{anchor}"' if anchor else ""
    return (f'  <div class="legal-part"{ident}>\n    <h3>{title}</h3>\n'
            + "".join("  " + line if line.strip() else line
                      for line in render(blocks).splitlines(keepends=True))
            + "  </div>\n")


def _toc(entries):
    items = "".join(f'    <li><a href="#{anchor}">{html.escape(label)}</a>'
                    f'{" — " + summary if summary else ""}</li>\n'
                    for anchor, label, summary in entries)
    return f'  <ul class="legal-toc">\n{items}  </ul>\n'


_RENDER = {
    "p": lambda v: f"  <p>{v}</p>\n",
    "muted": lambda v: f'  <p class="muted">{v}</p>\n',
    "note": lambda v: f'  <div class="note"><p>{v}</p></div>\n',
    "h3": lambda v: f"  <h3>{v}</h3>\n",
    "h4": lambda v: f"  <h4>{v}</h4>\n",
    "h3sub": lambda v: f'  <h3 class="sub">{v}</h3>\n',
    "part": _part,
    "toc": _toc,
    "ul": lambda v: "  <ul>\n" + "".join(f"    <li>{i}</li>\n" for i in v) + "  </ul>\n",
    "dl": lambda v: '  <dl class="faq">\n' + "".join(
        f"    <dt>{html.escape(q)}</dt>\n    <dd>{a}</dd>\n\n" for q, a in v
    ) + "  </dl>\n",
}

#: Blocks that open a new thought, and get a blank line above them.
_BREAK_BEFORE = {"h3", "h4", "h3sub", "note", "dl", "part", "toc"}
#: Blocks after which a blank line reads better — a dateline is not part of
#: the paragraph that follows it.
_BREAK_AFTER = {"muted"}


def render(blocks):
    out = []
    previous = None
    for kind, value in blocks:
        if out and (kind in _BREAK_BEFORE or previous in _BREAK_AFTER):
            out.append("\n")
        out.append(_RENDER[kind](value))
        previous = kind
    return "".join(out)


# ---------------------------------------------------------------- page ---

def governing(language, name):
    """The line saying which version wins. Nothing on the original."""
    clause = LANGUAGES[language].governing
    if not clause:
        return []
    # The word is English on every page, and says so: a screen reader then
    # reads it in English rather than in this page's voice.
    original = (f'<a href="../{name}" hreflang="en" lang="en">'
                f'{ORIGINAL_LINK_LABEL}</a>')
    return [muted(clause.format(link=original))]


def security(site, language):
    """"Report a security vulnerability": the kit's own words (`security.py`),
    one boxed part a link can reach at `#security`. The address and subject
    come from `mail`, like every other mailto on these pages."""
    text = _security.TEXT[language]
    body = html.escape(text["p"], quote=False).format(
        mail=mail(site, "Security"))
    return part(text["h"], [p(body)], anchor=_security.ANCHOR)


def _text(table, language):
    """A kit-spoken table's entry, escaped. Placeholders survive escaping."""
    return {k: html.escape(v, quote=False) for k, v in table[language].items()}


def website(site, language):
    """"This website": the host's logs, who is responsible, the reader's rights
    (GDPR Art. 13), in the kit's words (`website.py`). The controller and the
    supervisory authority come from the Impressum block, so no app types them."""
    it = site.impressum
    missing = [k for k in ("name", "street", "postcode", "city", "country",
                           "email", "authority", "authority_url")
               if not it.get(k)]
    if missing:
        raise SystemExit("impressum block lacks " + ", ".join(missing)
                         + " (the privacy page names the controller and the "
                         "supervisory authority from it)")
    t = _text(_website.TEXT, language)
    esc = lambda v: html.escape(v, quote=False)
    controller = ", ".join([esc(it["name"]), esc(it["street"]),
                            f'{esc(it["postcode"])} {esc(it["city"])}',
                            esc(it["country"]), mail(site, "Privacy")])
    return part(_website.TEXT[language]["h"], [
        p(t["p_static"]),
        p(t["p_logs"].format(github=link(GITHUB_PRIVACY, t["github"]))),
        p(t["p_rights"].format(controller=controller,
                               authority=link(it["authority_url"],
                                              esc(it["authority"])))),
    ], anchor=_website.ANCHOR)


def warranty(language):
    """Warranty and liability in the EU-safe form (`warranty.py`), for terms
    with nothing of their own to add. A heading and two paragraphs."""
    t = _text(_warranty.TEXT, language)
    return [heading(_warranty.TEXT[language]["h"]), p(t["p_rights"]),
            p(t["p_liability"])]


def page(site, language, name, *, title, description, headline, blocks,
         say_which_version_governs=True):
    """One legal page, in one language.

    `say_which_version_governs` exists for pages where it would be nonsense —
    a support page makes no promises — not as a way to leave it off a policy.

    Every support page ends with where to report a vulnerability (CRA Art. 14).
    It is added here, not in each app's make_site_legal.py, so no app can
    leave it off and no app carries a copy of its words. Every privacy page
    ends with "This website" (GDPR Art. 13 for the host's logs), the same way.
    """
    if name == "support.html":
        blocks = list(blocks) + [security(site, language)]
    if name == "privacy.html":
        blocks = list(blocks) + [website(site, language)]
    if say_which_version_governs:
        blocks = list(blocks) + governing(language, name)
    # A `subheading` outside any part sits right under the page's h2: an h4
    # there skips a level. It is an h3 that looks like an h4.
    blocks = [("h3sub", v) if kind == "h4" else (kind, v) for kind, v in blocks]
    body = render(blocks)
    main = (
        '<main class="legal"><div class="wrap">\n\n'
        f"<section>\n  <h2>{html.escape(headline)}</h2>\n"
        f"{body}</section>\n\n"
        "</div></main>\n"
    )
    return site.document(language, name, title=title, description=description,
                         main=main)
