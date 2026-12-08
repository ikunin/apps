"""The landing page, as a vocabulary rather than a template.

A landing page is where two apps differ most, so this is deliberately not one
fixed shape with holes in it. It is the set of pieces the stylesheet knows how
to draw — hero, cards, showcase, note, lockup, stats — and each app composes
the ones it needs, in the order it needs them.

Every function returns markup. Text that comes from an app's copy is escaped
by the caller where it is plain and passed through where it carries <strong>
or a link, which is the same bargain `legal.py` makes.
"""

import html
import re

#: The id of the hidden word that names every enlarged view's close button.
#: `Site.document` writes it, in the page's language, on a page that has one.
ZOOM_CLOSE = "zoom-close"


def button(label, href, ghost=False):
    kind = "button ghost" if ghost else "button"
    return f'<a class="{kind}" href="{href}">{html.escape(label)}</a>'


def actions(buttons, *, style=""):
    attr = f' style="{style}"' if style else ""
    inner = "".join(f"    {b}\n" for b in buttons)
    return f'  <div class="actions"{attr}>\n{inner}  </div>\n'


def zoomable(src, alt, w, h, loading):
    """A screenshot that opens full size over the page: (thumbnail, view).

    No script — every app's privacy policy says its pages embed none. The
    thumbnail is a button naming a popover, and the browser does the rest: the
    top layer, Esc, a tap outside, focus going back. A browser without
    popovers sees the thumbnail and nothing else (the stylesheet hides the
    view). The view reuses the same file, which the apps ship at twice the
    size it is drawn, so it is never let past twice its drawn width; the alt
    text becomes its caption, and the enlarged copy is `alt=""` so a screen
    reader is told once.
    """
    ident = "zoom-" + re.sub(r"[^a-z0-9]+", "-", src.lower()).strip("-")
    alt = html.escape(alt)
    thumb = (f'<button class="zoom" type="button" popovertarget="{ident}">'
             f'<img src="{src}" alt="{alt}" width="{w}" height="{h}" '
             f'loading="{loading}"></button>')
    view = (f'  <div popover id="{ident}" class="zoom-view" '
            f'style="--ratio: {w / h:.4f}; --most: {2 * w}px">'
            f'<button class="zoom-shut" type="button" popovertarget="{ident}" '
            f'popovertargetaction="hide" aria-labelledby="{ZOOM_CLOSE}">'
            f'<img src="{src}" alt="" width="{w}" height="{h}" loading="lazy">'
            '<span class="zoom-x" aria-hidden="true">×</span></button>'
            f"<figcaption>{alt}</figcaption></div>\n")
    return thumb, view


def shots(images, *, wide=False):
    """The screenshots under the hero. Each: (src, alt, w, h, loading).

    Portrait shots are fanned, which reads as a phone. `wide=True` lays
    landscape shots out as a grid instead — three fanned letterboxes are a
    stack of slivers with nothing visible in them. Each opens full size
    (`zoomable`).
    """
    pairs = [zoomable(*image) for image in images]
    figures = "".join(f"    <figure>{thumb}</figure>\n" for thumb, _ in pairs)
    kind = "shots wide" if wide else "shots"
    return (f'  <div class="{kind}">\n{figures}  </div>\n'
            + "".join(view for _, view in pairs))


def stats(pairs):
    """Big numbers. Each: (value, label). A zero is worth showing — "0 trackers"
    is a claim, and the stylesheet gives it the same weight as the rest."""
    rows = "".join(
        f"    <div><b>{value}</b><span>{html.escape(label)}</span></div>\n"
        for value, label in pairs
    )
    return f'  <div class="stats">\n{rows}  </div>\n'


def hero(*, headline, lead, eyebrow=None, emblem=None, buttons=None, parts=()):
    """The top of the page.

    `headline` is markup — it usually carries a <span class="glow"> on the half
    of the line that should catch light. `buttons` sits directly under the
    lead; each of `parts` is separated from what precedes it by a blank line,
    because they are separate objects on the page rather than one block of
    text.
    """
    out = ['<div class="hero wrap">\n']
    if emblem:
        src, w, h = emblem
        out.append('  <div class="emblem">\n'
                   f'    <img src="{src}" alt="" width="{w}" height="{h}" '
                   'loading="eager">\n  </div>\n')
    if eyebrow:
        out.append(f'  <p class="eyebrow">{html.escape(eyebrow)}</p>\n')
    out.append(f"  <h1>{headline}</h1>\n")
    # A page whose headline says the whole thing gets no lead rather than an
    # empty paragraph under it.
    if lead:
        out.append(f'  <p class="lead">{html.escape(lead)}</p>\n')
    if buttons:
        out.append(buttons)
    for part in parts:
        out.append("\n" + part)
    out.append("</div>\n")
    return "".join(out)


