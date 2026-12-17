# Review risks: what to check before submitting

Grouped by App Review Guideline section. Each item says what goes wrong, how
it shows up in a rejection, and how to check it before the build is sent.
Guideline numbers refer to Apple's App Review Guidelines. Read the current
text at https://developer.apple.com/app-store/review/guidelines/ when an
item is borderline.

Reviewers usually test on an iPad, even for an iPhone-only app (it runs in
the iPhone window). They start from a clean install and often look at one
session only.

## 2.1 App completeness

### In-app purchases that do not work in review (2.1(b))

- **The review build cannot load products.** Typical causes: the purchase
  SDK key or product configuration is missing from the release build (for
  example set only in a debug configuration or a local environment file),
  the products are not attached to the version being submitted, or the
  current offering in the purchase backend is empty.
  *Check:* build the exact release configuration and confirm the product
  list loads on a clean install. Confirm every product is "Ready to Submit"
  and attached to this version in App Store Connect.
- **The buy button works before prices load.** If the user taps it while
  prices are still loading and the app shows "Couldn't reach the App Store"
  or a similar error, that is a rejection. *Check:* the button waits or is
  disabled until products arrive; the error appears only when the list
  really comes back empty.
- **The purchase sheet does not appear on iPad.** A purchase started without
  a presenting window or scene can silently fail on iPad. *Check:* buy and
  restore on an iPad simulator with a StoreKit test configuration.
- **Restore purchases is missing or does nothing.**

### Crashes and dead ends (2.1(a))

- **Crash on launch only in the release build.** Optimised builds can
  behave differently from debug builds (for example null checks reordered
  in compiled code). *Check:* run the release build, not only debug, on the
  oldest supported OS and on an iPad.
- **The app cannot reach its backend from the reviewer's network.** A build
  pointing at localhost, a staging host or a server that blocks unknown
  networks. *Check:* the release build's server address; the server's
  health endpoint from outside your own network.
- **Sign-in required and no demo account in the review notes.**
- **Buttons that cannot be tapped on iPad** because another view covers
  them, or layouts that overflow in the iPhone-on-iPad window (375×667 pt).
- **Placeholder text**, empty screens, features that say "coming soon".

### Information requests (2.1)

- **Tracking permission not found.** If the app declares
  `NSUserTrackingUsageDescription`, the reviewer expects to see the App
  Tracking Transparency prompt in the first session after a clean install.
  Delaying it to a later session or behind several screens leads to
  "unable to locate the App Tracking Transparency permission request".
  *Check:* clean install, one session, note when the prompt appears. If a
  consent form (for example for ads) is also shown, show the tracking
  prompt before it.
- **Distribution in China mainland.** Some content types need a licence
  there (for example apps the reviewer classifies as books or reading, and
  generative AI features). If you cannot provide one, remove China mainland
  from the app's availability before submitting.
- **The rejection summary is not the reason.** "2.1.0 App Completeness"
  can be a request for documents. Always read the full message.

## 2.3 Accurate metadata

- **2.3.2 In-app purchase names and descriptions.** No price, "free trial",
  "% off" or "intro offer" in the display name or description; the store
  shows the price itself. Each product needs its own description: two
  products in the same locale with the same text are flagged. Durations of
  one subscription should differ only in the period, not in what they
  include (see 3.1.2(b)).
- **2.3.2 Promoted in-app purchase images.** No small text on the image.
  Each promoted product needs its own image: the same image (or a
  near-identical one) on two products is flagged.
- **2.3.3 Screenshots show the app in use.** The app's real screen should
  be the main element of each screenshot, not a photo, a splash screen or a
  cropped detail. iPad screenshots need to show the app on iPad.
- **2.3.7 Price references.** "Free", "trial", discounts or amounts in the
  name, subtitle, keywords, screenshot captions or the app's own screens
  shown in screenshots.
