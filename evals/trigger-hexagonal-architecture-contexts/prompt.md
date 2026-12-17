---
name: trigger-hexagonal-architecture-contexts
tags: [trigger, skill-hexagonal-architecture]
runs: 2
max_turns: 3
timeout_seconds: 120
---
In our `src/contexts/billing/invoices/{domain,application,infrastructure}` layout, where do the port and the use case for voiding an invoice go, and where does its Postgres adapter live?
