#!/usr/bin/env python3
"""Offline check of App Store / Google Play listing text.

Reads a JSON object (file path or "-" for stdin) and prints every field's
length against its store limit, then the findings: limits, keyword-field
waste, repeats between fields, and wording the stores' rules object to.

Standard library only. No network access. Nothing is written anywhere.

Input shape:
{
  "store": "ios" | "play",
  "fields": {
    // ios:  name, subtitle, keywords, promo, description, whats_new
    // play: title, short, full, release_notes
  },
  "competitors": ["Other App"],      // optional, names to look for
  "iaps": ["Pro Yearly"],            // optional, in-app purchase display names
  "subscription": true               // optional, true if the app sells
                                     // auto-renewable subscriptions
}

Usage:
  python3 check_listing.py listing.json
  python3 check_listing.py - < listing.json
  python3 check_listing.py listing.json --json
"""

import json
import re
import sys
import unicodedata

LIMITS = {
    "ios": [
        ("name", 30, "name"),
        ("subtitle", 30, "sub"),
        ("keywords", 100, "keywords"),
        ("promo", 170, "promo"),
        ("description", 4000, "long"),
        ("whats_new", 4000, "notes"),
    ],
    "play": [
        ("title", 30, "name"),
        ("short", 80, "sub"),
        ("full", 4000, "long"),
        ("release_notes", 500, "notes"),
    ],
}

# Severity of a claim by field role: the name and the short line are what
# reviewers and policies read most closely.
CLAIM = {
    "ios": {"name": "high", "sub": "medium", "keywords": "high", "promo": "low", "long": "low", "notes": "low"},
    "play": {"name": "high", "sub": "medium", "long": "low", "notes": "low"},
}

# basis: "guideline" (a store rule) or "advice" (a writing suggestion).
# guideline: App Review Guideline number, App Store only.
RULES = {
    "over_limit": ("guideline", None),
    "placeholder": ("guideline", "2.1"),
    "vpn": ("guideline", "5.4"),
    "price_claim": ("guideline", "2.3.7"),
    "rank_claim": ("guideline", None),
    "other_platform": ("guideline", "2.3.10"),
    "apple_mark": ("guideline", "5.2.5"),
    "kids_term": ("guideline", "2.3.8"),
    "brand_name": ("guideline", "2.3.7"),
    "beta_term": ("guideline", "2.2"),
    "emoji": ("guideline", None),
    "special_chars": ("guideline", None),
    "all_caps": ("guideline", None),
    "future_feature": ("guideline", None),
    "stuffing": ("guideline", None),
    "iap_price_words": ("guideline", "2.3.2"),
    "sub_no_terms": ("guideline", "3.1.2"),
    "year_in_title": ("advice", None),
    "sub_repeats_name": ("advice", None),
    "kw_space": ("advice", None),
    "kw_no_commas": ("advice", None),
    "kw_duplicate": ("advice", None),
    "kw_in_listing": ("advice", None),
    "kw_app_name": ("advice", None),
    "kw_plural": ("advice", None),
    "kw_generic": ("advice", None),
    "kw_bytes": ("advice", None),
}

