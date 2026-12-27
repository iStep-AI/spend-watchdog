# Privacy and security

- Spend Watchdog runs on your own machine. It makes no network calls, sends no telemetry and needs no API key.
- It reads your agent session logs and keeps only numbers: tokens, model, time, tool name, and a short hash of each tool input.
- Prompts, replies and file contents are never stored or printed. File paths and tool inputs become hashes while parsing.
- The report does show project folder names. Review it before you share it.
- Found a security problem? Use "Report a vulnerability" on the Security tab of this repo (private) instead of opening a public issue.
