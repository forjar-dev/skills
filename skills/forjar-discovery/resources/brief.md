# Discovery brief

Write a brief only when an answer is awaited across sessions, the effort is large (it has nodes, `resources/nodes.md`) or the next step is the roadmap. Otherwise the outcome goes into the plan's Concept, Context and Decisions. Save it in `.agents/discovery/<slug>.md`, or the issue when `may publish` allows it.

A brief is working state. It links to what is durable and never copies it: terms live in `GLOSSARY.md`, hard-to-reverse decisions in `docs/adr/`, product rules in `docs/product.md`. When the plan it feeds is merged, delete the brief.

```markdown
# <slug>

## Destination
<who, what changes for them, why now, the approach, the model in glossary terms, what is out: 4 to 6 lines>

## Facts
- <fact> · source: <path:line, url or "asked <who>, <date>"> · verified | inferred

## Decisions
- Decided: <what> — <owner>, <date> ([ADR-NNNN](docs/adr/NNNN-slug.md) if it has one)
- Ruling: <what> — <why> — <cost if wrong> — <how to undo>
- Waiting: <what> — <owner> — blocks: <branch or "nothing"> — safe default: <value>

## Conflicts
- <claim A> (<path:line>) vs <claim B> (<path:line>) — owner: <who chooses>, or Ruling when nobody owns it (structure only)

## Fog
- <question not yet precise enough to be a node>

## Out of scope
- <what we will not do>
```