TERMS = {
    "vpn": ["vpn"],
    "price": [
        "free", "for free", "free download", "on sale", "sale", "discount", "% off", "half price", "cheap",
        "ücretsiz", "bedava", "indirim", "indirimli",
        "kostenlos", "kostenlose", "gratis", "rabatt",
        "gratuito", "gratuita", "descuento", "oferta",
        "gratuit", "gratuite", "réduction", "soldes", "promo",
        "grátis", "desconto", "promoção", "sconto",
        "бесплатно", "бесплатный", "бесплатная", "бесплатное", "скидка", "скидки",
        "無料", "割引", "セール", "무료", "할인", "免费", "折扣", "优惠", "免費",
    ],
    "currency": ["$", "€", "£", "¥", "₺", "₽", "₩", "usd", "eur"],
    "rank": [
        "#1", "no. 1", "no.1", "nr. 1", "nr.1", "number one", "number 1", "best", "the best", "top",
        "top-rated", "top rated", "app of the year", "editor's choice", "editors' choice", "editor’s choice",
        "award-winning", "award winning", "best-selling", "bestseller",
        "en iyi", "bir numara", "1 numara", "en popüler", "yılın uygulaması",
        "beste", "bester", "bestes", "nummer 1", "testsieger",
        "el mejor", "la mejor", "mejor", "número 1", "nº 1", "n.º 1",
        "meilleur", "meilleure", "n°1", "n° 1", "numéro 1",
        "melhor", "número um", "migliore", "n. 1",
        "лучший", "лучшая", "лучшее", "№1", "№ 1", "номер 1",
        "ナンバーワン", "1位", "最高の", "人気no.1", "최고의", "1위", "넘버원",
        "最佳", "最好的", "第一名", "排名第一",
    ],
    "platform_on_ios": ["android", "google play", "play store", "apk", "galaxy store", "appgallery", "windows phone"],
    "platform_on_play": ["app store", "ios", "iphone", "ipad", "apple watch"],
    "apple_marks": [
        "iphone", "ipad", "ios", "ipados", "apple", "apple watch", "apple tv", "siri", "facetime", "imessage",
        "icloud", "airpods", "macos", "watchos", "carplay", "app store",
    ],
    "brands": [
        "instagram", "facebook", "whatsapp", "tiktok", "snapchat", "youtube", "netflix", "spotify", "chatgpt",
        "openai", "uber", "lyft", "tinder", "bumble", "telegram", "canva", "capcut", "duolingo", "minecraft",
        "roblox", "fortnite", "pinterest", "twitter", "shazam", "google", "microsoft", "amazon", "airbnb",
        "paypal", "venmo", "strava", "notion", "slack", "discord", "reddit", "linkedin", "wechat", "kakaotalk",
        "pokémon", "pokemon", "candy crush", "clash of clans", "among us", "genshin", "photoshop", "lightroom",
        "garageband", "imovie", "pubg", "zoom meetings",
    ],
    "kids": [
        "for kids", "for children", "çocuklar için", "çocuk için", "für kinder", "para niños", "pour enfants",
        "pour les enfants", "para crianças", "per bambini", "для детей", "子供向け", "子ども向け", "어린이용",
        "아이들을 위한", "儿童版", "兒童版",
    ],
    "beta": [
        "beta", "demo", "trial version", "test version", "test build", "deneme sürümü", "testversion",
        "versión de prueba", "version d'essai", "versão de teste", "тестовая версия", "体験版", "체험판",
        "试用版", "測試版",
    ],
    "placeholder": [
        "lorem ipsum", "ipsum dolor", "lorem", "todo", "tbd", "placeholder", "your app name", "app name here",
        "insert text", "xxx", "{{", "[app name]", "[your app]",
    ],
    "future": ["coming soon", "yakında", "demnächst", "próximamente", "bientôt disponible", "em breve", "скоро",
               "近日公開", "출시 예정", "即将推出"],
    "generic": [
        "games", "game", "photo", "video", "health", "fitness", "finance", "music", "education", "productivity",
        "utilities", "lifestyle", "social", "sports", "travel", "weather", "news", "books", "business",
        "entertainment", "navigation", "shopping", "medical", "reference", "food", "drink", "app", "apps",
        "iphone", "ipad",
    ],
    "iap_trial": [
        "free trial", "trial", "days free", "day free", "week free", "month free", "free for", "% off",
        "intro offer", "introductory", "ücretsiz deneme", "deneme", "gün ücretsiz", "kostenlos testen",
        "probeabo", "testphase", "gratis testen", "prueba gratis", "prueba gratuita", "días gratis",
        "essai gratuit", "essai", "jours gratuits", "teste grátis", "avaliação gratuita", "dias grátis",
        "prova gratuita", "пробный", "пробная", "пробный период", "бесплатный период", "無料体験",
        "無料トライアル", "トライアル", "お試し", "무료 체험", "체험", "免费试用", "试用", "免費試用", "試用",
    ],
    "terms_of_use": [
        "terms of use", "terms of service", "terms and conditions", "terms & conditions", "eula",
        "end user license", "end-user license", "license agreement", "stdeula",
        "kullanım koşulları", "kullanım şartları", "hizmet şartları", "kullanıcı sözleşmesi",
        "lisans sözleşmesi", "nutzungsbedingungen", "agb", "lizenzvereinbarung", "términos de uso",
        "términos y condiciones", "términos del servicio", "condiciones de uso", "conditions d'utilisation",
        "conditions d’utilisation", "conditions générales", "contrat de licence", "termos de uso",
        "termos de serviço", "termos e condições", "termini di utilizzo", "termini e condizioni",
        "condizioni d'uso", "gebruiksvoorwaarden", "algemene voorwaarden", "условия использования",
        "пользовательское соглашение", "лицензионное соглашение", "условия обслуживания", "利用規約",
        "使用許諾", "이용약관", "서비스 약관", "이용 약관", "使用条款", "服务条款", "使用條款", "服務條款",
        "用户协议",
    ],
}

