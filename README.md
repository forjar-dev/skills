# forjar-skills

[![skills.sh](https://skills.sh/b/forjar-dev/skills)](https://skills.sh/forjar-dev/skills)

Language-agnostic engineering skills for coding agents: architecture by pattern, domain modeling, naming, testing, data and integration guarantees, frontend, how to decide, delegate and evaluate work with an agent, and how to decide what to build and in what order.

They follow the [Agent Skills](https://skills.sh) format and work with Claude Code, Codex, Cursor and any agent the `skills` CLI supports.

These skills are part of [Forjar](https://forjar.dev/en/?ref=github), open source tools for working with coding agents. [Forjar Bots](https://github.com/forjar-dev/bots) runs bots on the coding CLIs you already have.

## Install

All skills:

```bash
npx skills add forjar-dev/skills
```

A single skill, for a given agent:

```bash
npx skills add forjar-dev/skills --skill forjar-testing -a claude-code
```

### As a Claude plugin

In Claude Code:

```bash
/plugin install forjar-skills --marketplace forjar-dev/skills
```

In the Claude app, go to Customize → Plugins → Add → Add marketplace, enter `forjar-dev/skills`, then install the `forjar-skills` plugin.

## Skills

| Skill | Covers |
|---|---|
| `forjar-architecture` | Choosing the pattern by `Stage` and complexity (plain, feature-crud, modular or hexagonal), module depth, seams, dependencies and where a piece lives |
| `forjar-hexagonal-architecture` | Contexts and domain/application/infrastructure layers: use cases, ports and adapters, entry points, composition root and synchronous collaboration between contexts without bridge classes |
| `forjar-domain-modeling` | Business rules and invariants, ubiquitous language and `GLOSSARY.md`, entities and aggregates, value objects (`Money`), facts and events, named errors, repository and query semantics across every pattern |
| `forjar-testing` | Test pyramid by architecture pattern, test levels, behavior tests, doubles and test data (with Object Mothers and `Mock*` port doubles for `hexagonal`), naming, TDD |
| `forjar-clean-code` | Pattern-aware naming, functions, classes, smells and refactorings, design patterns, simple design |
| `forjar-data-and-integration` | Persistence, transactions (`UnitOfWork` in `hexagonal`), concurrency, idempotency, webhooks, outbox and inbox, event delivery and broker ladder, caching, read models, projections, schema migrations by `Stage` |
| `forjar-frontend` | How much architecture a client needs, components, state, UI tests, CSS architecture, accessibility |
| `forjar-workflow` | The decide, delegate, evaluate loop, the `# Project profile` in `AGENTS.md` (Stage, Architecture, Verify, Run, Observe, Decisions, PR Artifacts), memory layers, specs, commits and scaffolding |
| `forjar-discovery` | Making a loose request or an unfamiliar area explicit before planning: facts found, one round of decisions with recommendations, terms in `GLOSSARY.md`, hard-to-reverse choices as ADRs, and a hand-off to plan or roadmap |
| `forjar-diagnose` | Finding the cause of a failure nobody understands: count and split the symptom, a signal that can go red, three to five falsifiable hypotheses, a confirmed cause with its counterfactual, and the first-look signal that would have shown it, handed to `forjar-rule` |
| `forjar-plan` | A short Concept validated first, then approved plans with decisions, vertical phases, public contracts, migrations by `Stage` and resumable state |
| `forjar-implement` | Implement an approved phase or a self-contained ticket, verify its contracts and record the outcome and next step |
| `forjar-evaluate` | Review of completed changes on three separate axes (contracts, architecture and standards, adversarial proof), a short PR (Problem, Summary, Merge Danger) and evidence as PR Artifacts (`gh pr-artifact`, with an inline fallback), or a review-only pass on someone else's change |
| `forjar-rule` | Turning a convention into a check that fails in seconds: the lowest mechanism that covers it completely and precisely, an exemption list for old code that only shrinks, seen failing then passing, a short doc for the why. Also harvests the conventions a repository already follows and, in Recurrence mode, turns a class that happened twice, or a diagnosed incident, into a check |
| `forjar-roadmap` | Lean planning without bureaucracy, for any ticket tool: bets with a hypothesis, a scope budget instead of time, cohesive vertical scopes that land as one solid PR, dependencies, waves, instrumentation, iterating on data |

Every skill starts from the same rule: the project's existing convention wins. A skill only decides when the project has no precedent.

The skills define engineering criteria. The project or harness decides how to delegate, review and deliver work. What an agent may publish follows `skills/forjar-workflow/resources/decisions.md` (Publishing).

## Also in this repo

- [PHILOSOPHY.md](PHILOSOPHY.md): the reasoning behind the skills, the default choices and what is deliberately avoided. Spanish version: [FILOSOFIA.md](FILOSOFIA.md).
- [docs/roadmap-lineage.md](docs/roadmap-lineage.md): where the rules of `forjar-roadmap` come from, for when someone pushes back.
- [AGENTS-snippet.md](AGENTS-snippet.md): a neutral always-on core to paste into a global `AGENTS.md` or `CLAUDE.md`. The block per architecture pattern that `forjar-workflow` adds to a repository's `AGENTS.md` is in [pattern-blocks.md](skills/forjar-workflow/resources/pattern-blocks.md).
- [evals/](evals/README.md): the cases I use to check that each skill fires and what the agent then does, running the code it delivers. The few numbers so far, with their sample sizes, are in the [3.1.0](docs/releases/v3.1.0.md) and [3.2.0](docs/releases/v3.2.0.md) release notes. They do not show that the skills make code more correct, so treat the rules as my judgment and argue with it. An open benchmark comes next.
- [scripts/check-skills.sh](scripts/check-skills.sh): the repo's own guards (limits, references, counts, versions). `scripts/check-skills.sh` runs in CI; run it before a PR.

## License

[MIT](LICENSE)

Much of the architecture and code side of this I learned from [Codely](https://github.com/CodelyTV). Thank you.
