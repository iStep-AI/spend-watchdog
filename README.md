<p align="center">
  <a href="https://github.com/iStep-AI/spend-watchdog/actions/workflows/test.yml"><img src="https://github.com/iStep-AI/spend-watchdog/actions/workflows/test.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/Claude-skill-C6FF3D?labelColor=07080B" alt="Claude skill">
  <img src="https://img.shields.io/badge/OpenClaw-ClawHub-C6FF3D?labelColor=07080B" alt="OpenClaw ClawHub">
  <img src="https://img.shields.io/badge/license-MIT-C6FF3D?labelColor=07080B" alt="MIT license">
</p>

# iStep Spend Watchdog

Find where your AI coding agent wastes money. It reads your session logs and writes a short daily report: tokens and estimated cost by model and day, plus the top waste findings, each with **what to change**.

<p align="center">
  <img src="assets/demo.png" alt="Spend Watchdog report built from synthetic logs" width="70%">
</p>

*The image above is made from invented demo logs. Your own report stays on your machine.*

People burn money in the same few ways: an agent re-runs the same failing command, the prompt cache gets rebuilt every turn, a premium model does `ls` and `grep`, one session drifts to 300 turns. Spend Watchdog finds those and puts a dollar figure next to each.

## What it finds

| Finding | What it means | Typical fix |
|---|---|---|
| Loop | Same tool, same input, 3+ times in a session (or one file edited back and forth) | Keep the result; add a limit; re-plan |
| Retried a known error | An identical call re-run right after it failed | "Diagnose before re-running; stop after 2 tries" |
| Cache rebuilt every turn | Big cache writes, almost no cache reads, turn after turn | Keep the start of the prompt stable |
| Big model on small work | Premium-model turns with tiny output that only read or search | Send lookups to a cheaper subagent |
| Runaway session | A session far above your normal cost or turn count | Split the job; set a budget |
| Bloated context | Context per turn growing 3x past 150k tokens | Compact earlier; use subagents for big reads |

## Install

**Claude Code**

```
/plugin marketplace add iStep-AI/spend-watchdog
/plugin install spend-watchdog@istep-spend-watchdog
```

**Claude.ai** (code execution on)
1. Download `spend-watchdog.zip` from the [latest release](https://github.com/iStep-AI/spend-watchdog/releases/latest).
2. Go to **Settings → Capabilities → Skills → Upload skill** and pick the zip.

Claude.ai cannot see the logs on your computer. Run the script locally, then upload the report, or use Claude Code.

**OpenClaw** (from [ClawHub](https://clawhub.ai))

```
clawhub install @istep/spend-watchdog
```

**Any agent that reads skills** ([skills.sh](https://skills.sh))

```
npx skills add iStep-AI/spend-watchdog
```

Then ask: *"Why is my Claude Code bill so high this week?"* or *"Audit my AI spend for the last 30 days."*

**Without an agent** (needs only Python 3.9+, no packages):

```
python3 skills/spend-watchdog/scripts/spend_watchdog.py --days 7 --out report.md
```

## Examples

```
# last 7 days, auto-detects ~/.claude/projects and ~/.codex/sessions
python3 skills/spend-watchdog/scripts/spend_watchdog.py

# this month, Markdown + JSON + a standalone HTML page
python3 skills/spend-watchdog/scripts/spend_watchdog.py --since 2026-12-01 --out report.md --json report.json --html report.html

# a custom agent: export one JSON line per turn, then point at the file
python3 skills/spend-watchdog/scripts/spend_watchdog.py --path ./my-agent-export.jsonl

# your own prices (new model, negotiated rate)
python3 skills/spend-watchdog/scripts/spend_watchdog.py --prices my-prices.json

# fail a nightly job when flagged waste passes $20
python3 skills/spend-watchdog/scripts/spend_watchdog.py --days 1 --fail-over 20
```

Every detector threshold has a flag (`--help`): `--loop-min`, `--retry-min`, `--cache-run-min`, `--small-work-min-turns`, `--runaway-factor`, `--bloat-min-ctx`, `--min-waste`.

## Inputs

1. **Claude Code**: `~/.claude/projects/*/*.jsonl`, including subagent transcripts.
2. **Codex CLI**: `~/.codex/sessions/**/*.jsonl`. Uses the `token_count` events; cached input is priced at the cache-read rate.
3. **Generic JSONL**: one line per model turn. Any agent framework can export this:

```json
{"timestamp":"2026-12-20T10:00:00Z","model":"gpt-4o","input_tokens":2000,"output_tokens":500,
 "session":"run-17","project":"billing-bot","tool":"search","tool_input":{"q":"..."},"is_error":true}
```

`timestamp`, `model` and `input_tokens`/`output_tokens` are required. Optional: `session`, `project`, `cache_read_tokens`, `cache_write_tokens`, `tool`, `tool_input` (hashed on read and never stored; without it the loop and retry detectors skip the call), `is_error`. `input_tokens` means non-cached input.

Lines the parser does not understand are skipped, never fatal.

## How it works

1. Reads the logs line by line and keeps only numbers: tokens, model, time, tool name, and a short hash of each tool input.
2. Prices every turn from `skills/spend-watchdog/references/pricing.json` (per-million-token input, output, cache write and cache read; models matched by longest name prefix).
3. Runs six detectors per session and estimates the dollars wasted by each: repeated turns, rebuilt cache, tokens above a healthy context size, and the price gap to a small model.
4. Writes the top findings first, then tables by model, day and project.

## Privacy

- Runs fully offline. No network calls, no telemetry, no API key.
- Prompts, replies and file contents are never stored or printed. The report contains only tool names, counts, times, shortened session ids and project folder names.
- Tool inputs and file paths become hashes during parsing, so even the JSON output cannot leak them.
- Review the report before sharing it: project folder names are shown.

## Limits

- **Dollar figures are estimates.** Prices are list prices as of the date in `pricing.json` (Anthropic and OpenAI rechecked 2026-12-27; Google and DeepSeek not rechecked, see its `checked` field); they change often. Check your provider's pricing page and override with `--prices`. A subscription plan (Claude Max, ChatGPT Plus) does not bill per token, so read the figures as "what this would cost at API prices".
- Unknown models are counted in tokens and shown as "unknown price" until you add them with `--prices`.
- Findings overlap (a loop can also be bloat). Treat the total as an upper bound, not a savings promise.
- Waste is estimated from turn cost, not from your invoice. Cache write is priced at the 5-minute rate unless the log shows 1-hour writes.
- Codex logs report no tool errors in a standard shape, so retry detection is best-effort there.
- Windows: should work (standard library only) but is untested.

## Tests

```
python3 -m unittest discover tests
```

Offline, synthetic fixtures only (CI runs the same command): a true positive and a must-not-flag case for each detector, garbage-line robustness, pricing math, and a check that no prompt text reaches the report.

MIT licensed. See [CHANGELOG](CHANGELOG.md) and [SECURITY](SECURITY.md). **Built by [iStep](https://istep.dev).**

Want iStep to set this up for your team? https://istep.dev/book?ref=istep-spend-watchdog