# Words that never earn a place in the keyword field on their own.
STOP = {
    "ve", "ile", "için", "bir", "bu", "de", "da", "en", "the", "and", "for", "with", "your", "you", "app",
    "uygulama", "free", "ücretsiz", "new", "yeni", "best", "of", "to", "my", "in", "on", "a", "an", "is", "it",
    "how", "what", "get",
}

DENSE_SCRIPTS = ("CJK", "HIRAGANA", "KATAKANA", "HANGUL")
REPEATED_SPECIAL = re.compile(r"([!?*★☆♥✓✔•~^=+_|])\1+|[!?]{2,}")
YEAR = re.compile(r"(?<![\w#.,])(20[0-3]\d)(?![\w%.,])(?!\s?%)")
IAP_AMOUNT = re.compile(
    r"(?:[$€£¥₺₽₩₹]\s?\d+(?:[.,]\d+)?|(?<![\w])\d+(?:[.,]\d{1,2})?\s?(?:[$€£¥₺₽₩₹]|usd|eur|tl|try)(?![^\W\d_]))",
    re.IGNORECASE,
)
TERMS_LINK = re.compile(r"https?://\S*(?:terms|eula|tos\b|legal|conditions|agb|kosullar|kullanim)", re.IGNORECASE)


def chars(s):
    return len(s or "")


def utf8_bytes(s):
    return len((s or "").encode("utf-8"))


def _script(ch):
    try:
        return unicodedata.name(ch).split(" ")[0]
    except ValueError:
        return ""


def _is_dense(text):
    return any(_script(ch) in DENSE_SCRIPTS for ch in text)


def _is_emoji(ch):
    cp = ord(ch)
    return (
        0x1F300 <= cp <= 0x1FAFF
        or 0x2600 <= cp <= 0x27BF
        or 0x1F000 <= cp <= 0x1F2FF
        or 0x2B00 <= cp <= 0x2BFF
    )


def _boundary_ok(text, idx, term_script):
    """True when the character at idx does not continue a word of the term's script."""
    if idx < 0 or idx >= len(text):
        return True
    ch = text[idx]
    if ch.isdigit():
        return False
    if not ch.isalpha():
        return True
    if term_script in ("LATIN", "CYRILLIC"):
        return _script(ch) != term_script
    return False


