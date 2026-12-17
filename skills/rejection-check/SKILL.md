---
name: rejection-check
description: Pre-submission App Store review risk check. Walks through the patterns that most often send an iOS app back - 2.1 app completeness (in-app purchases not loading, crashes, information requests), 3.1.2 subscriptions (paywall price display, Terms of Use, subscription groups), 2.3 metadata and screenshots, 4.3(a) spam, 5.1.1 permission screens - and checks the listing text for flagged wording. Use when the user says "submit", "ready for review", "will this get rejected", "App Review", "rejection", pastes a rejection message, or asks what to check before sending a build to Apple.
---

# Rejection check before submitting

Go through the app the way a reviewer does: clean install on an iPad, first
launch, first task, the purchase screen, then the store page. Most
rejections come from a short list of patterns, and most of them can be
checked before the build is sent.

Every finding is a **risk with a reason**, not a verdict. Apple's reviewers
decide. Do not promise approval.

The full checklist, with what to look for and how to check it, is in
[reference/review-risks.md](reference/review-risks.md). Read it before you
start.

## 1. Establish what you are checking

Ask, or read from the project:

- Platform and build: new app or update, version number.
- Does the app sell in-app purchases or auto-renewable subscriptions? Is
  there a trial or introductory offer?
- Which permissions it asks for (camera, location, tracking, notifications
  and so on), and whether it uses App Tracking Transparency.
- Whether the app needs a sign-in, and whether a demo account is in the
  App Review notes.
- Is this a response to a rejection? If so, ask for the full message text
  and any screenshots Apple attached. Read those first: the guideline
  number in the summary often hides the real reason, and the attached
  screenshot usually shows the exact screen.

## 2. Check what can be checked from here

Work through each section of the checklist that applies. For each item,
check it in the code, the project settings or the text the user gives, and
mark it:

- **OK** - checked, nothing found
- **RISK** - checked, matches a known pattern; give the guideline number,
  where it is, and the smallest fix
- **CHECK BY HAND** - cannot be verified from here (for example a purchase
  on a real device); say exactly what to do and what to look for
- **N/A** - does not apply to this app, with the reason

Code checks you can do directly when the project is open:

- Search for the purchase flow: what happens when the user taps the buy
  button before product prices have loaded, and when the product list
  comes back empty.
- Search for the rating request call and see where it can fire.
- Search for tracking permission and consent dialogs and see in which
  session they first appear.
- Read the paywall layout for the billed amount, the trial line, the
  Terms of Use and Privacy Policy links.
- Read every permission explanation screen for "Allow" buttons and
  "Not now" or "Skip" options.

## 3. Listing text

Run the store text through the offline checker that ships with this plugin:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/listing-audit/scripts/check_listing.py" /path/to/listing.json
```

If the variable was not substituted, the script is at
`skills/listing-audit/scripts/check_listing.py` inside this plugin. The
input shape is in the `listing-audit` skill. Pass `"subscription": true` and
the in-app purchase display names in `"iaps"` when they apply: the checker
then also looks for a missing Terms of Use link (3.1.2) and price or trial
words in purchase names (2.3.2).

Remember text the checker cannot see: screenshot captions, promoted
in-app purchase images, In-App Event text and the App Review notes for each
in-app purchase.

## 4. With Storelift connected

If the Storelift MCP tools are available (try `whoami`):

1. `list_apps` for the app id.
2. `validate_listing` with the draft fields, the locale, and
   `inAppPurchases` (one display name per line). It runs the store text
   rules with their guideline numbers.
3. `get_store_page` to read the live listing: promotional text, featured
   in-app purchases, in-app events and the supported languages.
4. `get_storefront_audit` to see storefronts that show fallback text or
   fallback screenshots.
5. `get_screenshot_text` to read the caption text on the first screenshots
   and check it for price words ("free", "trial", amounts). A new read uses
   one AI writing credit from the user's monthly allowance: say so and ask
   before calling it.

Write tools in Storelift (listing updates, replies) only preview a change.
Nothing is applied until the user approves the preview in their own words.
This skill does not need any write tool.

## 5. Report

1. One line: how many RISK items, how many CHECK BY HAND.
2. RISK items first, highest impact first, each with guideline number,
   where, why it matters, the smallest fix.
3. CHECK BY HAND items as a numbered list the user can follow on a device.
4. OK and N/A items in a short list at the end, so it is clear what was
   checked.

If the user is answering a rejection, add a short draft reply for App
Store Connect that states what was changed and where the reviewer can see
it. Keep it factual, no promises, no argument.
