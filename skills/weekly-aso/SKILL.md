---
name: weekly-aso
description: Weekly App Store Optimization review for one app - what moved in keyword ranks this week, what changed on the listing, which rivals moved above, what new reviews say - ending in exactly three tasks for this week, each with the evidence behind it and how to check it next week. Use when the user asks for a "weekly ASO review", "what should I do this week for my app", "why did my rank drop", "rank changes", "ASO check-in", or starts a regular review of an app's store performance.
---

# Weekly ASO review

One app, one storefront at a time, about fifteen minutes. The output is
three tasks for this week, not a report of everything. Each task rests on
something measured or something the user showed you.

## 1. Scope

Agree on:

- the app, the platform (App Store or Google Play) and the storefront
  (country), or the two or three storefronts that matter most;
- what the user cares about this month: downloads, rank on specific terms,
  or revenue;
- what was changed in the last two weeks (new version, name, subtitle,
  keyword field, screenshots, price, an event). A rank move right after a
  listing change needs a few days to settle before it means anything.

If a file from last week's review exists (see step 5), read it first and
check whether last week's three tasks were done and what happened.

## 2. Read the week (with Storelift connected)

If the Storelift MCP tools are available (try `whoami`), read in this order.
All of these are read-only.

1. `list_apps` → app id.
2. `get_today` (pass the user's time zone as `tz`) for the short version:
   rank and category moves, new reviews, new entrants above the app.
3. `get_keywords` for the storefront, then `get_history` for the same
   storefront to compare this week with last week.
4. `get_listing_timeline` to line up rank moves with listing changes
   (new version, screenshots, events, keyword field edits).
5. `get_rivals` for apps ranking above on the tracked terms. Leave out
   rivals marked `relevant: false`: they outrank the app only on terms
   unrelated to what it does.
6. `get_reviews` and `get_review_stats` for the review side: new reviews,
   share of 1-2 star reviews, and whether a drop lines up with a version.
   `summarize_reviews` groups themes but may use one Review AI credit:
   ask before calling it.
7. `get_weekly_plan` for the storefront. Its tasks already pass strict
   checks and carry their own evidence. It is often empty on purpose,
   for example while a recent listing change is settling.

Optional, when relevant: `get_chart_movers` (category chart moves),
`get_store_page` (listing extras and detected changes), `get_change_impact`
(before and after a change day, needs revenue access).

## 3. Read the data honestly

- Ranks come in three states. `rank: <number>` is a position.
  `rank: null` with `measured: true` means the app was not in the results.
  `measured: false` means that search could not be read: nothing is known
  for that day. Count the three separately and never draw an unmeasured day
  as a drop to zero.
- A rank is for one storefront and one platform. Do not merge countries.
- History starts when tracking starts. A term added this week has no last
  week.
- Small moves on low positions (for example 140 to 155) are noise unless
  they continue for several days.
- An app that ranks far down on a term already in its name or subtitle has
  an authority problem (installs, ratings), not a keyword problem. More
  keywords will not fix it.
- Never estimate search popularity, difficulty or downloads yourself. If
  something was not measured, say so.

## 4. Without the Storelift connection

The review still works on what the user can give you:

- rank observations they made (search the term on a device in that
  storefront and note the position, or an export from any tool they use),
- their listing text (run the `listing-audit` skill for limits and waste),
- recent reviews pasted from App Store Connect or Play Console,
- what they changed and when.

Mark every number with where it came from ("from your note", "from your
export"). Do not fill gaps with estimates. Say in one line that automatic
rank history, rivals and the weekly plan need the Storelift connection (MCP
is on paid Storelift plans; the Free plan does not include it).

## 5. Output: three tasks

Pick exactly three. Prefer, in this order:

1. Something broken or risky (a review complaint about a bug in the current
   version, a listing error, a storefront showing fallback text).
2. A change with measured evidence (a term where the app sits just outside
   the top results and rivals above carry it in their name; wasted room in
   the keyword field; a low-rated version to answer in reviews).
3. A test for a question the data raised, with a date to read the result.

For each task write:

- **Task:** one sentence, a concrete action ("Move 'sleep sounds' from the
  keyword field into the subtitle in en-US").
- **Why:** the measured facts behind it, with numbers and their dates.
- **Trade-off:** what it may cost (for example a word that ranks today
  leaves the subtitle).
- **Check next week:** which number to read and what would count as a
  result.

Note that name, subtitle, keyword field and description on the App Store
change only with a new version; promotional text can change any time.

If fewer than three tasks are supported by evidence, say so and give fewer.
Do not invent a third.

At the end, offer to save the review as a Markdown file in the project (for
example `aso-weekly/<date>-<app>.md`) so next week's review can start from
it. Write the file only if the user agrees.

Do not change the listing, reply to reviews or change ad bids from this
skill. Storelift's write tools only preview a change, and a change is
applied only after the user approves that preview in their own words.
