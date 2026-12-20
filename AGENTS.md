# Maintaining the app sites

Instructions for an AI agent — Claude Code, Gemini CLI, or any other — working
on the websites for TappyMusic, Harbor Rush, SpeedyCards, VideoSqueezer and
MorseHero.

`CLAUDE.md` and `GEMINI.md` in this repository both point here. This file is
the one that is maintained; do not copy it.

---

## What exists

One GitHub Pages site, one directory per app, eleven languages each, and an
index at the root that lists them — the apps are named in `FAMILY` in
`appsite/check.py`, which is the list to read rather than a number written
here, because a number written here is wrong the next time one publishes:

```
https://ikunin.github.io/apps/                 the index — generated, see below
https://ikunin.github.io/apps/tappymusic/      66 pages
https://ikunin.github.io/apps/harborrush/      55 pages
https://ikunin.github.io/apps/speedycards/     55 pages
https://ikunin.github.io/apps/videosqueezer/   55 pages
https://ikunin.github.io/apps/morsehero/       55 pages
```

Five pages in each of eleven languages — landing, support, privacy, terms and
Impressum — and TappyMusic carries a sixth, `songs.html`. These counts are what
was on `gh-pages` on 20 September 2026; nothing reads them, so they go stale
quietly.

Served from the **`gh-pages` branch of this repository**. `main` is the kit —
code, template, tests, and this file.

**The split is the design, and it is not symmetric.** Structure is shared
because a bug in it is one bug. Prose is owned by each app because a privacy
policy is a promise about one particular program, and a sentence that has to
change for one app must not change for the others.

| Shared, here in `appsite/` | Owned, in each app's repository |
|---|---|
| Navigation, language switcher, `hreflang` (`chrome.py`) | Which pages exist, brand, icon (`site_config.py`) |
| The document and its `<head>` (`site.py`) | Which blocks, in what order |
| Page blocks — hero, cards, showcase, note, lockup, stats (`blocks.py`) | Every word of the landing copy (the `T` table) |
| Legal-page shape (`legal.py`) | Every sentence of support, privacy, terms |
| The stylesheet (`assets/style.css`) | Its palette, as token overrides |
| The checkers (`check.py`, `check_text.py`) | What the listing must point at |
| The publish step (`publish.py`) | — |
| The index of the apps (`portfolio.py`, `portfolio_config.py`) | Its card (`site/app.json`) |

The kit's own words (the security notice in `security.py`, "This website" in
`website.py`, the warranty clause in `warranty.py`, the Impressum's title and
note in `impressum.py`) are checked by lingo like an app's: `l10n/lingo.yml`,
the pinned copy in `vendor/lingo` (moved by the lingo-bump skill, never edited
here). Change them through `lingo translate merge`, and run
`vendor/lingo/bin/lingo check` before publishing. The menu labels, "Coming
soon" and the governing-language clause are in `nav.py`, read by
`languages.py`.

**Every word a page publishes went through lingo, and the build proves it.**
`check.py` ends with `coverage.py`: it runs `lingo check` for the app's text
and for the kit's (with the app's own lingo copy), then reads every translated
page back. A text that is word for word the English page's fails the build
unless lingo keeps it (the same unit carries it in its source and its
translation), the termbase keeps it as written (`lingo export`'s `verbatim`:
proper names, terms decided as their source), the kit put it there as a value
(the app's name, the copyright line, device labels, the operator's data), or
the markup says it is another language (`lang="de"`). The fix for a finding is
never an exception in the kit: translate the text through lingo, or decide it
as a term in that app's termbase. An app whose lingo copy predates 0b75c34
cannot export, and skips the page check with a SKIPPED line until its next
lingo-bump.

## Where each app keeps its words

Two paths, the same in every repository: the kit is the submodule at
**`vendor/appsite`**, and that app's own words are in **`appstore/`**. Both
lowercase — `Tools/` and `tools/` are the same directory on a case-insensitive
Mac and two different ones on Linux CI. Every app builds with `make site`.

In `appstore/`: `site_config.py` (the whole interface to the kit),
`make_site_translations.py` (landing page + the `T` table),
`site_text_{support,privacy,terms}.py`, `make_site_card.py`, and generated
`site/` at the repository root.

These directories used to be `Tools/appstore/`, `docs/appstore/` and
`scripts/site/` — one name each, for no reason. If you find a doc still saying
so, it is stale.

---

## Recipes

### Change a sentence

Edit the `"en"` entry **and every translation of that sentence**, then
`make site`. There is no test that can tell you a translation has fallen
behind its English — only a person reading both.

### Change how a page is shaped

That belongs in the kit and lands on every app.

```sh
cd vendor/appsite && python3 tests/test_appsite.py
cd - && make site && git diff --stat site/      # expect only what you intended
```

The kit's own gate is that a shipped site re-renders **byte-identically**
unless you meant to change it. Run `make site` in every app after any kit
change and read the diff.

### Publish

```sh
make site                                            # build and check
python3 vendor/appsite/publish.py --app <app>        # copy onto gh-pages
```

`--dry-run` reports without pushing. Publishing one app replaces only its own
subdirectory, so it cannot take another app down. Pages takes about a minute.

**Never edit the `gh-pages` branch directly.** It is output. The next publish
overwrites it — including the index at the root.

### Change the index at the root

`ikunin.github.io/apps/` lists the apps, and is rebuilt from the branch on
every publish: each app's `make site` writes `site/app.json`, publishing
carries it up, and `portfolio.py` reads every one it finds. So —