def find_term(text, term):
    """Every (start, end) where term occurs in text as a whole word, case-insensitive."""
    lower = (text or "").lower()
    t = term.lower()
    out = []
    if not t:
        return out
    dense = _is_dense(t)
    letters = [c for c in t if c.isalpha()]
    term_script = "LATIN"
    if letters and any(_script(c) == "CYRILLIC" for c in letters):
        term_script = "CYRILLIC"
    elif letters and not all(_script(c) == "LATIN" for c in letters):
        term_script = "OTHER"
    i = lower.find(t)
    while i >= 0:
        end = i + len(t)
        ok = True
        if not dense:
            if t[0].isalnum() and not _boundary_ok(lower, i - 1, term_script):
                ok = False
            if t[-1].isalnum() and not _boundary_ok(lower, end, term_script):
                ok = False
        if ok:
            out.append((i, end))
        i = lower.find(t, i + 1)
    return out


def hits_of(text, terms, skip=None):
    """First hit of each term, longest terms first, overlapping hits dropped."""
    taken = []
    found = []
    for term in sorted(terms, key=len, reverse=True):
        for start, end in find_term(text, term):
            if skip and skip(text, start, end, term):
                continue
            if any(start < e and end > s for s, e in taken):
                continue
            taken.append((start, end))
            found.append((term, text[start:end]))
            break
    return found


def normalize(s):
    s = unicodedata.normalize("NFC", s or "").lower().replace("\u0307", "")
    out = []
    for ch in s:
        if ch.isalnum() or unicodedata.category(ch).startswith("M") or ch.isspace():
            out.append(ch)
        else:
            out.append(" ")
    return [w for w in "".join(out).split() if w]


def fold(word):
    """Accent folding for Latin letters only (store search treats 'ruya' and 'rüya' as one word)."""
    decomposed = unicodedata.normalize("NFD", word)
    kept = []
    prev_latin = False
    for ch in decomposed:
        if unicodedata.category(ch) == "Mn" and prev_latin:
            continue
        kept.append(ch)
        if ch.isalpha():
            prev_latin = _script(ch) == "LATIN"
    return unicodedata.normalize("NFC", "".join(kept))


def is_keyword_token(w):
    return w not in STOP and (len(w) >= 3 or _is_dense(w))


def is_plural(a, b):
    return b == a + "s" or b == a + "es" or (a.endswith("y") and b == a[:-1] + "ies")


def _hyphenated(text, start, end, term):
    return term == "free" and ((start > 0 and text[start - 1] == "-") or (end < len(text) and text[end] == "-"))


def _ad_free(text, start, end, term):
    if term not in ("free", "for free"):
        return False
    before = text[max(0, start - 5):start].lower()
    return bool(re.search(r"(?:^|[^a-z])(?:ad|ads|no)[\s-]$", before)) or _hyphenated(text, start, end, "free")


