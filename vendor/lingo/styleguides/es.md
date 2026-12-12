# Spanish (es, Spain) style guide — English → Spanish for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **tú** (informal). Imperative in tú-form: "Toca", "Juega", "Consigue".
- Legal texts (Términos, Privacidad): **usted**, unless the project overrides.
- Buttons: infinitive ("Comprar", "Restaurar compras"). Instructions: tú-imperative. Never vosotros for a single player; "vosotros" only when explicitly addressing a group (rare).

## Punctuation and quotes
- Opening ¿ and ¡ are mandatory: "¿Quieres jugar?", "¡Premio!". They open where the question/exclamation starts, mid-sentence if needed.
- Quotes: « … » (RAE preferred), then “…”, then ‘…’. UI often uses “…” — follow the project's choice consistently (verify).
- Apostrophe: ’ (rarely needed in Spanish).
- Dash: raya — (U+2014) for incises, attached to the inner text: "—dijo—". Ranges with en dash: 2–4.
- Ellipsis: … (U+2026), no space before.
- Period after closing quote/parenthesis: "(…)." Never a period after ? or !.

## Spaces
- No space before ? ! : ; and no space inside ¿ ¡.
- No-break space between number and %, unit, currency: "25 %", "12,99 €", "3 min".
- 4-digit numbers are not grouped (1234); 5+ digits use a space or dot per formatter (10 000) — the formatter decides.

## Capitals
- Sentence case for titles, headers, buttons, subtitle: "Restaurar compras", "Sala de premios".
- No capitals on days, months, languages, nationalities.
- Capitals keep accents: "ÉXITO", "ÁNIMO".
- Brand/plan names in English casing: Arcade Pass, Full Arcade, Grand Arcade.

## Plural categories
- CLDR: **one** (1), **many** (exact millions: "1 millón de monedas"), **other** (0, 2, 1.5 …).
- 0 is plural: "0 monedas". A count string gives one = "%lld moneda", other = "%lld monedas"; many = "%lld de monedas" if the catalogue asks for it.
- Agree adjectives/participles: "%lld moneda ganada" / "%lld monedas ganadas".

## Numbers, percent, currency
- Decimal comma, grouping dot or space (formatter): 12 345,5 / 1234.
- Percent with no-break space: "25 %".
- Currency after the amount: "12,99 €". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position.
- Ordinals: 1.º, 2.ª.

## Gender, case and agreement with terms
- Every approved term has a gender; articles and adjectives agree: "la Sala de premios", "el mostrador".
- English plan names: masculine by default ("el Arcade Pass", "el Full Arcade") (verify project choice).
- Contractions: a + el = al, de + el = del ("del Arcade Pass").
- Avoid gender-marked forms for the player where possible ("Te damos la bienvenida" instead of "Bienvenido/a").

## Length
- Expect +20–30 % vs English. Buttons and tab labels need short verbs ("Jugar", "Volver").
- App Store name/subtitle 30 characters each; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten by infinitives, dropping articles in labels, "+" for "más".

## Glyph traps
- ñ must be precomposed (U+00F1), not n + combining tilde.
- ¡ vs i vs ! and ¿ vs ? upside-down in small fonts: check they are U+00A1 / U+00BF.
- º (U+00BA ordinal) vs ° (U+00B0 degree) vs o.
- l / I / 1, O / 0 in codes and counts.
- No Cyrillic/Greek look-alikes in Latin words.

## Calques and false friends
- "Prize Room" → ~~Habitación de premios~~ / ~~Prize Room~~ → **Sala de premios** (verify against glossary).
- "claw machine" → ~~máquina de garras~~ → **máquina de gancho** / **grúa** (verify).
- "skill game" → ~~juego de habilidades~~ → **juego de habilidad** / **juego de destreza**.
- "free trial" → ~~juicio gratis~~ / ~~prueba libre~~ → **prueba gratuita**.
- "Unlock" → **Desbloquear**.
- "tickets" (redemption) → **tickets** / **boletos** (verify); not "billetes" (banknotes, travel tickets).
- "coins" → **monedas**; "tokens" → **fichas**.
- "Achievements" → **Logros**; "Leaderboard" → **Clasificación** (verify Game Center wording).
- "actually" ≠ actualmente → **en realidad**; "eventually" ≠ eventualmente → **al final**; "realize" ≠ realizar → **darse cuenta**; "support" ≠ soportar → **asistencia/ayuda**.

## Apple terminology
- App Store; compras dentro de la app (verify: "compras integradas" also seen); En familia (Family Sharing); Restaurar compras; suscripción; Gestionar suscripciones.
- Cuenta de Apple (Apple Account, since 2024 (verify)); formerly ID de Apple.
- Ajustes; Notificaciones; Tiempo de uso; Game Center.
- Comprar; Cancelar; OK/Aceptar; Listo; Compartir.
