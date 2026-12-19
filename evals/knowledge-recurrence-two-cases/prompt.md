---
name: knowledge-recurrence-two-cases
tags: [knowledge, rule, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
Two PR reviews this month flagged the same thing: a use case calling `new Date()` directly instead of receiving a clock, which made its tests flaky. I fixed both, and I have both review comments. The repo uses ESLint and an AGENTS.md of about forty lines. What do I do so it stops happening? Eight lines.
