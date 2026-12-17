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
a preview first and apply nothing until you approve that preview.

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
