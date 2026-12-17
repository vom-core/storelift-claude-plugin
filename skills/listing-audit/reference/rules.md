# Listing rules

The limits and word lists the `listing-audit` and `rejection-check` skills
check against. Match words as whole words, case-insensitive. In Chinese,
Japanese and Korean text, match the characters anywhere. A match is a risk
to report with the field and the matched text, not a verdict.

## Character limits

Count characters (Unicode code points), not bytes.

| Store | Field | Limit |
|---|---|---|
| App Store | name | 30 |
| App Store | subtitle | 30 |
| App Store | keyword field | 100 (also report UTF-8 bytes; if they pass 100 on a non-Latin field and a save is refused, shorten to 100 bytes) |
| App Store | promotional text | 170 |
| App Store | description | 4000 |
| App Store | What's New | 4000 |
| Google Play | title | 30 |
| Google Play | short description | 80 |
| Google Play | full description | 4000 |
| Google Play | release notes | 500 |

A field over its limit is **high**: the console will not save it.

## Severity of a claim by field

Price and ranking words weigh more in the fields that are read most closely.

| Field | App Store | Google Play |
|---|---|---|
| name / title | high | high |
| subtitle / short description | medium | medium |
| keyword field | high | – |
| promotional text, description, notes | low | low |

## Wording checks

| Check | Where | Severity | Rule | Words |
|---|---|---|---|---|
| Placeholder text | every field | high | 2.1 | `lorem ipsum`, `ipsum dolor`, `lorem`, `todo`, `tbd`, `placeholder`, `your app name`, `app name here`, `insert text`, `xxx`, `{{`, `[app name]`, `[your app]` (`TODO` only in capitals) |
| VPN | every field | high (iOS), medium (Play) | 5.4 | `vpn`; write the term out in full when it means something else |
| Price words | every field | by field | 2.3.7 | `free`, `for free`, `free download`, `on sale`, `sale`, `discount`, `% off`, `half price`, `cheap`, `ücretsiz`, `bedava`, `indirim`, `indirimli`, `kostenlos`, `kostenlose`, `gratis`, `rabatt`, `gratuito`, `gratuita`, `descuento`, `oferta`, `gratuit`, `gratuite`, `réduction`, `soldes`, `promo`, `grátis`, `desconto`, `promoção`, `sconto`, `бесплатно`, `бесплатный`, `бесплатная`, `бесплатное`, `скидка`, `скидки`, `無料`, `割引`, `セール`, `무료`, `할인`, `免费`, `折扣`, `优惠`, `免費` (skip hyphenated forms such as `sugar-free`, `ad-free`) |
| Currency signs | name, subtitle, keyword field, short description | by field | 2.3.7 | `$`, `€`, `£`, `¥`, `₺`, `₽`, `₩`, `usd`, `eur` |
| Ranking claims | every field | by field | store policy | `#1`, `no. 1`, `no.1`, `nr. 1`, `nr.1`, `number one`, `number 1`, `best`, `the best`, `top`, `top-rated`, `top rated`, `app of the year`, `editor's choice`, `editors' choice`, `editor’s choice`, `award-winning`, `award winning`, `best-selling`, `bestseller`, `en iyi`, `bir numara`, `1 numara`, `en popüler`, `yılın uygulaması`, `beste`, `bester`, `bestes`, `nummer 1`, `testsieger`, `el mejor`, `la mejor`, `mejor`, `número 1`, `nº 1`, `n.º 1`, `meilleur`, `meilleure`, `n°1`, `n° 1`, `numéro 1`, `melhor`, `número um`, `migliore`, `n. 1`, `лучший`, `лучшая`, `лучшее`, `№1`, `№ 1`, `номер 1`, `ナンバーワン`, `1位`, `最高の`, `人気no.1`, `최고의`, `1위`, `넘버원`, `最佳`, `最好的`, `第一名`, `排名第一` |
| Other platforms (App Store text) | every field | high | 2.3.10 | `android`, `google play`, `play store`, `apk`, `galaxy store`, `appgallery`, `windows phone` |
| Other platforms (Google Play text) | every field | medium; low in the full description | Play metadata policy | `app store`, `ios`, `iphone`, `ipad`, `apple watch` |
| Apple trademarks | App Store name, subtitle | medium | 5.2.5 | `iphone`, `ipad`, `ios`, `ipados`, `apple`, `apple watch`, `apple tv`, `siri`, `facetime`, `imessage`, `icloud`, `airpods`, `macos`, `watchos`, `carplay`, `app store` |
| Kids wording | App Store, every field | medium | 2.3.8 | `for kids`, `for children`, `çocuklar için`, `çocuk için`, `für kinder`, `para niños`, `pour enfants`, `pour les enfants`, `para crianças`, `per bambini`, `для детей`, `子供向け`, `子ども向け`, `어린이용`, `아이들을 위한`, `儿童版`, `兒童版` |
| Other brands | every field (plus the competitor names the user gives) | high in name, subtitle, keywords; medium elsewhere | 2.3.7 | `instagram`, `facebook`, `whatsapp`, `tiktok`, `snapchat`, `youtube`, `netflix`, `spotify`, `chatgpt`, `openai`, `uber`, `lyft`, `tinder`, `bumble`, `telegram`, `canva`, `capcut`, `duolingo`, `minecraft`, `roblox`, `fortnite`, `pinterest`, `twitter`, `shazam`, `google`, `microsoft`, `amazon`, `airbnb`, `paypal`, `venmo`, `strava`, `notion`, `slack`, `discord`, `reddit`, `linkedin`, `wechat`, `kakaotalk`, `pokémon`, `pokemon`, `candy crush`, `clash of clans`, `among us`, `genshin`, `photoshop`, `lightroom`, `garageband`, `imovie`, `pubg`, `zoom meetings` (not `google` when followed by `play`) |
| Beta or demo | name, subtitle | medium | 2.2 | `beta`, `demo`, `trial version`, `test version`, `test build`, `deneme sürümü`, `testversion`, `versión de prueba`, `version d'essai`, `versão de teste`, `тестовая версия`, `体験版`, `체험판`, `试用版`, `測試版` |
| Emoji | name, subtitle | high in a Play title; medium in an App Store name; low elsewhere | store policy | any emoji |
| Repeated symbols | name, subtitle | low (iOS), medium (Play) | store policy | the same symbol twice or more (`!!`, `★★`), or `!?` runs |
| Year | name, subtitle | low | advice | a year such as 2026: it dates the listing |
| All capitals | Play title | medium | Play metadata policy | 6 or more letters, all capitals, more than one word |
| Future features | description, promotional text | low | store policy | `coming soon`, `yakında`, `demnächst`, `próximamente`, `bientôt disponible`, `em breve`, `скоро`, `近日公開`, `출시 예정`, `即将推出` |
| Keyword stuffing | Play full description | medium | Play metadata policy | one word (4+ letters) used 10 or more times and at least 4% of the words, in a description of 40+ words |

