# German (de) style guide — English → German for iOS games and apps

## Register
- App UI, App Store listing, IAP names, screenshot captions: **du** (informal), lowercase "du/dein" in running text. Imperatives in du-form: "Tippe", "Spiel", "Hol dir".
- Legal texts (Terms, Privacy, Impressum): **Sie** ("Sie", "Ihr" capitalised), unless the project overrides.
- Never mix du and Sie within one surface. Buttons use the infinitive or du-imperative consistently per app ("Kaufen" or "Kauf"); prefer infinitive for buttons, imperative for instructions.

## Punctuation and quotes
- Quotes: „…“ (U+201E, U+201C); nested ‚…‘ (U+201A, U+2018). Guillemets »…« acceptable only if the project already uses them.
- Apostrophe: ’ (U+2019), never ' . German rarely needs one ("geht’s", "Mia’s" is wrong: "Mias").
- Dash: en dash with spaces – (U+2013) for parenthetical; no em dash. Ranges: 2–4 without spaces.
- Ellipsis: … (U+2026); space before it when a word is omitted ("Lädt …" — Duden style; "Lädt…" also common in UI, pick one per project (verify project choice)).
- Comma before subordinate clauses (dass, weil, wenn) is mandatory.

## Spaces
- No-break space (U+00A0) between number and unit/currency/percent: "25 %", "12,99 €", "3 Min.".
- No space before : ; ! ?
- Abbreviations: "z. B.", "d. h." with no-break space inside.

## Capitals
- All nouns and nominalised verbs capitalised: "das Spielen", "beim Sammeln".
- Titles, buttons, headers: sentence case (only the first word and nouns capitalised). No English title case: "Käufe wiederherstellen", not "Käufe Wiederherstellen".
- ß in all-caps: use ẞ (U+1E9E) or "SS"; pick one per project ("GROSS" is the safe default).
- English brand/plan names keep their own casing: "Arcade Pass", "Full Arcade".

## Plural categories
- CLDR: **one** (1), **other** (0, 2, 3, 1.5 …).
- A count string must give both: one = "%lld Münze", other = "%lld Münzen". 0 uses other ("0 Münzen").
- Watch adjective/article agreement in both forms ("1 neuer Preis", "2 neue Preise").

## Numbers, percent, currency
- Decimal comma, grouping dot: 1.234,5. (4-digit numbers may also be written 1234 — follow the formatter.)
- Percent: "25 %" with no-break space.
- Currency after the amount: "12,99 €". Money and counts are formatted in code: keep placeholders (%@, %lld, %1$@) exactly; reorder only by position (%2$@ … %1$lld).

## Gender, case and agreement with terms
- Every approved noun term has gender and four cases; inflect it, don't freeze it: "das Trophäenkabinett", "im Trophäenkabinett", "des Trophäenkabinetts".
- English names (Arcade Pass, Full Arcade) take a German article by analogy: "der Arcade Pass" (der Pass), "das Full Arcade" (verify project choice; may be avoided by rephrasing "mit Full Arcade").
- Compounds with English names use a hyphen: "Arcade-Pass-Vorteile", or rephrase ("Vorteile des Arcade Pass").
- Genitive of English names: "des Arcade Pass" (no -es after foreign names ending in s).

## Length
- Expect +20–35 % vs English; compounds make single long words that do not wrap. Offer a shorter synonym for tight buttons.
- App Store name and subtitle: 30 characters each. IAP display name ≤ 30, IAP description ≤ 55 (project limit). Captions: two short lines max.
- Shorten by dropping articles and "jetzt", or by verb-nominal swap ("Spiel freischalten" → "Freischalten").

## Glyph traps
- ß vs B vs β (Greek beta U+03B2) — use only U+00DF.
- Umlauts must be precomposed (U+00E4 ä etc., NFC), not a + combining diaeresis.
- l / I / 1 and O / 0 in caps and small fonts: check codes, prices and counts.
- No Cyrillic/Greek look-alikes pasted into Latin words (а, о, е, р, с from Cyrillic).
- „ (U+201E) vs ,, (two commas).

## Calques and false friends
- "Prize Room" → ~~Trophäenzimmer~~ / ~~Prize Room~~ (untranslated) → **Trophäenkabinett** (approved).
- "claw machine" → ~~Klauenmaschine~~ → **Greifautomat**.
- "skill game" → ~~Fähigkeitsspiel~~ → **Geschicklichkeitsspiel**.
- "free trial" → ~~freier Versuch~~ → **kostenloser Testzeitraum** / **Gratis-Testphase**.
- "Unlock" (content) → ~~Entsperren~~ (device unlock) → **Freischalten**.
- "coins" → **Münzen**; "tokens" → **Spielmarken/Jetons** (not "Token" unless crypto-free context is clear).
- "tickets" (redemption) → **Tickets** (accepted in German arcades; not "Fahrkarten", not "Eintrittskarten").
- "high score" → **Highscore** / **Rekord**; not "Hochpunktzahl".
- "eventually" ≠ "eventuell" (= possibly) → **schließlich**; "actual" ≠ "aktuell" → **tatsächlich**; "become" ≠ "bekommen".
- "Become a member" → "Werde Mitglied" (Member stays English if it is a plan/club name in the glossary).

## Apple terminology
- App Store; In-App-Käufe; Familienfreigabe; Käufe wiederherstellen; Abonnement (UI often "Abo"); Abos verwalten (verify).
- Apple Account (Apple uses "Apple Account" in German UI since 2024 (verify)); formerly "Apple-ID".
- Einstellungen; Mitteilungen (notifications, not "Benachrichtigungen" — Apple uses "Mitteilungen"); Bildschirmzeit; Game Center; Ranglisten; Erfolge.
- Kaufen; Abbrechen; Fertig; OK; Teilen.
