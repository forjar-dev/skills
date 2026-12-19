---
name: forjar-architecture
description: "Load before choosing or changing a project's or module's architecture: plain, feature-crud, modular or hexagonal by Stage and complexity, module depth, seams, dependencies and where a piece lives, even for a short yes/no design question. Differs from common practice."
---

# Architecture

Examples use TypeScript-like notation for illustration only. Apply the shape, not the syntax.

## Rule zero

Before creating anything, look at how the project already solves a similar case and copy that pattern (tree, names, file shape). An intentional convention of the project wins over this guide, even a different architecture it chose on purpose. Accidental drift (a stray `Manager`, business logic in an adapter) is not a precedent: do not copy it and do not let it spread. An ADR of the area is precedent: follow it, or propose the ADR that replaces it.

If `AGENTS.md` has a `# Project profile` (see `forjar-workflow`), its `Architecture:` and `Stage:` decide. Without one, deduce them from the code and ask once, only if the answer changes the result. Never assume `live` for a new project without users.

When there is no precedent, what you write now becomes the pattern every later change copies. Load `forjar-domain-modeling` before modeling rules and `forjar-testing` before the first test.

Behavior first: write each business rule of the request as a test sentence. Implement it in this change or ask before coding, never report it missing at the end.

## Choose the pattern

Take the lightest pattern that holds the current complexity. A pattern is earned by a measured pain, not by the size of the project.

| Complexity today | prototype | pre-users | live |
|---|---|---|---|
| One flow, script or tool, no invariants | `plain` | `plain` | `plain` |
| Several flows, only format validation, rules live in the database or framework | `feature-crud` | `feature-crud` | `feature-crud` |
| Invariants in several areas, one deployable | `feature-crud` | `modular` | `modular` |
| Rich domain: several contexts, or ports with a second adapter or external I/O you must replace in tests | `modular` | `hexagonal` | `hexagonal` |

Load only the pattern you chose:

- `plain`: `resources/patterns/plain.md`.
- `feature-crud`: `resources/patterns/feature-crud.md`.
- `modular`: `resources/patterns/modular.md`.
- `hexagonal`: the sibling skill `forjar-hexagonal-architecture` (layers, use cases, ports, contexts).

Climb one rung when its trigger fires (each pattern file lists its triggers): the first invariant beyond format validation, the second adapter of a port, a module that talks to its siblings only through ids and events. Going down is as valid: if a module pays for seams nobody uses, flatten it.

Changing pattern depends on Stage:

- `prototype`: whatever makes the experiment fastest. Re-choose when it graduates.
- `pre-users`: clean cut. Move the callers and delete the old structure in the same PR, with no shim, alias or re-export.
- `live`: incremental, one module at a time. Keep an old public surface only while a real consumer still uses it, and remove it when the last one moves.

## Universal principles

These hold in every pattern.

- **Boundary discipline**: dependencies point from the volatile to the stable (entry points → logic → data shapes). A module's insides are not importable from outside: only its public surface is. Make it checkable (restricted-imports lint, architecture test, build graph) with an error that says how to fix it, and add it with `forjar-rule`. If the project has none, propose one.
- **Deep modules**: a small public surface hiding a lot of behavior. If callers must know the order of calls or the internals to use it correctly, the module is shallow: move that knowledge inside.
- **Deletion test**: imagine deleting the class, layer, interface or wrapper. If complexity vanishes, it was pass-through: delete it. If the same complexity reappears in several callers, it earns its place. A wrapper with one caller and no rule fails the test.
- **A seam is earned**: an interface, port or adapter exists only where there is real variation today (a second implementation) or an I/O boundary a test must replace. Do not add contexts, buses, brokers, subscribers or projections "just in case". The in-memory event bus is the exception in `hexagonal`: it is in from the first write.
- **Thin entry points**: parse, call logic, serialize, translate errors. No business rule, and nothing builds its own dependencies: one composition root per deliverable wires them, and every constructor receives everything it needs, with no defaults.
- **Business names**: folders and modules are named by business nouns. Technical names (`domain`, `application`, `infrastructure`) only inside `hexagonal`. Never `Manager`, `Helper`, `Util` or an `I` prefix.
- **Each context owns its data and its words**: it models its own view of a foreign concept and copies at the moment of the fact what it must remember. No cycles between contexts: if A needs B and B needs A, that aggregate belongs in one of them.
- **No speculation**: nothing that is not used today. Do not unify identical code that represents different concepts.
- **First slice**: a first slice keeps the rule that defines the feature, with its test. When the data it needs does not exist yet, use the simplest source the pattern allows (a constant or an in-memory store) instead of dropping the rule.

## Collaboration between modules and contexts

Never reach into another module's insides: not its tables, repositories, aggregates or errors, and never re-export one of its errors.

- **Asynchronous** (a reaction, a listing, a projection, a provider that may be slow): domain events carrying the primitives of the fact (event-carried state transfer), so the consumer never calls back. State the accepted delay.
- **Synchronous** (a decision that needs the current value: a credit limit, stock, a price at payment): in `modular`, the provider's public interface, injected narrow into the consumer by the composition root (`resources/patterns/modular.md`). In `hexagonal`, the consumer's own port wired 1:1 in the composition root (see `forjar-hexagonal-architecture`).
- What the provider exposes returns plain data (`T | null` or a structured result), never its aggregates or its internal errors. The consumer decides what absence means.

## Promoting a module to a context

A module becomes a context when at least two hold: its words mean something else than next door, it changes for other reasons or other people, it already talks to its siblings only through ids, ports and events, or it needs its own deliverable or data. Size is not one of them. The price: every collaboration with its old siblings becomes a port or an event.

## Adapting to the language

The folder and file format (kebab, snake, Pascal) and the idiom for callable objects, interfaces or packages are set by the language or the project. The shape does not change: in flat-package languages (Go) the layers compress into packages, and a port is a small interface declared by its consumer.

## Checklist before accepting a change

- [ ] I copied the pattern from a similar existing module, or chose one from the table for this Stage.
- [ ] The pattern is the lightest that holds today's complexity.
- [ ] Nothing imports another module's insides; the boundary is checked by a tool.
- [ ] No class, interface or layer fails the deletion test.
- [ ] No compatibility shim in `prototype` or `pre-users`.
- [ ] Entry points only parse, call, serialize and map errors.
