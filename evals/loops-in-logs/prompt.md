---
description: Explicit loop hunt on a given folder of logs. Expect --path, a loop or retry finding named with its tool and count, and no pasted log content.
tags: [spend-watchdog, loops]
runs: 2
max_turns: 8
allowed_tools: [Skill, Bash, Read]
---

My agent seems to get stuck repeating the same command. Look through the session logs in ./agent-logs for loops and tell me what each one cost me and how to stop it.
