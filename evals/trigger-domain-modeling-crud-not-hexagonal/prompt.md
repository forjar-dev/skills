---
name: trigger-domain-modeling-crud-not-hexagonal
tags: [trigger, confusable, skill-domain-modeling]
runs: 2
max_turns: 3
timeout_seconds: 120
---
In our `feature-crud` orders app (`orders.service.ts`, `orders.queries.ts`), we are adding our first business invariant (a customer's unpaid orders cannot exceed their credit limit) and the team keeps calling it both "balance" and "credit exposure". Where should the rule live and how should we settle the term?
