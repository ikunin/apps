# Google Play beside the App Store — concept

Status: **concept v2, 19 Dec 2026, approved 20 Dec**, after three adversarial review rounds
(the log is at the end). Nothing is built. Items marked **VERIFY** are facts
that must be confirmed from a primary source before any text states them.

## Goal

An Android visitor to an app's site or the portfolio:

1. sees at once that the app is on Android and reaches the Play listing in one tap;
2. reads answers that are true for Android (purchases, refunds, restoring,
   family, privacy, licence), never Apple's process passed off as theirs;
3. reads all of it **correctly translated in all eleven languages**, with
   every word on the page traceable to a lingo unit that passed the gate.

An iPhone visitor's experience does not change, and **every app with no Play
listing renders byte-identically** after each kit step.

## Principles

- **Reuse the multi-store machinery that exists.** `badge.Store`,
  `stores.PLATFORMS`, `Site.stores`, `stores.links()/way()`, `refresh_badges.py`
  and the portfolio's `stores` card field already serve Apple and Microsoft.
  Google Play is a third `Store` and one platform, `"android"`.
- **lingo owns every published word** (owner's rule, 20 Dec: every translation of any kind
  goes through lingo; what lingo cannot read yet is asked of the lingo session). The kit renders text, but it does not
  hold any translated text that is not a lingo surface, does not parse store
  listings that lingo already parses, and does not publish a page lingo has
  not cleared (see "Coupling with lingo").
- **One page per topic, a part per store.** No Android copy of a page. Store
  parts are generated from the app's `stores`, so an iOS-only app gets exactly
  today's text.
- **The Android build is a different program.** Its privacy and licence
  statements come from its own code and manifest, never from the iOS answers.

## What the Android visitor sees

### The way into the store
- **Both badges, each named.** "iPhone & iPad" over Apple's badge and
  "Android" over Google's "Get it on Google Play". This uses the existing
  labelled multi-badge rendering, in the order the app's `stores` lists them.
  **No device detection**: see review finding R1.2.
- **Google's size rule.** Beside other stores' badges, the Play badge must be
  **the same size or larger**, with clear space of ¼ of its height. Google's
  artwork has padding built into the file, so the badge's drawn height comes
  from the **visible mark**, not the file (R1.1).
- **Before launch:** with `("android", "")` the Google badge is shown dimmed,
  with "coming soon", on the app's own landing page only (`stores.way`). It does
  not appear in the header or on the portfolio card. This already works.
- **Trademark line.** "Google Play and the Google Play logo are trademarks of
  Google LLC." goes in the footer of pages that show the badge. Google
  supplies the localized wording. It is a lingo surface whose translations are
  **Google's official wording, copied, not translated** (R2.7).

### The landing page
- **Device line from the kit, not from each app.** Today every app writes
  "For iPhone and iPad" in its own `make_site_translations.py`, which means
  eleven hand-kept copies per app. The kit instead builds it from `stores`:
  kit-spoken `"For {devices}"` with a list joiner for each language, and the
  device names as termbase brand terms. An app opts in by dropping its own
  `eyebrow`; an app that keeps it renders byte-identically (R1.4).
- **The listing-derived headline must not name one platform.** The hero reads
  the App Store subtitle and description. A subtitle that says "for iPhone" is
  false on an Android visitor's screen. `check.py` fails the build when an app
  has more than one store family and its listing-derived text names a single
  platform (R1.5).

### Support, privacy, terms and Impressum

