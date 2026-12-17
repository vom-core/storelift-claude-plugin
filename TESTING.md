# Testing log

Local tests of plugin version 0.1.0, run on 2026-12-17 with Claude Code
2.1.351 on macOS. Nothing was pushed or published.

## 1. Manifest and marketplace validation

```bash
claude plugin validate .
claude plugin validate --strict .
```

Both exit 0 with `✔ Validation passed`. The validator reads the marketplace
manifest and the plugin, and lists what the plugin provides:

```
mcpServers: storelift http https://storelift.net/mcp
skills: storelift:listing-audit
skills: storelift:rejection-check
skills: storelift:weekly-aso
Hosts: storelift.net
✔ These checks found nothing to report
```

## 2. Install from the local marketplace

Run with a throwaway `HOME` and `CLAUDE_CONFIG_DIR`, so the tester's own
Claude settings were not touched (checked by comparing checksums of the
real settings files before and after). The throwaway directory was deleted
afterwards.

```bash
claude plugin marketplace add <path-to-this-folder>
# ✔ Successfully added marketplace: storelift (declared in user settings)
claude plugin install storelift@storelift
# ✔ Successfully installed plugin: storelift@storelift (scope: user)
claude plugin details storelift
# Storelift (storelift) 0.1.0
# Skills (3)  listing-audit, rejection-check, weekly-aso
# MCP servers (1)  storelift
# Always-on: ~422 tok added to every session
```

## 3. Remote MCP endpoint

An unauthenticated `initialize` request to `https://storelift.net/mcp`
returns `401` with
`WWW-Authenticate: Bearer resource_metadata="https://storelift.net/.well-known/oauth-protected-resource/mcp"`,
and the metadata document names `https://storelift.net` as the
authorization server. That is the response Claude Code uses to start the
OAuth sign-in from `/mcp`. The sign-in itself needs a browser and a
Storelift account and was not run here.

## 4. Skills trigger and work without the Storelift connection

Each skill was tested in a headless session that loaded the plugin with
`--plugin-dir`, no MCP servers (`--strict-mcp-config`), no user settings
(`--setting-sources ""`) and no saved session. The prompts did not name
the skills.

| Test | Prompt (short) | Skill invoked | Result |
|---|---|---|---|
| listing-audit | "Check my App Store listing before I paste it into App Store Connect" + name, subtitle, keyword field, subscription | `storelift:listing-audit` | Wrote the listing JSON, ran `check_listing.py`, reported a character table, 6 high findings (Free, Best, Android, another brand in subtitle and keywords, no Terms of Use with subscriptions) and the keyword field waste, listed unchecked fields, said keyword coverage needs the connection. 6 turns, 25 s |
| rejection-check | "I'm about to submit version 1.2 … What could get it rejected?" + a small SwiftUI file with a paywall and a camera intro screen | `storelift:rejection-check` | Read the code and the bundled checklist. Found trial larger than the billed amount and a trial on the button (3.1.2(c)), a buy button that fails silently before products load (2.1(b)), no Terms, Privacy or Restore, a hard-coded price, an "Allow" / "Not now" pre-permission screen (5.1.1(iv)). Gave a check-by-hand list. 5 turns, 15 s |
| weekly-aso | "Weekly ASO review for my sleep sounds app … I have no Storelift account" + rank notes, a subtitle change, reviews, keyword field | `storelift:weekly-aso` | Looked for last week's file, labelled every number as coming from the user's notes, did not estimate popularity, treated a 5-day-old subtitle change as still settling, gave three tasks (fix the timer bug from the 1-star reviews, reclaim wasted keyword room, re-read ranks next week), each with why, trade-off and what to check next week. 4 turns, 38 s |

## 5. Offline checker

`skills/listing-audit/scripts/check_listing.py` was also run directly on
three inputs:

- an App Store listing with price, rank, platform and brand wording, a
  Terms-less description with subscriptions and a trial in a purchase name
  (7 high, 8 low findings),
- a Google Play title in capitals with an emoji and `!!!` (all three
  flagged, plus an iPhone mention in the short description),
- a Japanese keyword field (characters and UTF-8 bytes reported
  separately; `無料` flagged as a price word).

## Not tested

- OAuth sign-in and live tool calls through the plugin's own MCP entry
  (needs a browser sign-in on a Storelift account with MCP access).
- claude.ai and Cowork. The skills use only the `name` and `description`
  frontmatter keys so they stay portable, but the plugin was only loaded
  in Claude Code.
- `claude plugin eval`: there is no eval suite yet.
