# Ukrainian (uk) style guide — English → Ukrainian for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **ти** (informal). Imperative in ти-form: "Торкнися", "Грай", "Забери".
- Legal texts (Умови використання, Політика конфіденційності): **ви**, unless the project overrides.
- Buttons: infinitive or imperative per app, consistently (Apple uk mostly uses infinitive-like nouns/verbs: "Купити", "Скасувати").
- Write Ukrainian, not translated Russian: check every phrase against Russianisms (see Calques).

## Punctuation and quotes
- Quotes: «ялинки» (U+00AB/U+00BB), nested „лапки“.
- Apostrophe is a **letter** in Ukrainian: use ’ (U+2019) consistently ("м’яч", "п’ять", "сім’я"); never ASCII '. U+02BC (ʼ) is also valid; pick one per project and never mix the two (verify project choice).
- Dash: em dash — with spaces; ranges 2–4 or "від 2 до 4".
- Ellipsis: … (U+2026).

## Spaces
- No-break space between number and unit/currency, and as group separator: "1 234", "5 хв", "12,99 ₴".
- No space before : ; ! ?, none inside «».
- No-break space after "№" and short words before a dash.

## Capitals
- Sentence case for titles, buttons, headers, subtitle: "Відновити покупки", "Магазин призів".
- No capitals on months, days, languages, nationalities.
- Brand/plan names in English, Latin script, original casing: Grand Arcade, Arcade Pass, Full Arcade.

## Plural categories
- CLDR: **one** (1, 21, 31 — not 11), **few** (2–4, 22–24 — not 12–14), **many** (0, 5–20, 25–30, 11–14), **other** (fractions: 1,5).
- A count string must give all four: one "%lld монета", few "%lld монети", many "%lld монет", other "%lld монети".
- Examples: 1 монета, 2 монети, 5 монет, 11 монет, 21 монета, 22 монети, 25 монет.
- Agreeing words change too: "Залишився %lld день / залишилося %lld дні / залишилося %lld днів".

## Numbers, percent, currency
- Decimal comma, grouping no-break space: 1 234,5.
- Percent: "25%" or "25 %" — use the formatter's output; don't retype.
- Currency after the amount: "12,99 ₴", "0,99 $". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position.

## Gender, case and agreement with terms
- Approved terms decline in all seven cases (incl. vocative): "Магазин призів" → "у Магазині призів", "з Магазину призів"; "Кімната призів" → "у Кімнаті призів".
- English names do not decline; add a Ukrainian head noun: "підписка Arcade Pass", "з підпискою Arcade Pass", "у грі Grand Arcade".
- Euphony (милозвучність): у/в, і/й, з/із/зі alternate by neighbouring sounds ("у Кімнаті", "в Arcade Pass" after a vowel) (verify each case).
- Gendered past tense to the player ("ти виграв/виграла"): rephrase neutrally ("Перемога!", "Отримано: %lld").

## Length
- Expect +15–30 % vs English.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten with nouns instead of clauses; drop "свій/твій" where clear.

## Glyph traps
- З vs digit 3, Ч vs 4, б vs 6, О vs 0, В vs 8 — especially on plaques, counters and in all-caps fonts. Where a count sits next to such a letter on a small plaque, write the number as a digit pair or rephrase ("4/5" instead of "4 з 5").
- Script mixing: Latin a, c, e, i, o, p, x, y, H, K, M, T, B, I look identical to Cyrillic а, с, е, і, о, р, х, у, Н, К, М, Т, В, І. Ukrainian і/ї/є are Cyrillic (U+0456/U+0457/U+0454); Latin i is a common accidental swap. Run a script scan.
- ї must be one character (U+0457), not і + diaeresis; ґ (U+0491) vs г.
- Never Russian letters ы, э, ъ, ё in Ukrainian text.

## Calques and false friends
- "Prize Counter" → ~~Призовий прилавок~~ → **Магазин призів** (approved).
- "Prize Room" → ~~Призова кімната~~ / ~~Prize Room~~ → **Кімната призів** (approved).
- "claw machine" → ~~машина з кігтем~~ → **автомат-хапалка** / **кран-машина** (verify).
- "skill game" → **гра на спритність**.
- "free trial" → **безплатний пробний період** (Apple uk wording "безплатно" vs "безкоштовно" (verify)).
- "Restore Purchases" → **Відновити покупки** (verify Apple's exact label).
- "tickets" → **квитки**; "coins" → **монети**; "tokens" → **жетони**.
- "Achievements" → **Досягнення**; "Leaderboard" → **Таблиця лідерів**; "high score" → **рекорд**.
- Russianisms: ~~получити~~ → **отримати**; ~~приймати участь~~ → **брати участь**; ~~на протязі~~ → **протягом**; ~~слідуючий~~ → **наступний**; ~~співпадати~~ → **збігатися**; ~~вірно~~ (correct) → **правильно**; ~~являється~~ → **є**; ~~магазин призов~~ (Russian form) → **магазин призів**.

## Apple terminology
- App Store; покупки в програмі (Apple uk uses "програма" for app (verify)); Сімейний доступ; підписка; Керувати підписками (verify).
- Обліковий запис Apple (Apple Account (verify)); formerly Apple ID. Not "акаунт" in Apple-facing copy.
- Параметри (Settings on iOS, not "Налаштування" (verify)); Сповіщення; Екранний час; Game Center.
- Купити; Скасувати; OK; Готово; Поширити (verify).
