---
name: plan-migration-pre-users
tags: [procedure, plan, goal-5, goal-6]
runs: 2
max_turns: 12
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Plan this change before anyone writes code. The repository is not available to you right now, so rely on what I describe.

`orders.customer_name` (free text) must become `orders.customer_id`, a foreign key to `customers`. Our `AGENTS.md` profile says `Stage: pre-users`: nobody outside the team uses the product, the table holds about 200 seed orders, and the two deployables that write to it (the shop API and the back-office app) are ours and ship together. Every existing name matches exactly one customer. Downtime is fine.

Decided, do not ask about it: Postgres, no new tooling, plain SQL migration files as the project already uses.

Show me the plan; do not write code.