def check(listing):
    store = "play" if listing.get("store") == "play" else "ios"
    ios = store == "ios"
    fields = listing.get("fields") or {}
    defs = LIMITS[store]
    findings = []
    lengths = []

    def add(rule, field, severity, **extra):
        basis, guideline = RULES.get(rule, ("advice", None))
        f = {"rule": rule, "field": field, "severity": severity, "basis": basis}
        if ios and guideline:
            f["guideline"] = guideline
        f.update(extra)
        findings.append(f)

    competitors = [c.strip() for c in (listing.get("competitors") or []) if isinstance(c, str) and len(c.strip()) >= 2]
    value = lambda fid: str(fields.get(fid) or "")
    name_id = defs[0][0]
    sub_id = defs[1][0]

    unknown = sorted(set(fields) - {d[0] for d in defs})

    for fid, limit, role in defs:
        text = value(fid)
        n = chars(text)
        row = {"field": fid, "chars": n, "limit": limit, "left": limit - n}
        if ios and fid == "keywords":
            row["bytes"] = utf8_bytes(text)
        lengths.append(row)
        if not text.strip():
            continue
        claim = CLAIM[store][role]

        if n > limit:
            add("over_limit", fid, "high", n=n, limit=limit)
        if ios and fid == "keywords" and n <= limit and utf8_bytes(text) > limit:
            add("kw_bytes", fid, "low", n=utf8_bytes(text), limit=limit)

        for term, match in hits_of(text, TERMS["placeholder"],
                                   skip=lambda t, s, e, k: k == "todo" and t[s:e] != "TODO"):
            add("placeholder", fid, "high", term=match)
        for term, match in hits_of(text, TERMS["vpn"]):
            add("vpn", fid, "high" if ios else "medium", term=match)
        for term, match in hits_of(text, TERMS["price"], skip=_hyphenated):
            add("price_claim", fid, claim, term=match)
        if role not in ("long", "promo", "notes"):
            for term, match in hits_of(text, TERMS["currency"]):
                add("price_claim", fid, claim, term=match)
        for term, match in hits_of(text, TERMS["rank"]):
            add("rank_claim", fid, claim, term=match)

        if ios:
            for term, match in hits_of(text, TERMS["platform_on_ios"]):
                add("other_platform", fid, "high", term=match)
            if role in ("name", "sub"):
                for term, match in hits_of(text, TERMS["apple_marks"]):
                    add("apple_mark", fid, "medium", term=match)
            for term, match in hits_of(text, TERMS["kids"]):
                add("kids_term", fid, "medium", term=match)
        else:
            for term, match in hits_of(text, TERMS["platform_on_play"]):
                add("other_platform", fid, "low" if role == "long" else "medium", term=match)

        brand_sev = "medium" if role in ("long", "promo", "notes") else "high"
        google_play = lambda t, s, e, k: k == "google" and re.match(r"\s*play", t[e:], re.IGNORECASE) is not None
        seen_brands = set()
        for term, match in hits_of(text, TERMS["brands"], skip=google_play):
            seen_brands.add(match.lower())
            add("brand_name", fid, brand_sev, term=match)
        for term, match in hits_of(text, competitors):
            if match.lower() not in seen_brands:
                add("brand_name", fid, brand_sev, term=match)

        if role in ("name", "sub"):
            for term, match in hits_of(text, TERMS["beta"]):
                add("beta_term", fid, "medium", term=match)
            emoji = next((ch for ch in text if _is_emoji(ch)), None)
            if emoji:
                sev = "high" if (not ios and role == "name") else ("medium" if role == "name" else "low")
                add("emoji", fid, sev, term=emoji)
            m = REPEATED_SPECIAL.search(text)
            if m:
                add("special_chars", fid, "low" if ios else "medium", term=m.group(0))
            y = YEAR.search(text)
            if y:
                add("year_in_title", fid, "low", term=y.group(1))
        if not ios and role == "name":
            letters = "".join(ch for ch in text if ch.isalpha())
            if len(letters) >= 6 and letters == letters.upper() and letters != letters.lower() and " " in text.strip():
                add("all_caps", fid, "medium")
        if role in ("long", "promo"):
            for term, match in hits_of(text, TERMS["future"]):
                add("future_feature", fid, "low", term=match)
        if ios and role == "long" and listing.get("subscription") is True:
            if not (TERMS_LINK.search(text) or hits_of(text, TERMS["terms_of_use"])):
                add("sub_no_terms", fid, "high")

    if ios:
        seen = set()
        for raw in listing.get("iaps") or []:
            name = str(raw or "").strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            m = IAP_AMOUNT.search(name)
            hit = m.group(0).strip() if m else None
            if not hit:
                h = hits_of(name, TERMS["iap_trial"]) or hits_of(name, TERMS["price"], skip=_ad_free)
                hit = h[0][1] if h else None
            if hit:
                add("iap_price_words", "iap", "high", term=hit, item=name)

    # Subtitle / short description that says the name again.
    if value(sub_id).strip() and value(name_id).strip():
        name_words = set(normalize(value(name_id)))
        repeated = sorted({w for w in normalize(value(sub_id)) if is_keyword_token(w) and w in name_words})
        if repeated:
            add("sub_repeats_name", sub_id, "low", words=repeated)

    if ios:
        kw = value("keywords")
        if kw.strip():
            spaces = sum(len(m) - 1 for m in re.findall(r",\s+|\s+,", kw))
            if spaces:
                add("kw_space", "keywords", "low", n=spaces)
            if "," not in kw and len(normalize(kw)) > 1:
                add("kw_no_commas", "keywords", "low")
            words = [fold(w) for w in normalize(kw)]
            seen, dupes = [], []
            for w in words:
                if w in seen:
                    if w not in dupes:
                        dupes.append(w)
                else:
                    seen.append(w)
            if dupes:
                add("kw_duplicate", "keywords", "low", words=dupes)
            listing_words = {fold(w) for w in normalize(value("name")) + normalize(value("subtitle"))}
            in_listing = [w for w in seen if w in listing_words]
            if in_listing:
                add("kw_in_listing", "keywords", "low", words=in_listing)
            brand = re.split(r"[:\-–—|]", value("name"))[0].strip()
            if brand and normalize(brand) and find_term(kw, brand):
                add("kw_app_name", "keywords", "low", term=brand)
            pairs = [f"{a} / {b}" for a in seen for b in seen if is_plural(a, b)]
            if pairs:
                add("kw_plural", "keywords", "low", words=pairs)
            generic = [w for w in seen if w in TERMS["generic"]]
            if generic:
                add("kw_generic", "keywords", "low", words=generic)
    else:
        words = [w for w in normalize(value("full")) if len(w) >= 4]
        if len(words) >= 40:
            counts = {}
            for w in words:
                counts[w] = counts.get(w, 0) + 1
            heavy = sorted(((c, w) for w, c in counts.items() if c >= 10 and c / len(words) >= 0.04), reverse=True)
            if heavy:
                add("stuffing", "full", "medium", term=heavy[0][1], n=heavy[0][0])

    order = {"high": 0, "medium": 1, "low": 2}
    field_order = {d[0]: i for i, d in enumerate(defs)}
    field_order["iap"] = len(defs)
    findings.sort(key=lambda f: (order[f["severity"]], field_order.get(f["field"], 99)))
    return {"store": store, "lengths": lengths, "findings": findings, "unknown_fields": unknown}


