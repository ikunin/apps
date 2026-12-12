# French (fr) style guide — English → French (France) for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **tu** (informal). Imperative in tu-form: "Touche", "Joue", "Récupère".
- Legal texts (Conditions d'utilisation, Confidentialité): **vous**, unless the project overrides.
- Buttons: infinitive ("Acheter", "Restaurer les achats"), which avoids tu/vous entirely. Instructions: imperative.

## Punctuation and quotes
- Quotes: « … » with narrow no-break spaces inside; nested “…”.
- Apostrophe: ’ (U+2019) everywhere ("l’arcade", "aujourd’hui"), never '.
- Dash: em/en dash — with spaces for incises; ranges "2 à 4" or 2–4.
- Ellipsis: … (U+2026), no space before.
- No serial comma before "et".

## Spaces
- Narrow no-break space U+202F before ; ! ? and inside « » (« Salut »).
- Before : use a no-break space (U+00A0) per Imprimerie nationale; U+202F is accepted by Apple — use one consistently (verify project choice).
- No-break space before %, units and currency: "25 %", "12,99 €", "3 min".
- Group separator in numbers: U+202F ("1 234"); the formatter does this — don't hand-type numbers that come from placeholders.

## Capitals
- Sentence case for titles, headers, buttons, App Store subtitle: "Restaurer les achats", "Salle des prix".
- No capitals on days, months, languages, nationalities used as adjectives.
- Accented capitals keep accents: "À", "É", "ÉTÉ" (never "ETE").
- Brand/plan names keep their English casing: Arcade Pass, Full Arcade, Grand Arcade.

## Plural categories
- CLDR: **one** (0 and 1, also 1.5), **many** (1 000 000 and large exact millions: "1 million de pièces"), **other** (2, 3 …).
- 0 is singular in French: "0 pièce". A count string gives one = "%lld pièce", other = "%lld pièces"; give many = "%lld de pièces" if the catalogue asks for it (otherwise same as other).
- Agreement of participles: "%lld pièce gagnée" / "%lld pièces gagnées".

## Numbers, percent, currency
- Decimal comma, grouping narrow space: 1 234,5.
- "25 %" (space before %).
- Currency after the amount: "12,99 €". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position.
- Ordinals: 1er, 2e (not 2ème, not 2nd).

## Gender, case and agreement with terms
- Every approved noun term has a gender; use its article and agreement: "la Salle des prix" (f), "le comptoir" (m).
- English plan names stay in English word order and take the gender of their head noun: "l’Arcade Pass" is masculine (le pass): "l’Arcade Pass est actif" (verify project choice). Never "le Pass Arcade".
- Elision before vowels/mute h: "l’Arcade Pass", "d’Arcade"; none before a consonant ("de Grand Arcade").
- Contractions: à + le = au, de + le = du. When an article before a name reads oddly, rephrase ("avec Full Arcade").

## Length
- Expect +15–30 % vs English. Buttons wrap poorly: prefer short verbs ("Jouer", "OK").
- App Store name/subtitle 30 characters each; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten by infinitive buttons, dropping "maintenant", using "+" or "×" where the UI allows.

## Glyph traps
- Œ/œ must be one glyph (U+0152/U+0153) in "œuvre", "cœur"; not "oe" in careful text.
- Accented capitals É/È/À/Ç must not be dropped in all-caps fonts.
- l / I / 1, O / 0 in codes and counts.
- Typographic ’ vs ' and « » vs << >> (never ASCII stand-ins).
- No Cyrillic/Greek look-alikes (е, о, а, р) pasted into Latin words.

## Calques and false friends
- "Prize Room" → ~~Chambre des prix~~ / ~~Prize Room~~ → **Salle des prix** (approved).
- "claw machine" → ~~machine à griffes~~ → **pince** / **machine à pince** (verify, "attrape-peluche" also used).
- "skill game" → ~~jeu de compétence~~ → **jeu d’adresse**.
- "free trial" → ~~procès gratuit~~ / ~~essai libre~~ → **essai gratuit**.
- "Unlock" (content) → ~~Déverrouiller~~ (device) → **Débloquer**.
- "tickets" → **tickets** (fine); "coins" → **pièces** (not "coins" = corners).
- "Achievements" → ~~Accomplissements~~ → **Succès** (Game Center); "Leaderboard" → **Classement**.
- "eventually" ≠ éventuellement → **finalement**; "actually" ≠ actuellement → **en fait**; "library" ≠ librairie → **bibliothèque**.
- "Prize Counter" → ~~Comptoir à prix~~ → use the project glossary (e.g. "Boutique des prix" (verify)).

## Apple terminology
- App Store; achats intégrés; Partage familial; Restaurer les achats; abonnement; Gérer les abonnements.
- Compte Apple (Apple Account, since 2024 (verify)); formerly identifiant Apple.
- Réglages (not Paramètres on iOS); Notifications; Temps d’écran; Game Center; Classements; Succès.
- Acheter; Annuler; OK; Terminé; Partager.
