---
name: trigger-data-and-integration-crud-not-hexagonal
tags: [trigger, confusable, skill-data-and-integration]
runs: 2
max_turns: 3
timeout_seconds: 120
---
In our `feature-crud` orders API (`orders.routes.ts`, `orders.service.ts`, `orders.queries.ts`), a Stripe webhook sometimes arrives twice and marks the order paid twice. How should we make it idempotent?
