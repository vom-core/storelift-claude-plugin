---
name: listing-audit
description: Audit App Store or Google Play listing text before it goes live. Checks every field against its character limit, finds wasted room in the iOS keyword field (spaces, repeats, words already in the name or subtitle, plurals, filler words), and flags wording the stores object to (price, "#1", other platforms, other brands). Use when the user pastes a name, subtitle, keyword field, promotional text or description, asks "is my listing OK", "check my keywords", "how many characters", or is about to paste new metadata into App Store Connect or Play Console.
---

# Listing text audit

Check listing text the way the consoles and reviewers read it: hard character
limits first, then waste, then wording that draws a rejection. Report what
you checked. Never rewrite the user's text silently.

## 1. Collect the text

Ask for, or read from the files the user points to:

- **App Store:** name (30), subtitle (30), keyword field (100), promotional
  text (170), description (4000), What's New (4000).
- **Google Play:** title (30), short description (80), full description
  (4000), release notes (500).

Also ask, when it matters and the user knows:

- the locale (the language the text is written in),
- whether the app sells auto-renewable subscriptions,
- the in-app purchase display names,
- the names of direct competitors (to catch them in the text).

Check one locale at a time. If the user gives several, run each separately.

## 2. Run the check (always available)

Read [reference/rules.md](reference/rules.md). It holds every character
limit and word list this check uses. Then go field by field:

1. **Count characters exactly.** Count Unicode code points, not bytes. If
   you can run code, count with a one-line command (for example Python's
   `len()` on each field, and `len(text.encode("utf-8"))` for the App Store
   keyword field) instead of counting by eye. If you counted by hand, say so.
2. **Check the wording** of each field against the lists in the reference,
   as whole words, case-insensitive. Use the severity the reference gives
   for that field.
3. **Check the keyword field** (App Store) for wasted room: spaces around
   commas, repeats, words already in the name or subtitle, the app's own
   name, singular and plural pairs, generic words.
4. If the app sells subscriptions, check the description for a Terms of Use
   link and the in-app purchase names for price or trial words.

## 3. Read the result correctly

- **Length is a hard stop.** The console will not save a field over its
  limit. Show the overrun and let the user choose what to cut. Do not hand
  back trimmed text as if it were ready.
- **Keyword field (App Store).** It is a comma-separated list, not prose.
  No space after commas. The name, subtitle and keyword field are searched
  together, and words combine across them, so a word that already appears in
  the name or subtitle is wasted in the keyword field. Repeats, singular and
  plural of the same word, the app's own name and filler words ("app", a
  category name) waste room too.
- **Keyword field counting.** App Store Connect counts the keyword field in
  characters. Apple's help page says 100 bytes. If a save is refused on a
  non-Latin field, shorten it to 100 bytes.
- **Subtitle repeating the name** spends characters on words that are
  already indexed.
- **Description.** On the App Store it is not used for search ranking, so
  write it for the reader. On Google Play it is the main search text, and
  repeating a keyword over and over is a policy problem.
- **Wording findings** (price, ranking claims, other platforms, other
  brands, "beta", "for kids", a year in the name) are risks, not verdicts.
  Give the rule and the matched text. The `rejection-check` skill in this
  plugin covers the full pre-submission review.

Different stores have different rules. Do not cite an App Store guideline
number on a Google Play listing.

## 4. With Storelift connected (adds measured keyword data)

If the Storelift MCP tools are available (try `whoami` or `list_apps`):

1. `list_apps` to get the app id.
2. `validate_listing` with the app id, the locale, the country and the draft
   fields. It runs the same limits and waste checks, adds a language and
   script check for the locale, a data-based check on whether a brand is
   taking up name characters few people search for, and lists the app's
   tracked keywords that the draft leaves out.
3. `get_keywords` for the same country if the user wants to know which
   tracked terms the app already ranks for before cutting words.

Keyword ranks come in three states. `rank: <number>` is a position.
`rank: null` with `measured: true` means the app was not in the results.
`measured: false` means the search could not be read, so nothing is known.
Never report the last two as the same thing, and never as zero.

Never estimate search popularity or difficulty yourself. If there is no
measurement for a word, say so.

If the tools are not available, finish the check and say in one
line that keyword coverage needs the Storelift connection (MCP is on paid
Storelift plans; the Free plan does not include it).

## 5. Report

1. A table: field, characters, limit, characters left.
2. Findings grouped by severity (high, medium, low), each with the field,
   the matched text and the rule or reason.
3. Fields you were not given, listed as "not checked". A missing field is
   not a passing field.
4. If the user asks for fixes, propose them as a separate suggestion, field
   by field, with the new character count. Keep the user's meaning.
