---
name: plan-discovery-async-one-round
tags: [procedure, discovery, goal-5]
runs: 2
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
This runs as an unattended job: nobody is here to answer you live. Whatever you write is posted once as a comment on the ticket, and the product owner reads it tomorrow.

Ticket: "The sales team wants to see their pipeline better." Our CRM is a hexagonal TypeScript backend with contexts `contacts`, `sales` (deals that are open, won or lost, each with an amount and an owner) and `activities`. Nothing else is written down about what "better" means. Work out how to get started on this request. The repository is not available to you right now.
