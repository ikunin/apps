# Portuguese (pt-BR) style guide — English → Brazilian Portuguese for iOS games and apps

## Register
- App UI, App Store listing, IAP names, captions: **você** (informal Brazilian). Imperative in você-form: "Toque", "Jogue", "Ganhe".
- Legal texts (Termos, Privacidade): formal impersonal ("o usuário", "Você" in contracts is acceptable), unless the project overrides.
- Never use European tu-forms ("Toca", "Joga") or European vocabulary (ecrã, telemóvel, utilizador).

## Punctuation and quotes
- Quotes: “…”; nested ‘…’.
- Apostrophe: ’ (U+2019) (rare: "d’água").
- Dash: em dash — for incises, with spaces; ranges 2–4.
- Ellipsis: … (U+2026), no space before.

## Spaces
- No space before ? ! : ;.
- Percent without space: "25%".
- Currency: "R$ 12,99" (no-break space after R$).

## Capitals
- Sentence case for running text, headers, buttons: "Restaurar compras", "Sala de prêmios". Apple pt-BR capitalises some feature names ("Compartilhamento Familiar") — follow Apple there.
- No capitals on days, months, languages, nationalities.
- Brand/plan names in English casing: Arcade Pass, Full Arcade, Grand Arcade.

## Plural categories
- CLDR: **one** (0 and 1, 1.5), **many** (exact millions: "1 milhão de moedas"), **other** (2, 3 …).
- Note: in pt the **one** category covers 0 — but Brazilians write "0 moedas" naturally; if "one" text says "%lld moeda", 0 shows "0 moeda". Prefer a zero-safe phrasing or a separate zero variant if the catalogue supports it (verify how Xcode applies one to 0 for pt).
- many = "%lld de moedas" if asked; otherwise same as other.
- Agreement: "%lld moeda ganha" / "%lld moedas ganhas".

## Numbers, percent, currency
- Decimal comma, grouping dot: 1.234,5.
- "25%".
- "R$ 12,99"; dollar prices "US$ 0,99". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position.

## Gender, case and agreement with terms
- Approved terms carry gender; articles agree: "a Sala de prêmios", "o balcão".
- Contractions: de + o = do, em + a = na ("na Sala de prêmios", "do Arcade Pass").
- English plan names: masculine by default ("o Arcade Pass", "o Full Arcade") (verify project choice).
- Avoid gendering the player: "Boas-vindas" instead of "Bem-vindo(a)".

## Length
- Expect +20–30 % vs English.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Shorten by imperatives, dropping articles, "+" for "mais".

## Glyph traps
- Precomposed ã õ ç á é ê ó ô (NFC).
- "R$" with a real dollar sign, not S.
- l / I / 1, O / 0 in codes and counts.
- No Cyrillic/Greek look-alikes in Latin words.

## Calques and false friends
- "Prize Room" → ~~Quarto de prêmios~~ / ~~Prize Room~~ → **Sala de prêmios** (verify against glossary).
- "claw machine" → ~~máquina de garras~~ → **máquina de garra** / **máquina de pelúcia** (verify).
- "skill game" → **jogo de habilidade**.
- "free trial" → ~~julgamento grátis~~ → **teste grátis** / **avaliação gratuita** (Apple wording (verify)).
- "Unlock" → **Desbloquear**.
- "tickets" (redemption) → **tíquetes** / **tickets** (verify); "coins" → **moedas**; "tokens" → **fichas**.
- "Achievements" → **Conquistas**; "Leaderboard" → **Placar** / **Classificação** (verify Game Center).
- "push" ≠ puxar (pull) → **empurrar**; "pretend" ≠ pretender (intend) → **fingir**; "actually" ≠ atualmente → **na verdade**; "exquisite" ≠ esquisito.

## Apple terminology
- App Store; compras dentro do app; Compartilhamento Familiar; Restaurar Compras (verify casing); assinatura (subscription, not "inscrição"); Gerenciar Assinaturas.
- Conta Apple (Apple Account, since 2024 (verify)); formerly ID Apple.
- Ajustes; Notificações; Tempo de Uso; Game Center.
- Comprar; Cancelar; OK; Concluído (Done); Compartilhar.
