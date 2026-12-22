# Bootstrap a repository for agents

Use when a repo has no `# Project profile`, or when starting a project. The goal: one short block plus a verification command that really runs, so every skill starts from facts.

## Steps

1. **Read before asking.** Look at the lockfile, `package.json` / `Makefile` / `justfile`, CI workflow, folder tree, README and git history. Collect: language and package manager, how tests and lint run in CI, whether anything is deployed or has external consumers.
2. **Deduce `Stage`.**
   - `prototype`: spike or experiment, nobody depends on it, can be thrown away.
   - `pre-users`: real product being built, no external users or consumers yet (no one would notice a breaking change or downtime).
   - `live`: at least one external user or consumer relies on it. Evidence: a deployment, released versions, public API, customer data.
   - If the evidence is mixed, ask one question: "does anyone outside the team depend on this today?" Never default to `live` for a project without users.
3. **Deduce `Architecture`** from the tree with `forjar-architecture` (the selector table). Name what exists, not what you wish for. Use `custom (<doc>)` only when the project has its own documented structure.
4. **Find the real verification command.** Take the one CI runs. Run it. Record the fast local variant (changed files, affected tests) as `Verify:` and the full one as `CI:`. If a command fails on a clean checkout, say so in the report instead of writing it down as working.
5. **Interview the repo, not the user.** Fill `Run` and `Observe` from package scripts, Makefile, README, compose, CI and dashboard config before asking anyone. Run: command, ports, env, seed data, and the signal that means usable, not "process up". Observe: the query that shows one request or one error class. Reuse an existing harness to drive the app. Ask only for what you cannot read: credentials and access. Leave a field out rather than guess.
6. **Set `Decisions`** from CODEOWNERS, CONTRIBUTING, the PR template and branch protection: who owns product, money, security and data, where decisions are asked, what an agent may publish. Ask only what none of them says, in the same single question as `Stage`. Leave it out rather than guess: without it, agents publish nothing on their own.
7. **Set `PR Artifacts`**: `github` only if `gh pr-artifact` is installed and the repo is on GitHub; otherwise `inline`.
8. **Write the block** at the top of the root `AGENTS.md`, with the sections from `forjar-workflow` (`# Useful commands`, `# Architecture` — adding only the pattern block matching `Architecture:` from `resources/pattern-blocks.md`, `# Documentation`, `# Working`). Keep the file near 50 lines and point to docs instead of copying them.
9. **Add the missing floor** from `resources/scaffolding.md` only if the verification command does not exist yet (one test, lint, CI loop).

## Example

```
# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: npm run check:fast · CI: npm run check
- Run: docker compose up -d && npm run dev · ready when GET /health returns 200 with seed data loaded (details: README)
- Observe: docker compose logs api; one request by its id with `docker compose logs api | grep <request-id>`
- Decisions: owners product, money, security → maintainers (CODEOWNERS) · ask in the issue · may publish branch, draft PR
- PR Artifacts: github (gh pr-artifact)
- Domain docs: GLOSSARY.md, docs/conventions/
```

## Done when

- The block exists, every field is a fact checked in the repo or answered by a person.
- `Verify` and `CI` were executed and their real result is known.
- No section of `AGENTS.md` repeats what a check or a doc already holds.

## Update it when

`Stage` changes (first external user, first release, first consumer of a public contract) or the pattern changes. Update the block in the same PR as the change that makes it stale, and apply the matrix of `forjar-workflow` from then on.
