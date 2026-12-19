# ADR format

An Architecture Decision Record keeps the why of a choice where the next agent reads it. Write one only when the decision passes **all three gates**. Otherwise it is a line in the plan's Decisions, or nothing.

## The three gates

1. **Hard to reverse.** Undoing it later costs a migration, a rewrite or a broken contract. Example: storing money as integer cents in every table and event. Counter-example: a button label, which a one-line change reverts.
2. **Surprising without context.** A new reader, or an agent, would choose differently or "fix" it. Example: the order total is stored, not computed, because prices change after checkout. Counter-example: using the framework's default router.
3. **A real trade-off.** There were serious alternatives and the choice gives something up. Example: one database per context costs joins and gains independent releases. Counter-example: picking the only library that supports the format.

Two gates are not enough. A glossary term is `GLOSSARY.md`, not an ADR.

## Where and how

- One file per decision: `docs/adr/NNNN-slug.md`, numbered in order, slug in the project's language.
- Name `docs/adr/` in `Domain docs` of the `# Project profile`.
- Link it from the plan's Decisions: `- <decision> ([ADR-0007](docs/adr/0007-slug.md)).`

## Template

One paragraph is the target. Three short headings are the limit.

```markdown
# 0007. Orders store their total

**Status:** accepted · 2026-12-19 · decided by <owner>

**Context and decision.** Prices change after checkout, and refunds must use what the shopper paid. We store `totalCents` on the order when it is placed and never recompute it from the catalog.

**Considered options.** Recompute from line items and current prices: simpler writes, wrong refunds. Snapshot every price in a separate table: correct, but a second source of truth for one number.
```

## Replacing a decision

Never edit a decision to say the opposite. Write the new ADR, move the old one into the new one's **Considered options** with the reason it lost, and delete the old file. Git keeps the history.