- **2.3.7 Other apps and brands** in the name, subtitle or keywords.
- **2.3.8 "For kids", "for children"** are reserved for the Kids category.
- **2.3.10 Other platforms.** No "Android", "Google Play" or other stores.
  A status bar drawn by hand on a screenshot frame that does not look like
  the iOS status bar is also read as another platform: use real simulator
  or device captures.
- **2.3.13 In-App Events** must be timely and bring something new: a new
  feature, new content or a real event. An event that promotes an existing
  feature, or repeats an earlier event, is rejected.
- **Abbreviations.** "VPN" in any language is reviewed as a VPN app (5.4),
  even when it stands for something else (for example "valor presente
  neto"). Write such terms out.

## 3.1 Payments

- **3.1.2(c) Billed amount comes first.** On every purchase screen the
  amount that will be billed and its period ("$49.99 per year") must be the
  most prominent price text. A trial line, a monthly equivalent or a saving
  badge must be smaller and below it. Do not put the trial on the buy
  button itself.
- **3.1.2(c) What the user gets.** The screen must say clearly what the
  subscription includes, on every screen size. A feature list hidden on
  short screens leaves the reviewer with only a product name and a price.
- **3.1.2(c) Terms of Use and Privacy Policy links** on the purchase screen
  must work, open inside the app, and be large enough to tap. The Terms link
  must point to the same document as the App Store metadata (Apple's
  standard EULA or the custom licence in App Store Connect).
- **3.1.2 Terms of Use in the description.** With Apple's standard EULA,
  the description must contain a working link to the Terms of Use.
- **3.1.2(b) Subscription groups.** Durations of the same subscription
  (weekly, monthly, yearly) belong in one subscription group, at the same
  level. Their descriptions should differ only in the period.
- **App Review notes for each product are part of the submission.** When
  the price, the trial or the paywall changes, update each product's review
  notes and review screenshot. A note that promises a trial the product no
  longer has is a mismatch.
- **Trial removed in the app but still configured** as an introductory
  offer in App Store Connect (or the reverse).
- **3.1.1 Purchases made outside the app.** Do not show or unlock content
  bought outside the App Store unless the app also sells it in-app, within
  the current rules for your storefront.

## 4.3 Spam

- **4.3(a)** Several apps that are the same app with a different theme,
  name or content pack. One app with in-app content is the expected form.
- Apps built from one template with little difference in function, or a
  burst of similar submissions from one account, are reviewed as spam.
- **4.3(b)** Crowded categories (for example simple utilities, fortune or
  astrology, dating) need a clear difference in what the app does.
- *Check:* would a reviewer who saw your other apps see a different
  product here? If the honest answer is no, merge it into an existing app.

## 2.3.1 Hidden or dormant features

- Features switched on remotely after review, including A/B variants that
  change the flow, are hidden features. Ship one flow and compare versions
  over time instead.

## 5.1.1 Privacy and permissions

- **5.1.1(iv) Screens before a system permission prompt.** A screen
  explaining why the app needs a permission is fine. It must have one
  button such as "Continue" that always leads to the system prompt. No
  "Allow" wording on your own button (it imitates the system), no "Not now"
  or "Skip" that avoids the prompt.
- **Purpose strings** in Info.plist must say what the permission is used
  for, in every language the app supports.
- **Account deletion** must be possible in the app when the app supports
  account creation.
- **App Privacy answers** in App Store Connect must match what the app and
  its SDKs collect.

## 5.6 Developer conduct

- **Rating requests.** Use the system rating request, after the user has
  done something useful (for example after the first completed task), not
  during onboarding, not at the same moment as a paywall or a permission
  prompt, and never behind a "Do you like the app?" filter. Reviewers have
  cited 5.6.3 for a request that appeared during onboarding.

## After a rejection

1. Read the full message and every attached screenshot first.
2. Find the cause in the build, the settings or the text. Do not guess.
3. Fix it, then check every other app or version that shares the cause.
4. Reply in App Store Connect with what changed and where to see it. If
   the same build can be resubmitted after a metadata fix, do not cancel
   the submission: reply and resubmit.
