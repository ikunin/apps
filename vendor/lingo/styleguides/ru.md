# Russian (ru) style guide — English → Russian for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **ты** (informal), lowercase. Imperative in ты-form: "Нажми", "Играй", "Забери".
- Legal texts (Условия использования, Политика конфиденциальности): **вы** (lowercase "вы" in general texts; capital "Вы" only for a personal letter), unless the project overrides.
- Buttons: infinitive or imperative per app, consistently ("Купить", "Восстановить покупки" — Apple uses infinitive on buttons).

## Punctuation and quotes
- Quotes: «ёлочки» (U+00AB/U+00BB), nested „лапки“ (U+201E/U+201C). No ASCII ".
- Apostrophe: ’ only inside foreign names ("O’Neil"); Russian words never take one.
- Dash: em dash — (U+2014) with spaces: "Монеты — бесплатно". Ranges: en dash without spaces 2–4 or "от 2 до 4". Hyphen - only inside words ("кто-то").
- Ellipsis: … (U+2026).
- Comma before что, чтобы, если, который is mandatory.

## Spaces
- No-break space (U+00A0) between number and unit/currency, and inside grouped numbers: "1 234", "5 мин", "12,99 ₽".
- No space before : ; ! ? and none inside «».
- No-break space after a short word before a dash ("Это —"), and after "№".

## Capitals
- Sentence case everywhere: titles, headers, buttons, App Store subtitle: "Восстановить покупки", "Магазин призов".
- No capitals on months, days, languages, nationalities.
- Ё: write ё where the project uses it consistently; at minimum in ambiguous words ("всё" vs "все") (verify project choice).
- Brand/plan names in English, Latin script, original casing: Grand Arcade, Arcade Pass, Full Arcade.

## Plural categories
- CLDR: **one** (1, 21, 31, 101 — not 11), **few** (2–4, 22–24 — not 12–14), **many** (0, 5–20, 25–30, 11–14, 100), **other** (fractions: 1,5).
- A count string must give all four: one "%lld монета", few "%lld монеты", many "%lld монет", other "%lld монеты" (genitive singular for fractions).
- Examples: 1 монета, 2 монеты, 5 монет, 11 монет, 21 монета, 22 монеты, 25 монет.
- Agreeing words change too: "Остался %lld день / осталось %lld дня / осталось %lld дней".

## Numbers, percent, currency
- Decimal comma, grouping no-break space: 1 234,5.
- Percent: "25 %" (GOST, with no-break space) — Apple's formatter output is used as is; don't retype it.
- Currency after the amount: "12,99 ₽", "0,99 $". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position (%2$@ … %1$lld).

## Gender, case and agreement with terms
- Approved terms decline in all six cases; use the right form, never the frozen nominative: "Магазин призов" → "в Магазине призов", "из Магазина призов"; "Комната призов" → "в Комнате призов".
- English names do not decline; attach a Russian head noun when a case is needed: "подписка Arcade Pass", "с подпиской Arcade Pass", "в игре Grand Arcade".
- Gender of English names follows the head noun ("Arcade Pass активна" if "подписка" is implied — prefer to state the noun explicitly).
- Past-tense verbs addressed to the player are gendered ("ты выиграл/выиграла"): rephrase neutrally ("Победа!", "Ты получаешь…", "Получено: %lld").

## Length
- Expect +15–30 % vs English; long words ("Восстановить") don't hyphenate well on buttons.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten with nouns instead of clauses ("Награда за вход"), drop "твой/свой" where clear.

## Glyph traps
- З (Ze) vs digit 3, Ч vs 4, б vs 6, О vs 0, В vs 8 — especially on plaques, counters and in all-caps fonts. Prefer lowercase or rephrase a numeral next to such letters when a screen font makes them ambiguous.
- Script mixing: Latin a, c, e, o, p, x, y, H, K, M, T, B look identical to Cyrillic а, с, е, о, р, х, у, Н, К, М, Т, В. Every Russian word must be all Cyrillic, every brand name all Latin. Check with a script scan.
- ё vs е; й vs и (precomposed U+0439, not и + breve).

## Calques and false friends
- "Prize Counter" → ~~Призовая стойка~~ (calque) → **Магазин призов** (approved).
- "Prize Room" → ~~Призовая комната~~ / ~~Prize Room~~ → **Комната призов** (approved).
- "claw machine" → ~~машина с когтем~~ → **автомат-хваталка** / **кран-машина** (verify).
- "skill game" → ~~игра умений~~ → **игра на ловкость**.
- "free trial" → ~~свободный пробный~~ → **бесплатный пробный период**.
- "Unlock" → **Открыть** / **Разблокировать** (content); "Restore Purchases" → **Восстановить покупки**.
- "tickets" (redemption) → **билеты**; "coins" → **монеты**; "tokens" → **жетоны**.
- "Achievements" → **Достижения**; "Leaderboard" → **Таблица лидеров**; "high score" → **рекорд**.
- "accurate" ≠ аккуратный → **точный**; "actual" ≠ актуальный → **фактический**; "fabric" ≠ фабрика; "Collect" → **Забрать** (not "Коллекционировать").

## Apple terminology
- App Store; встроенные покупки; Семейный доступ; Восстановить покупки; подписка; Управлять подписками.
- Аккаунт Apple (Apple Account, since 2024 (verify)); formerly Apple ID.
- Настройки; Уведомления; Экранное время; Game Center.
- Купить; Отменить; OK; Готово; Поделиться.