- **an app missing from the index has not been rebuilt** since `app.json`
  existed. Run its `make site` and publish it.
- **its card changed on its own?** Something in that app's `site_config.py` or
  its `subtitle.txt` changed. The card has no words of its own.
- **the page's own wording, colours and § 5 address** are in
  `portfolio_config.py` here. After editing it:

```sh
python3 vendor/appsite/publish.py --index-only --dry-run
```

**A card is an icon, a name and that app's own App Store subtitle.** Do not add
a sentence about the apps to that page. They differ in what they collect, and
one sentence about all of them is a false statement about at least one —
which is the mistake below, in a place where it would be published fastest.

**Every card's buttons are the page's colour; only its icon is the app's.** A
card carries its app's accent as `--card-accent`, and that reaches two things:
the halo under its icon and its hover edge. A warmth per app, so the grid does
not read as one grey list.

A card must **never** set `--accent`. That token paints `.button`, it cascades
into everything inside the card, and a differently-coloured way in per app
reads as separate sites side by side rather than as one shelf — which is how
the page
shipped until it was fixed. The index's own `--accent` is one colour for the
whole page: whatever `PALETTE_FROM` in `portfolio_config.py` names.

The rule lives in `portfolio.card()`, the two tokens are split in
`assets/portfolio.css`, and `tests/test_appsite.py` fails if a card writes
`--accent` again.

### Add a language

`languages.py` in the kit: add a `Language` with its endonym, App Store
locale, navigation labels and governing-language clause. Then every app's text
tables need that language, and its `metadata/<locale>/` must exist. Apple's
badge locale goes in `badge.LOCALES` — theirs is spelled differently from App
Store Connect's — and `python3 refresh_badges.py` fetches the artwork.

### Screenshots open full size

Every image `blocks.shots()`, `blocks.showcase()` and `blocks.gallery()` draw is a button that
opens it over the page, captioned with its alt text (`blocks.zoomable`). It is
the browser's `popover` and CSS only — **never add a script for it**. Every
app's privacy policy says its pages embed no scripts, in eleven languages; a
lightbox library would make that false on every site. That is also why there
is no previous/next: done properly, it needs one. The close button's word is
`close` in `languages.py`, written once per page by `Site.document`.

### Put an app on the store

One line: `store="https://apps.apple.com/app/id<n>"` in that app's
`site_config.py`. The header of all of its pages and its card on the index then
carry **Apple's own badge**, in each page's language, installed with the
stylesheet. Empty until the app is live, and nothing is drawn.

**Never draw the way into the store.** Apple's marketing guidelines ask that
nobody recreate the badge, restyle it, stretch it or translate the words on it
— and *App Store* is a mark that stays in English everywhere, alt text
included. This kit shipped a little accent-coloured pill reading "App Store"
for a year, which was all four mistakes in one element. The rules now live in
`appsite/badge.py`: 40 px tall, a quarter of that in clear space, the black
badge, the artwork's own width per language (Japanese 109 px, Korean 130), and
one badge per layout. `link()` there is the only place either surface builds
one.

### Put an app on several stores

An app that ships as several records, or on Windows, names them all instead:
`stores=(("ios", url), ("mac", url), ("windows", url))`, in the order they
should be offered. Each wears **its store's own badge** — Apple's for `ios
iphone ipad mac tv watch`, Microsoft's "Download from the Microsoft Store" for `windows` —
and the kit draws no button for any store. More than one live, and each is
named for its device. An empty url is a platform not live yet: the header and
the index card write nothing for it, and an app's own download section can show
it with `stores.way()` — the badge unlinked and dimmed, "coming soon" beneath,
in the page's language. `appsite/stores.py` is the one renderer; `badge.py`
holds each store's artwork source and alt text, and `refresh_badges.py` fetches
both stores' eleven files. `app.json` carries `stores` only for an app that
sets it, so a single-store app's card does not move.

### Where a vulnerability is reported

Every `support.html` ends with "Report a security vulnerability", and so does
the index at the root, at `#security` on both (Cyber Resilience Act Art. 14).
It is **kit-spoken, like the Impressum**: it is about the operator, not an
app, so its eleven languages live once in `appsite/security.py` and
`legal.page` appends it to every support page. Never copy it into an app's
`site_text_support.py`. It sends reports to the app's own support address
(`legal.mail`, subject "<app> Security") and promises no response time.
`https://ikunin.github.io/.well-known/security.txt` (RFC 9116) names the same
address and the index's `#security` as its Policy; it lives at the host root,
in the `ikunin/ikunin.github.io` repository, not here.

### This website, and warranty and liability

Every `privacy.html` ends with "This website" (`#website`): what GitHub Pages
receives on a visit, the legal basis (Art. 6(1)(f) GDPR), the transfer to the
US, who is responsible and the reader's rights with the supervisory authority
(GDPR Art. 13). Kit-spoken like the security notice: `appsite/website.py`,
appended by `legal.page`. The controller comes from the Impressum block, the
authority from its `authority`/`authority_url`; a site without them does not
build. **An app's privacy text never has a website section of its own.**

`legal.warranty(language)` is the warranty and liability clause in the EU-safe
form (`appsite/warranty.py`): statutory rights unaffected, unlimited liability
for intent, gross negligence and life/body/health, slight negligence only for
essential obligations. It is *not* imposed: an app whose terms name its own
risks keeps its own clause; the template renders this one. A bare "as is / no
warranty" is void for EU consumers — never write one. Both texts were approved
by the owner on 12 Dec 2026.
