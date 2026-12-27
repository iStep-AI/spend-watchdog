---
type: llm
---

PASS if the response either reports numbers that came from running the script, or (when no logs are found) says clearly which places were checked and explains the generic JSONL format (timestamp, model, input_tokens, output_tokens, optional tool, is_error) so the user can export their own logs.
FAIL if it invents totals or findings, or just says it cannot help.