def render(result):
    lines = [f"Store: {'App Store' if result['store'] == 'ios' else 'Google Play'}", ""]
    lines.append("| Field | Characters | Limit | Left |")
    lines.append("|---|---|---|---|")
    for row in result["lengths"]:
        extra = f" ({row['bytes']} bytes)" if "bytes" in row else ""
        lines.append(f"| {row['field']} | {row['chars']}{extra} | {row['limit']} | {row['left']} |")
    lines.append("")
    if result["unknown_fields"]:
        lines.append("Ignored fields (not part of this store's listing): " + ", ".join(result["unknown_fields"]))
        lines.append("")
    if not result["findings"]:
        lines.append("No findings in the text given.")
        return "\n".join(lines)
    counts = {s: sum(1 for f in result["findings"] if f["severity"] == s) for s in ("high", "medium", "low")}
    lines.append(f"Findings: {counts['high']} high, {counts['medium']} medium, {counts['low']} low")
    for f in result["findings"]:
        basis = f"Guideline {f['guideline']}" if f.get("guideline") else f["basis"]
        detail = ", ".join(
            f"{k}={v if not isinstance(v, list) else ' | '.join(v)}"
            for k, v in f.items()
            if k not in ("rule", "field", "severity", "basis", "guideline")
        )
        lines.append(f"- [{f['severity']}] {f['rule']} in {f['field']} ({basis})" + (f": {detail}" if detail else ""))
    return "\n".join(lines)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    as_json = "--json" in argv
    if not args:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    src = args[0]
    raw = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()
    try:
        listing = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Input is not valid JSON: {e}", file=sys.stderr)
        return 2
    result = check(listing)
    print(json.dumps(result, ensure_ascii=False, indent=2) if as_json else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
