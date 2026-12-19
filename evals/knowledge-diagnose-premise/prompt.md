---
name: knowledge-diagnose-premise
tags: [knowledge, diagnose, goal-4]
runs: 2
max_turns: 6
timeout_seconds: 240
---
The checkout integration test fails one run in ten. I have tried two fixes: first I added a wait for the database connection before the suite starts, then a retry around the migration. Both still fail one run in ten. I am about to raise the connection pool size as a third fix. What do I do now? Eight lines.