def cards(entries):
    """Three-across feature cards. Each: (title, body), or (title, body, foot);
    title may be markup.

    `foot` is markup pinned to the bottom of its card — a store badge, say — so
    a row of cards lines its feet up whatever each body's length.
    """
    def one(title, body, foot=None):
        if foot is None:
            return (f'    <div class="card">\n      <h3>{title}</h3>\n'
                    f"      <p>{body}</p>\n    </div>\n")
        return (f'    <div class="card has-foot">\n      <h3>{title}</h3>\n'
                f"      <p>{body}</p>\n"
                f'      <div class="card-foot">{foot}</div>\n    </div>\n')
    inner = "".join(one(*entry) for entry in entries)
    return f'  <div class="cards">\n{inner}  </div>\n'


def gallery(tiles, *, heading=None, lead=None):
    """Every game, program or screen an app offers, as a grid: each tile a
    screenshot that opens full size (`zoomable`), its name, and one line.
    Each: (src, alt, w, h, title, line); title and line are plain text. A
    catalogue in groups gives each grid its group's `heading` (plain text) and
    a `lead` line under it (markup).

    For the whole catalogue rather than the hero's three: the hero sells, the
    gallery lists. Every shot loads lazily — the grid sits below the fold.
    """
    out, views = [], []
    for src, alt, w, h, title, line in tiles:
        thumb, view = zoomable(src, alt, w, h, "lazy")
        out.append(f"    <figure>{thumb}\n"
                   f"      <h3>{html.escape(title)}</h3>\n"
                   f"      <p>{html.escape(line)}</p></figure>\n")
        views.append(view)
    head = f'  <h3 class="gallery-head">{html.escape(heading)}</h3>\n' if heading else ""
    if lead:
        head += f'  <p class="gallery-lead">{lead}</p>\n'
    return head + f'  <div class="gallery">\n{"".join(out)}  </div>\n' + "".join(views)


def showcase(*, image, heading, paragraphs):
    """A screenshot beside prose. `image` is (src, alt, w, h); it opens full
    size (`zoomable`)."""
    thumb, view = zoomable(*image, "lazy")
    body = "".join(f"      {para}\n" for para in paragraphs)
    return ('  <div class="showcase">\n'
            f"    {thumb}\n"
            f"    <div>\n      <h3>{html.escape(heading)}</h3>\n{body}    </div>\n"
            "  </div>\n" + view)


def film(*, src, poster, label, width, height, credit=None):
    """A launch film, served by the site itself — no player from anyone else, so
    nothing watches who watches, and no privacy policy has to change for it.

    It never plays by itself: a film with music must not start making noise on a
    page someone opened to read, and `preload="none"` behind the poster spends
    none of a phone's data until the viewer asks. `playsinline` keeps an iPhone
    from throwing it full-screen. `label` names it for a screen reader, in the
    page's language; `credit` is markup under it (a music licence wants one).
    A portrait film is held narrow — at full width it would be a page tall.
    """
    kind = "film portrait" if height > width else "film"
    caption = f"    <figcaption>{credit}</figcaption>\n" if credit else ""
    label = html.escape(label)
    return (f'  <figure class="{kind}">\n'
            f'    <video controls playsinline preload="none" poster="{poster}" '
            f'width="{width}" height="{height}" aria-label="{label}">\n'
            f'      <source src="{src}" type="video/mp4">\n'
            f'      <a href="{src}">{label}</a>\n'
            "    </video>\n"
            f"{caption}  </figure>\n")


def note(markup):
    return f'  <div class="note"><p>{markup}</p></div>\n'


def lockup(*, icon, heading, text, size=512):
    """The app, restated at the foot of the page for anyone who scrolled past
    the hero without reading it."""
    return ('  <div class="lockup">\n'
            f'    <img src="{icon}" alt="" width="{size}" height="{size}">\n'
            f"    <div>\n      <h3>{html.escape(heading)}</h3>\n"
            f"      <p>{html.escape(text)}</p>\n    </div>\n  </div>\n")


def paragraph(markup):
    return f"  <p>{markup}</p>\n"


def section(heading, parts, *, anchor=None):
    attr = f' id="{anchor}"' if anchor else ""
    return (f"<section{attr}>\n  <h2>{html.escape(heading)}</h2>\n"
            + "".join(parts) + "</section>\n")


def landing(hero_markup, sections):
    """<main> for a landing page: the hero at full bleed, the rest in a wrap."""
    body = "\n".join(sections)
    return f"<main>\n\n{hero_markup}\n<div class=\"wrap\">\n\n{body}\n</div>\n</main>\n"
