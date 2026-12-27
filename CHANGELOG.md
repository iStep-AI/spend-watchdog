# Changelog

## 0.1.0 (2026-12-27)
- First release: the `spend-watchdog` skill.
- Reads Claude Code transcripts, Codex CLI sessions and generic JSONL.
- Report by model, day and project, with estimated cost.
- Six detectors: loops, retried known errors, cache rebuilt every turn, big model on small work, runaway sessions, bloated context.
- Markdown, JSON and standalone HTML output; custom prices; `--fail-over` for nightly jobs.
