# Italian (it) style guide — English → Italian for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **tu** (informal). Imperative in tu-form: "Tocca", "Gioca", "Ottieni".
- Legal texts (Termini, Privacy): **Lei**/impersonal formal ("l’utente"), unless the project overrides.
- Buttons: tu-imperative, as Apple does ("Acquista", "Annulla", "Ripristina acquisti"). Keep one form per app.

## Punctuation and quotes
- Quotes: « … » (caporali) or “…”; nested ‘…’. Follow the project's choice consistently (verify).
- Apostrophe: ’ (U+2019): "l’arcade", "un’ora", "po’" (never "pò").
- Accented final vowels: "è" (is) vs "é" in "perché", "poiché"; capital "È" (not "E'").
- Dash: en dash – with spaces for incises; ranges 2–4.
- Ellipsis: … (U+2026), no space before.

## Spaces
- No space before ? ! : ;.
- Percent written without space in common usage: "25%" (Apple-style); be consistent.
- Space between amount and currency: "12,99 €" (no-break space).

## Capitals
- Sentence case for titles, buttons, headers, subtitle: "Ripristina acquisti", "Sala dei premi".
- No capitals on days, months, languages, nationalities.
- Capital È is U+00C8, never "E'".
- Brand/plan names in English casing: Arcade Pass, Full Arcade, Grand Arcade.

## Plural categories
- CLDR: **one** (1), **many** (exact millions: "1 milione di monete"), **other** (0, 2, 1.5 …).
- 0 is plural: "0 monete". Count string gives one = "%lld moneta", other = "%lld monete"; many = "%lld di monete" if the catalogue asks for it.
- Agreement: "%lld premio vinto" / "%lld premi vinti".

## Numbers, percent, currency
- Decimal comma, grouping dot: 1.234,5.
- "25%".
- Currency after the amount: "12,99 €". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position.

## Gender, case and agreement with terms
- Approved terms carry gender; articles agree: "la Sala dei premi", "il banco premi".
- Articulated prepositions: "nella Sala dei premi", "del premio".
- English plan names: masculine by default ("l’Arcade Pass", "il Full Arcade") (verify project choice). Apostrophe before vowel: "l’Arcade Pass", "dell’Arcade Pass".
- Avoid gendering the player: "Ti diamo il benvenuto" instead of "Benvenuto/a".

## Length
- Expect +15–25 % vs English.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten with imperatives, dropping articles in labels.

## Glyph traps
- Accented vowels precomposed (NFC): à è é ì ò ù.
- "E'" / "e'" never stand in for È/è.
- l / I / 1, O / 0 in codes and counts.
- No Cyrillic/Greek look-alikes in Latin words.

## Calques and false friends
- "Prize Room" → ~~Camera dei premi~~ / ~~Prize Room~~ → **Sala dei premi** (verify against glossary).
- "claw machine" → ~~macchina ad artiglio~~ → **gru** / **macchinetta della gru** (verify; "pesca peluche" also used).
- "skill game" → ~~gioco di skill~~ / ~~gioco di competenza~~ → **gioco di abilità**.
- "free trial" → ~~processo gratuito~~ → **prova gratuita**.
- "Unlock" → **Sblocca**.
- "tickets" (redemption) → **ticket** (invariable) (verify); not "biglietti" (transport/show).
- "coins" → **monete**; "tokens" → **gettoni**.
- "Achievements" → **Obiettivi** (Game Center (verify)); "Leaderboard" → **Classifica**.
- "actually" ≠ attualmente → **in realtà**; "eventually" ≠ eventualmente → **alla fine**; "library" (of books) ≠ libreria (bookshop) → **biblioteca**; "factory" ≠ fattoria (farm) → **fabbrica**.

## Apple terminology
- App Store; acquisti in-app; In famiglia (Family Sharing); Ripristina acquisti; abbonamento; Gestisci abbonamenti.
- Account Apple (Apple Account, since 2024 (verify)); formerly ID Apple.
- Impostazioni; Notifiche; Tempo di utilizzo; Game Center.
- Acquista; Annulla; OK; Fine; Condividi.
