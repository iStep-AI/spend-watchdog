---
type: llm
---

PASS if the response runs the analysis with the user's folder (`--path ./agent-logs` or equivalent), then names each loop or retry finding with the tool name, how many times it repeated, and an estimated cost, followed by a fix such as "diagnose before re-running" or "stop after 2 failed attempts".
FAIL if it ignores the folder, reads the raw logs itself and pastes lines from them, or gives no per-finding fix.
