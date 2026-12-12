# Japanese (ja) style guide — English → Japanese for iOS games and apps

## Register
- App UI messages, App Store listing, captions: **です・ます** (plain polite, friendly). Avoid stiff keigo (〜でございます) and avoid casual だ/である in messages.
- Buttons, menu items, tabs: noun or short verb form without です/ます: 「購入」「復元」「プレイ」「閉じる」.
- Captions/headlines may be short noun phrases or exclamations: 「22台のゲーム機で遊ぼう！」.
- Legal texts (利用規約, プライバシーポリシー): formal である調 / 「〜ものとします」 style, unless the project overrides.
- Address the player without あなた where possible; Japanese omits the subject.

## Punctuation and quotes
- Full-width 、 and 。 in Japanese sentences. No period on buttons or short labels.
- Quotes: 「…」; nested 『…』 (also for titles of works).
- ！ and ？ full-width, followed by a full-width space when the sentence continues (not at line end).
- Ellipsis: …… (two U+2026) in prose; a single … in tight UI is acceptable (verify project choice).
- Wave dash 〜 (U+301C) for ranges ("1〜5"); not ~ (tilde) in Japanese text.
- Middle dot ・ for separating katakana words ("ゲーム・センター") only when needed.

## Spaces
- No spaces between Japanese words.
- Between Japanese and Latin words/brand names: half-width space as Apple does ("Grand Arcade で遊ぶ", "Apple アカウント") (verify Apple's current spacing convention); be consistent within the project.
- Digits with counters: no space ("3枚", "22台"). Percent and currency: "25%", "¥1,200".

## Capitals
- No case in Japanese; Latin brand/plan names keep English casing: Grand Arcade, Arcade Pass, Full Arcade.
- Don't put Japanese text in all-caps contexts; if a style uppercases text, check Latin parts only.

## Plural categories
- CLDR: **other** only. One string for all counts: "%lld枚のコイン" / "コイン%lld枚".
- Use the right counter: 枚 (flat: tickets, cards, coins), 個 (objects/prizes), 台 (machines), 回 (times/plays), 日 (days), 人 (people).

## Numbers, percent, currency
- Half-width digits always (1, 2, 3), never full-width (１２３).
- Grouping comma, decimal point: 1,234.5. Large numbers may use 万 (12万) in prose; counts from placeholders stay as formatted.
- "25%"; yen "¥1,200" or "1,200円" — money is formatted in code: keep %@, %lld, %1$@ exactly; reorder only by position (%2$@ … %1$lld).

## Gender, case and agreement with terms
- No gender/case; particles carry the role. Particles after Latin names attach normally: "Arcade Pass で", "Full Arcade を購入", "Grand Arcade へようこそ".
- An approved term is used verbatim; never re-katakanise an English name that stays English (Arcade Pass stays Latin, not アーケードパス).
- Placeholders inside a sentence need a particle that works for any value: "%@を獲得しました".

## Length
- Character count is usually 30–50 % shorter than English, but each glyph is roughly double width: visual width is often similar. Check buttons.
- App Store name/subtitle 30 characters; IAP display name ≤ 30, IAP description ≤ 55 (project limit). Use the space for keywords naturally.
- Avoid line breaks inside a word or between a number and its counter.

## Glyph traps
- ー (U+30FC long vowel) vs 一 (U+4E00 kanji "one") vs ― (U+2015) vs − (minus) vs - (hyphen): "コイン", "ゲーム" must use ー.
- カ (katakana ka) vs 力 (kanji chikara); エ vs 工; ロ vs 口; ニ vs 二; ハ vs 八; ト vs 卜; タ vs 夕.
- Katakana pairs: ソ vs ン, シ vs ツ; ヘ (katakana) vs へ (hiragana).
- Full-width vs half-width: digits and Latin letters half-width; katakana always full-width (no ｶﾀｶﾅ).
- Small kana ッ ャ ュ ョ ァ must be small where required ("キャッチ").
- Chinese simplified/variant glyphs pasted from other sources (e.g., 画 vs 畫, 戏 vs 戲): use Japanese forms.

## Calques and false friends
- "claw machine" → ~~爪マシン~~ / ~~クローマシン~~ → **クレーンゲーム** (do not use UFOキャッチャー, a Sega trademark).
- "prize" (arcade) → ~~賞~~ (award) → **景品**.
- "Prize Room" → ~~賞の部屋~~ / ~~Prize Room~~ → glossary term, e.g. **景品ルーム** (verify against glossary).
- "Prize Counter" → ~~賞カウンター~~ → **景品交換所** / **景品カウンター** (verify against glossary).
- "skill game" → ~~スキルゲーム~~ (unclear) → **腕前で遊ぶゲーム** or rephrase (verify).
- "free trial" → **無料トライアル**; "Restore Purchases" → **購入を復元**.
- "Unlock" → **アンロック** / **解放** (games); not ロック解除 (device unlock).
- "tickets" → **チケット**; "coins" → **コイン** (not メダル unless the project calls them medals); "tokens" → **トークン** (verify).
- "Achievements" → **達成項目** (Game Center); "Leaderboard" → **リーダーボード**; "high score" → **ハイスコア**.
- "Tap" → **タップ**; "Play now" → **今すぐプレイ**.

## Apple terminology
- App Store; App内課金; ファミリー共有; 購入を復元; サブスクリプション; サブスクリプションを管理.
- Apple アカウント (Apple Account (verify spacing)); formerly Apple ID.
- 設定; 通知; スクリーンタイム; Game Center.
- 購入; キャンセル; OK; 完了; 共有.
