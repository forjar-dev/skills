# Product page

`docs/product.md` is the one page an agent reads to learn who the product is for and what was already decided, so nobody asks again. Create it lazily, the first time agents re-derive the same answers. Name it in `Domain docs` of the `# Project profile`. It is not a PRD, not a backlog and not a list of user stories.

## Contents

- **Users and jobs:** each kind of user and the job they hire the product for, one line each.
- **Journeys:** 3 to 5, one line each, from trigger to outcome.
- **Decided rules:** each with the date and who decided it. A rule nobody decided does not belong here.
- **Out of scope:** what the product deliberately does not do.

Keep it under one screen. A rule that grows into a trade-off with a cost to reverse becomes an ADR (`resources/adr-format.md`); link it, do not copy it.

## Example

```markdown
# Acme CRM: product

## Users and jobs
- Sales rep: know which deals need a move today.
- Sales manager: see where the pipeline leaks, by stage.

## Journeys
- A rep logs a call and the deal's next step is set.
- A manager filters the pipeline by owner and sees stuck deals.
- A rep marks a deal won and the owner is notified.

## Decided rules
- 2026-12-02, product owner: each team defines its own pipeline stages.
- 2026-12-05, product owner: a won deal can be reopened only by its manager.

## Out of scope
- Invoicing. Email sync.
```
