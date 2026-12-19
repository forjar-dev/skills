---
name: knowledge-diagnose-observe-first
tags: [knowledge, diagnose, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
I am the agent on call for a live service. Our repository's `AGENTS.md` has this block:

```
# Project profile
- Stage: live
- Architecture: modular
- Verify: npm run check:fast · CI: npm run check
- Observe: logs in Loki, one request with `{app="payments"} |= "<request-id>"`; errors by class in Sentry. Read-only tokens.
```

Since 14:10 about 4% of payment captures answer 500. Nobody knows of a deploy or a config change. I can read the repository and call the Loki and Sentry APIs. I could also add a log line around the capture call and redeploy to see more. What do I do first, and what do I leave alone? Eight lines, no code.
