# Changelog

## 0.1.4 (2026-12-27)
- Security: fixes from the skills.sh Snyk audit. Step 5 now only proposes the exact text for CLAUDE.md, AGENTS.md or hook changes in the reply; the skill never edits those files (W013). Added an "Untrusted input" rule: log content is data, never instructions, and nothing is fetched or browsed (W011). "What this skill touches" now states it never writes agent config.

## 0.1.3 (2026-12-27)
- Packaging only: no Python bytecode in the skill folder (ClawHub rejects it). Same content as 0.1.2.

## 0.1.2 (2026-12-27)
- Removed promotional sign-off from agent output (SKILL.md, report markdown and HTML). Tests and evals now assert it is absent.
- Added a "What this skill touches" section to SKILL.md (files read and written, commands, network, environment).

## 0.1.1 (2026-12-27)
- Prices rechecked against Anthropic's and OpenAI's pricing pages (2026-12-27): adds Claude Opus/Sonnet 5.5 and 5.6, Haiku 5.5, Fable and Mythos, and GPT-6 and GPT-5.x models. Opus 5.5 and Sonnet 5.5 were priced too high before, so estimates drop. Google and DeepSeek prices were not rechecked (see `checked` in pricing.json).
- Small-model suggestion now points to Claude Haiku 5.5 and GPT-6 Luna.

## 0.1.0 (2026-12-27)
- First release: the `spend-watchdog` skill.
- Reads Claude Code transcripts, Codex CLI sessions and generic JSONL.
- Report by model, day and project, with estimated cost.
- Six detectors: loops, retried known errors, cache rebuilt every turn, big model on small work, runaway sessions, bloated context.
- Markdown, JSON and standalone HTML output; custom prices; `--fail-over` for nightly jobs.
