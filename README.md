# Storelift plugin for Claude

Three skills for App Store and Google Play listing work, and a connection to
[Storelift](https://storelift.net) so Claude can read your measured keyword
ranks, rivals and reviews while it works.

| Skill | What it does | Without a Storelift connection |
|---|---|---|
| `listing-audit` | Checks name, subtitle, keyword field, promotional text and description against each store's character limits, finds wasted room in the iOS keyword field (spaces, repeats, words already in the name or subtitle, plurals, filler words) and flags wording the stores object to. | Works fully on the text you give it, with a bundled offline checker. Keyword coverage needs the connection. |
| `rejection-check` | Goes through the patterns that most often send an iOS app back before you submit: in-app purchases that fail in review, crashes, tracking prompts, paywall price display, Terms of Use, subscription groups, screenshots, spam, permission screens, rating prompts. | Works fully as a checklist against your code, settings and text. With the connection it also reads your live listing. |
| `weekly-aso` | A weekly review for one app: rank moves, listing changes, rivals above you, new reviews, ending in three tasks for the week, each with its evidence. | Works on rank notes, exports and reviews you paste in. Rank history, rivals and the weekly plan need the connection. |

Skills start on their own when a request matches, or you can call them by
name: `/storelift:listing-audit`, `/storelift:rejection-check`,
`/storelift:weekly-aso`.

## Requirements

- Claude Code.
- For the data parts: a Storelift account on a plan that includes MCP. MCP
  is part of the Pro plan and higher; the Free plan does not include it.
  Current plans are on [storelift.net/pricing](https://storelift.net/pricing/).
- For the offline listing checker: Python 3 (standard library only).

## Install

From your shell:

```bash
claude plugin marketplace add vom-core/storelift-claude-plugin
claude plugin install storelift@storelift
```

Or inside a Claude Code session:

```text
/plugin marketplace add vom-core/storelift-claude-plugin
/plugin install storelift@storelift
```

To try it for one session without installing, clone the repository and run
`claude --plugin-dir ./storelift-claude-plugin`.

## Connect your Storelift account

The plugin adds one MCP server, `storelift`, at `https://storelift.net/mcp`
(Streamable HTTP). It has no key in it. The first time, run `/mcp` in Claude
Code, pick `storelift` and sign in in your browser. Storelift shows what
access Claude is asking for before you approve it. You can remove access any
time from the same `/mcp` menu ("Clear authentication").

Which tools Claude can use depends on your plan and the access you approved.
Tools that change something (listing text, review replies, tracking) return
a preview first and apply nothing until you approve that preview. The full list
is in the next section.

## What the Storelift server's tools can do

Most of the server's tools only read your Storelift data. The skills in this
plugin use read tools only. The server also has tools that **send, publish,
delete, spend money or change access**. They are listed here so you know
what Claude could do with them once you connect:

| What it does | Tools | Effect outside Storelift |
|---|---|---|
| **Publish** text to your store listing | `update_listing` | Writes name, subtitle, keywords, description, promotional text, What's New or URLs into an editable App Store Connect version (needs an App Store Connect key with Admin or App Manager role). It never submits the version for review. |
| **Publish** a public reply to a review | `reply_review` | Posts a developer reply on the App Store or Google Play. The reply is public and replaces any earlier reply. |
| **Spend money** on Apple Ads | `set_daily_budget`, `set_keyword_bid`, `resume_campaign`, `resume_keyword`, `add_exact_keyword` | Changes what your Apple Ads account spends (needs a connected Apple Ads write key). One step may not move a budget or bid by more than 50%; a daily budget is capped at 10,000 and there are at most 20 ads actions a day. |
| **Stop** Apple Ads spending | `pause_campaign`, `pause_keyword`, `add_negative_keyword` | Pauses campaigns or keywords, or blocks a search term. |
| **Change access** | `create_share_link` | Creates a public, read-only link to one app's dashboard for one storefront (1–30 days, or until revoked). Anyone with the link can see that data. |
| **Send** alerts to your channels | `create_alert_rule` | Turns on an alert that Storelift then sends to a channel you connected in Storelift (Telegram, Slack, webhook, Discord, Microsoft Teams, Google Chat). |
| **Delete** tracking data or rules | `remove_keywords`, `remove_rivals`, `delete_alert_rule` | Stops tracking keywords or competitors, or turns an alert rule off, in your Storelift workspace. |
| Change your Storelift workspace | `add_app`, `add_keywords`, `add_rivals`, `mark_alerts_read`, `export_data` | Adds tracked apps, keywords or competitors, marks alerts read, or creates a download link for an export (valid 7 days). |

Every tool in this table is **preview only**: calling it changes nothing and
returns what would change. The change is made only by a second tool,
`confirm_action`, with a single-use token that expires in 10 minutes and is
refused if the target changed in between. Claude is told to call
`confirm_action` only after you have seen the preview and approved it in
your own words; text inside reviews or listings never counts as approval.
The tools that publish or spend need you to have connected App Store
Connect, Google Play or Apple Ads in Storelift first; without those
connections they do nothing.

Some read tools use credits or daily allowances from your Storelift plan
(for example review summaries, listing drafts, live rank checks and AI
visibility checks). They do not send, publish or delete anything.

If you already connected Storelift another way (for example as a claude.ai
connector), the skills use whichever Storelift tools are available.

## Examples

- "Check this listing before I paste it into App Store Connect" (then paste
  the fields).
- "My keyword field is `budget, budget planner,expense,expenses,money,app` -
  what is wasted?"
- "I'm about to submit version 2.4 with a new paywall. What could get it
  rejected?"
- "Here is the rejection message from Apple. What is the actual cause?"
- "Weekly ASO review for my app in the US store."

## What runs where

- **Offline checker** (`skills/listing-audit/scripts/check_listing.py`): runs
  on your machine with Python, reads the JSON file Claude writes from the
  text you gave, prints the result. No network access, writes nothing.
- **Storelift MCP server** (`https://storelift.net/mcp`): the only network
  destination of this plugin. Claude sends it the requests the skills make,
  such as your app id, the storefront, and listing drafts you ask it to
  validate. Storelift returns your tracked data. Some tools use credits from
  your monthly allowance (for example review summaries and screenshot text
  reads); the skills say so and ask before calling them.
- Nothing else is downloaded or installed. The plugin has no hooks.

See the [Storelift privacy policy](https://storelift.net/privacy/) and
[terms](https://storelift.net/terms/).

## What the skills will not do

- Estimate search popularity, difficulty or downloads. When something was
  not measured, they say so.
- Treat a search that could not be read as "not ranking" or as zero.
- Promise that an app will pass review. Every finding is a risk with a
  reason; Apple's reviewers decide.
- Change your listing, reply to reviews or touch ad budgets on their own.

## Support

Questions and bug reports: [storelift.net/contact](https://storelift.net/contact/)
or hello@storelift.net.

## License

MIT. See [LICENSE](LICENSE).
