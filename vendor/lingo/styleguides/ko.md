# Korean (ko) style guide — English → Korean for iOS games and apps

## Register
- App UI messages, App Store listing, captions: **해요체** (polite-informal): "코인을 받았어요", "다시 시도해 주세요".
- Buttons, menu items, tabs: noun forms without endings: "구입", "복원", "플레이", "닫기".
- Captions/headlines may use short noun phrases or 해요체 exclamations.
- Legal texts (이용 약관, 개인정보 처리방침): **합쇼체** (하십시오/합니다), unless the project overrides.
- Avoid 당신 for "you"; omit the subject or use the context.

## Punctuation and quotes
- Western punctuation: . , ! ? : (half-width).
- Quotes: “…”, nested ‘…’ (curly). Avoid 「」 and 『』 in UI.
- Ellipsis: … (U+2026); no period on buttons or short labels.
- Tilde ~ for ranges is common ("1~5"); be consistent.
- Middle dot · (U+00B7) for listing nouns ("코인·티켓").

## Spaces
- Korean uses word spacing (띄어쓰기): particles attach to the preceding word without space ("코인을", "Arcade Pass를"); bound nouns and auxiliary verbs follow standard rules ("할 수 있어요").
- Number + counter: attach when using Arabic numerals ("3개", "22대", "5장"); spaced in Hangul numerals ("세 개").
- "25%", "₩1,200" / "1,200원" — no space.

## Capitals
- No case in Korean; Latin brand/plan names keep English casing: Grand Arcade, Arcade Pass, Full Arcade.
- Uppercased styles affect only Latin parts; check them.

## Plural categories
- CLDR: **other** only. One string for all counts: "코인 %lld개".
- Don't add 들 to counted nouns ("코인 5개", not "코인들 5개").
- Counters: 개 (items/coins), 장 (tickets, cards), 대 (machines), 번/회 (times), 일 (days), 명 (people).

## Numbers, percent, currency
- Grouping comma, decimal point: 1,234.5. 만 units in prose ("1만"); placeholders stay as formatted.
- "25%"; "₩1,200" or "1,200원". Money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position (%2$@ … %1$lld).

## Gender, case and agreement with terms
- No gender; particles depend on whether the last syllable (as pronounced) ends in a consonant (받침):
  - Vowel-final: 를/가/는/로/와. Consonant-final: 을/이/은/으로/과.
  - Latin names by Korean pronunciation: "Arcade Pass" (패스) → "Arcade Pass를"; "Grand Arcade" (아케이드) → "Grand Arcade를"; "Game Center" (센터) → "Game Center에서".
- Placeholders whose value is unknown: use the dual form "%@을(를)" / "%@이(가)" or restructure so no particle follows ("획득: %@").
- Approved terms are used verbatim; don't transliterate names that stay English (Arcade Pass not 아케이드 패스).

## Length
- Character count is usually 10–30 % shorter than English; Hangul glyphs are wide, so visual width is similar. Check buttons.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit).
- Never break a line between a number and its counter or inside a word+particle.

## Glyph traps
- ㅇ vs O vs 0; ㅣ vs l vs I vs 1; ㅡ vs 一 vs - vs —; ㄹ vs 2 vs 己; ㅁ vs 口 vs ロ.
- Small-font confusions: 를/률, 아/야, 어/여, 엘/앨, 세/새 (ㅔ vs ㅐ also a spelling trap: "게임" not "개임").
- Use precomposed Hangul syllables (U+AC00–U+D7A3, NFC), never decomposed jamo or compatibility jamo (ㄱ U+3131) inside words.
- Full-width Latin/digits (ＡＢＣ１２３) never; half-width only.
- No Chinese characters (漢字) or Japanese kana pasted from other sources.

## Calques and false friends
- "claw machine" → ~~발톱 기계~~ → **인형뽑기** (기계).
- "prize" (arcade) → ~~상~~ (award) → **경품**.
- "Prize Room" → ~~상 방~~ / ~~Prize Room~~ → glossary term, e.g. **경품 보관실** (verify against glossary).
- "Prize Counter" → ~~상품 카운터~~ → **경품 교환소** (verify against glossary).
- "skill game" → ~~기술 게임~~ → **실력 게임** (verify).
- "free trial" → **무료 체험**; "Restore Purchases" → **구입 항목 복원** (verify Apple's exact label).
- "Unlock" → **잠금 해제** (content, used in games) / **해금** (game slang (verify)).
- "tickets" → **티켓**; "coins" → **코인**; "tokens" → **토큰**.
- "Achievements" → **성취 항목** (Game Center (verify)); "Leaderboard" → **순위표**; "high score" → **최고 점수**.
- "Purchase" → Apple uses **구입** (not 구매) in UI (verify).

## Apple terminology
- App Store; 앱 내 구입; 가족 공유; 구입 항목 복원 (verify); 구독; 구독 관리.
- Apple 계정 (Apple Account (verify)); formerly Apple ID.
- 설정; 알림; 스크린 타임; Game Center.
- 구입; 취소; 확인; 완료; 공유.