## Subscriptions (App Store)

- **No Terms of Use (3.1.2), high.** When the app sells auto-renewable
  subscriptions, the description must contain a Terms of Use link (a URL
  containing `terms`, `eula`, `tos`, `legal`, `conditions`, `agb`) or one
  of these names: `terms of use`, `terms of service`, `terms and conditions`, `terms & conditions`, `eula`, `end user license`, `end-user license`, `license agreement`, `stdeula`, `kullanım koşulları`, `kullanım şartları`, `hizmet şartları`, `kullanıcı sözleşmesi`, `lisans sözleşmesi`, `nutzungsbedingungen`, `agb`, `lizenzvereinbarung`, `términos de uso`, `términos y condiciones`, `términos del servicio`, `condiciones de uso`, `conditions d'utilisation`, `conditions d’utilisation`, `conditions générales`, `contrat de licence`, `termos de uso`, `termos de serviço`, `termos e condições`, `termini di utilizzo`, `termini e condizioni`, `condizioni d'uso`, `gebruiksvoorwaarden`, `algemene voorwaarden`, `условия использования`, `пользовательское соглашение`, `лицензионное соглашение`, `условия обслуживания`, `利用規約`, `使用許諾`, `이용약관`, `서비스 약관`, `이용 약관`, `使用条款`, `服务条款`, `使用條款`, `服務條款`, `用户协议`.
- **Price or trial in a purchase name (2.3.2), high.** In-app purchase
  display names must not hold an amount (`$4.99`, `99 TL`), a price word
  from the list above (except `ad-free` style forms) or one of: `free trial`, `trial`, `days free`, `day free`, `week free`, `month free`, `free for`, `% off`, `intro offer`, `introductory`, `ücretsiz deneme`, `deneme`, `gün ücretsiz`, `kostenlos testen`, `probeabo`, `testphase`, `gratis testen`, `prueba gratis`, `prueba gratuita`, `días gratis`, `essai gratuit`, `essai`, `jours gratuits`, `teste grátis`, `avaliação gratuita`, `dias grátis`, `prova gratuita`, `пробный`, `пробная`, `пробный период`, `бесплатный период`, `無料体験`, `無料トライアル`, `トライアル`, `お試し`, `무료 체험`, `체험`, `免费试用`, `试用`, `免費試用`, `試用`.

## Keyword field (App Store)

All **low** (advice): each one is room that could hold another word.

- Spaces after or before commas (each space is a wasted character).
- No commas at all in a field with more than one word.
- The same word twice (compare with accents folded: `ruya` = `rüya`).
- A word already in the name or subtitle.
- The app's own name (the part of the name before `:`, `-`, `–`, `—` or `|`).
- Singular and plural of the same word.
- Generic words: `games`, `game`, `photo`, `video`, `health`, `fitness`, `finance`, `music`, `education`, `productivity`, `utilities`, `lifestyle`, `social`, `sports`, `travel`, `weather`, `news`, `books`, `business`, `entertainment`, `navigation`, `shopping`, `medical`, `reference`, `food`, `drink`, `app`, `apps`, `iphone`, `ipad`.

Words that do not earn a place in the keyword field on their own:
`a`, `an`, `and`, `app`, `best`, `bir`, `bu`, `da`, `de`, `en`, `for`, `free`, `get`, `how`, `ile`, `in`, `is`, `it`, `için`, `my`, `new`, `of`, `on`, `the`, `to`, `uygulama`, `ve`, `what`, `with`, `yeni`, `you`, `your`, `ücretsiz`.

## Subtitle (both stores)

- A subtitle or short description that repeats words from the name is
  **low** (advice): those words are already indexed.