| Topic | App Store part (today's text) | Google Play part (new) |
|---|---|---|
| Who sells | Apple is the contracting party | **VERIFY** in Google's Developer Distribution Agreement which party sells in the EEA (R2.2) |
| Refunds | reportaproblem.apple.com | Google refunds within its own window; **after that, the user is sent to the developer**, so the page says "write to us" and the operator must be able to refund in Play Console (R2.3, **VERIFY** the window) |
| Restore | Same Apple Account | Same Google account |
| Family | Family Sharing (if shareable) | Family Library, only where the app enabled it and IAP/subscription eligibility is confirmed (**VERIFY**, R2.4) |
| Subscriptions | Apple's settings path | Google's in-app path, worded **exactly as Google's localized UI** (termbase, R3.3) |
| Licence | Apple's Standard EULA is the licence, plus Apple's minimum terms | **No store licence exists**: our own terms are the whole licence for Play copies (R2.1) |
| Payment privacy | Apple | Google Payments Privacy Notice, linked |
| Privacy label | App Privacy | Data safety, from the same claims (R2.6) |

Text that is the same for every app becomes kit-spoken, in two registers so
that one table never serves two voices (R3.6):

- `purchases.SUPPORT`: informal, for support pages;
- `purchases.LEGAL`: formal, for terms and privacy.

## Coupling with lingo

This is the core of the concept. Today lingo checks **sources**, while the site
publishes **rendered HTML**, and three gaps lie between them:

- kit text that is no surface at all (the nav labels and "Coming soon" in
  `languages.py`, and the badge alt texts);
- no check that a rendered page carries no English leftovers;
- `make site` does not run lingo, so stale translations can still be
  published.

The plan closes all three, then adds Play's own needs.

### L1. Every published string is a lingo unit
- **Kit:**
  - move the nav labels, "Coming soon" and "Close" out of `languages.py` into
    `appsite/nav.py` `TEXT`, a python-dict surface;
  - add `purchases.SUPPORT`, `purchases.LEGAL` and `devices` (the "For
    {devices}" line and its joiners);
  - add the trademark line as a surface marked *official wording*;
  - keep the badge alt texts beside their artwork as each store's own
    localized wording, recorded with the store's source URL.
- **App:**
  - add `listing-play: {adapter: play-metadata, path: fastlane/metadata/android}`
    to the app's `lingo.yml`. lingo already has this adapter, with Play's
    locale codes and the `play_*` field limits. The kit adds **no**
    `play_locale` and **no** Play limit table (R1.3).
  - the app's Android strings: `lingo android` writes `res/values*/strings.xml`
    (and an optional Kotlin key map and json tables) **from the surfaces lingo
    already reads**: the iOS catalogues, `.strings`, `.stringsdict` (lingo
    8c00639). The iOS text is the single source. Android-only text is its own
    surface (`android/l10n/Android.xcstrings`) or a `<key>.android` key.
    `lingo check` flags an export that is stale or can't be converted. A
    hand-written `strings.xml` is text outside lingo, and lingo never reads or
    writes one.

### L2. Terms before text: store vocabulary is decided once
These go into the termbase with evidence, status `verified`, and are binding:

- **Brand words, kept as in the source:** Google Play, Android, App Store,
  iPhone, iPad, Apple Account, Google account.
- **Google's official UI names, as Google's localized help pages write them:**
  "Payments & subscriptions", "Order history", "Family Library", the Play
  Store app's own name. The evidence is Google's help page in that language.
  Apple's equivalents (Family Sharing, the Settings path) are decided the same
  way.

lingo has no termbase shared between projects. These terms are **decided in
the kit's termbase**, and the kit-spoken parts that use them live in the kit,
so the apps rarely need them. Until lingo can share terms across projects,
an app listing that names one copies the kit's decision with `--evidence`
pointing at the kit's entry. A shared termbase is **asked of the lingo session**
(R3.5).

### L3. A rendered-site gate
- **`check.py` gains `check_rendered_translation`.** For every translated
  page, compare each text node with the English page's: any node identical to
  the English, except termbase keep-source terms, numbers and code, fails.
  The same check fails a language page that lacks a part (a missing "On
  Android" in Greek, say).
- **`make site` runs `lingo check`** (the kit's and the app's) in its final
  check. A stale or unmerged unit fails the build, so it never reaches gh-pages
  (R3.2, R3.8).
- *Built (kit step 1):* `appsite/coverage.py`, fed by `lingo export` (lingo
  d01a4ab) and its `verbatim` terms (lingo 0b75c34). A text identical to the
  English passes only if the **same unit** carries it in its source and its
  translation, the termbase keeps it as written, the kit put it there as a value,
  or the markup marks it as another language.

### L4. The order of work for any new text
1. English drafted;
2. claims checked against the code;
3. **owner approves the English** (legal and visible text);
4. terms decided;
5. `lingo translate batch` per language, one translator agent per language;
6. `lingo translate merge`;
7. **l10n-review** by a different agent;
8. `lingo check` exits 0;
9. `make site`, then the rendered gate;
10. the l10n screenshot check of a store part in ja, ko and el;
11. publish.

The lock file is committed with the text.

## Kit work, in order

Each step is one kit commit, gated by: the kit's suite, `lingo check`, and
every iOS-only app rendering byte-identically.

1. **lingo coverage first** (L1 kit side, L3): `nav.py` surface; the rendered
   translation gate; `make site` running `lingo check`. **This is useful
   without Android**, and it found real faults on its first run: the Impressum's
   German body was not marked `lang="de"` on the ten translated pages (fixed
   here), GrandSoiree had three game titles with no term decision (recorded by
   its session), and tappymusic's songs page renders General MIDI instrument
   names from a table outside lingo (tappymusic's to fix).
2. **Badge and platform:**
   - add `badge.GOOGLE` and `PLATFORMS["android"]`;
   - `refresh_badges.py` fetches Google's eleven files;
   - `box()` learns the format Google ships and measures the mark's
     bounding box, recording it beside the artwork as measured data, never
     typed in;
   - tests: android only, ios + android, and android not yet live.
3. **Store parts:**
   - store-aware `impressum.about_the_app`, with Apple-only text kept
     byte-for-byte;
   - `purchases.SUPPORT` and `purchases.LEGAL`;
   - `legal.APPLE_REFUNDS` gets its Google counterpart;
   - the trademark line;
   - **blocked on R2.2/R2.3 verification** for the seller and refund
     sentences.
4. **Device line** (`devices`) and the single-platform headline check.
5. **Legal skill:**
   - `skills/appsite-legal/play-policy-map.md`, covering the Play Developer
     Program Policies on User Data, Data safety, account deletion, the
     Families policy, the DDA's seller and refund duties, and the "no store
     licence" consequence for terms;
   - `privacy-checklist.md` gains a Data safety column;
   - the appsite skill and `AGENTS.md` gain the Android line.

## What each app prepares

1. **Play Console record:** package name and listing URL; trader details that
   match the Impressum dict exactly (**VERIFY** the DSA display rules).
2. **`site_config.py`:** `stores=(("ios", url), ("android", ""))`; the URL
   goes in when the listing is live.
3. **The Android build's facts, from its code:**
   - manifest permissions; the Play Billing library adds INTERNET and BILLING,
     so an iOS claim such as "makes no network calls" may be false on Android;
   - SDKs;
   - `allowBackup` / Auto Backup, which is on by default: declare it or
     disable it;
   - the minimum Android version.

   Each fact becomes a row in an **Android column** of the AGENTS.md claims
   table, with its source.
4. **Privacy page:**
   - Android parts where the build differs;
   - **Data safety** answers kept in the repository (Play Console exports
     and imports them as CSV) and derived from the same claims rows, so the
     form and the page cannot disagree.
5. **Account deletion page:** only if the app has accounts. It is a public web
   page, required even when the app also deletes in-app.
6. **Terms:** for Play copies our terms are the full licence; Apple's
   minimum terms stay in the App Store part. Reviewed through `/appsite-legal`.
7. **Support:** the kit-spoken purchase answers, plus the app's own Android
   answers (minimum version, where settings live).
8. **Play listing:**
   - text from **appstore-aso**. Play has no keyword field and indexes the
     full description, so the iOS keyword set is not reused as it is;
   - translated through lingo as `listing-play`;
   - Play release notes are units of the same surface.
9. **Store graphics** (512 px icon, 1024×500 feature graphic, phone
   screenshots) belong to the Play listing, not the site.
10. **Families policy:** an app aimed at children also meets Google's Families
    requirements. Check this per app.
11. **Gate:** `make site` (now with lingo and the rendered gate), `check_text.py`,
    and `git diff --stat site/`. Expected: the store parts and the second
    badge, nothing else.

## Rollout

1. Kit step 1 (lingo coverage), bumped everywhere. Fix any leftovers it finds.
2. Kit steps 2–4, bumped everywhere, with byte-identical output for iOS-only apps.
3. One **pilot app** through the per-app checklist, with Android "coming soon".
   Its privacy and terms go through a full `/appsite-legal` round, including
   adversarial rounds.
4. The pilot goes live on Play: its URL goes into `stores`, and its badge
   appears in the header and on the portfolio card.
5. The remaining apps, one at a time, as their Android builds exist.

## Decisions (owner, 20 Dec 2026)

- Pilot app: **skipling**.
- **One page per topic, a part per store.**
- **Kit step 1 (lingo coverage) goes first.**
- Device-aware badge order: dropped (R1.2).

## Adversarial review log

Each round attacked the concept from one side, checked against the code, lingo
and Google's published rules. A finding is fixed in the text above unless it
says otherwise.

### Round 1: against the code and the kit's own rules

| # | Finding | Resolution |
|---|---|---|
| R1.1 | `badge.box()` reads an SVG `viewBox`; Google's badge generator hands out raster/EPS, and its file has padding, so "measure the mark" had no code to stand on | `box()` learns the format, and the mark's bounds are measured by `refresh_badges.py` and committed as data (kit step 2) |
| R1.2 | The kit emits **no JavaScript at all**; badge reordering would be its first script, `userAgentData` is Chromium-only, and iPadOS reports itself as a Mac. Two labelled badges already answer "which one is mine" | Dropped. Order comes from `stores`. The kit's own test "no script: the privacy policies promise none" confirms it |
| R1.3 | v1 step 4 added `play_locale` and Play field limits to the kit, but lingo's `play-metadata` adapter already holds both (`PLAY_LOCALES`, `play_*` limits). A second copy breaks rule 2 | The kit does not read the Play listing; lingo owns it |
| R1.4 | The device line "For iPhone and iPad" lives in each app, so 9 apps × 11 languages would be edited by hand per Android launch | Kit-spoken `devices` line built from `stores`, opt-in for byte identity |
| R1.5 | The hero is read from the App Store subtitle, which may name iPhone and is then false for Android visitors | Single-platform headline check |
| R1.6 | v1's supply-layout URL check had nothing to read: supply's text layout carries no privacy or website URL files | Dropped; Play Console URLs are a checklist item |

### Round 2: legal and store policy

| # | Finding | Resolution |
|---|---|---|
| R2.1 | v1 swapped "Apple's EULA" for "Google Play's Terms of Service". Wrong: Play's ToS bind the user and Google and license no app. For Play copies our terms **are** the licence | Terms row rewritten; play-policy-map covers it |
| R2.2 | Who sells a Play purchase in the EEA decides the Impressum sentence, the withdrawal-right wording and the bookkeeping | **VERIFY** from the DDA; store-parts step blocked on it; the business session to be told (VAT, payouts) |
| R2.3 | Google refunds only within its own window, then sends the user to the developer: a duty the operator does not have on Apple | Support text says "write to us"; window **VERIFY** |
| R2.4 | Family Library eligibility for IAP/subscriptions is not established | Stated only where verified and enabled |
| R2.5 | The Play Billing library adds INTERNET; Auto Backup is on by default; iOS "no network" claims may be false on Android | Android column in the claims table; backup declared or disabled |
| R2.6 | Google checks the Data safety form against the privacy policy | One claims source; CSV kept in the repo |
| R2.7 | Google asks for its trademark attribution where space allows | Localized official line, lingo surface of official wording |
| R2.8 | Children's apps fall under the Families policy | Per-app checklist item |
| R2.9 | EU listings show trader details | Must equal the Impressum dict; **VERIFY** |

### Round 3: lingo coupling and operations

| # | Finding | Resolution |
|---|---|---|
| R3.1 | Nav labels and "Coming soon" in `languages.py` are on every page and are **no lingo surface** | `nav.py` surface (kit step 1) |
| R3.2 | lingo checks sources, and nothing checks the rendered pages, so a hard-coded English string ships silently | Rendered translation gate |
| R3.3 | Google's UI paths ("Payments & subscriptions") must match Google's localized UI, which a translator would paraphrase | Termbase entries with Google's localized help pages as evidence |
| R3.4 | Brand words could be transliterated ("Гугл Плей") | Keep-source terms; compliance catches them |
| R3.5 | lingo has no termbase shared across projects; the kit and each app could decide "Family Library" differently | Decided in the kit; apps cite it; shared termbase asked of the lingo session |
| R3.6 | One purchases table cannot serve the informal support page and the formal terms | Two tables, two registers |
| R3.7 | v2 said Android `strings.xml` has no lingo adapter. Wrong: `lingo android` exports it from the iOS catalogues (8c00639) | Corrected after the lingo session's answer; a hand-written strings.xml is the one thing to avoid |
| R3.8 | `make site` does not run lingo, so stale units can be published | `make site` runs `lingo check` |

## Sources

- Google Play badges and brand rules: https://play.google.com/intl/en_us/badges/ and https://play.google.com/console/about/brand-and-marketing/ and https://developer.android.com/distribute/tools/promote/badges
- Account deletion web link: https://support.google.com/googleplay/android-developer/answer/13327111
- Privacy policy and User Data policy: https://support.google.com/googleplay/android-developer/answer/10144311
- Data safety: https://support.google.com/googleplay/android-developer/answer/10787469
