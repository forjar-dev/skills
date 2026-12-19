---
name: forjar-roadmap
description: "Load before splitting an epic or backlog into scopes and tickets, ordering or cutting work, answering when something will be ready without estimating, or deciding after a release. Its answers often differ from common practice."
---

# Roadmap

YAGNI and KISS applied to the plan. This skill decides what to build, how much enters and in what order. How one scope is planned is `forjar-plan`; how it is implemented is `forjar-implement`. Understanding a loose request or an unfamiliar area first is `forjar-discovery`; its 'do not build' lands here.

## Rule zero

The team's tool and habits win: Linear, Jira, GitHub Issues or a markdown file, with their states, labels and templates. Read a few recent tickets and copy their shape; if they cannot be read, say so and use the minimum ticket of step 3. Never add a field, a state, a label or a meeting. Read `Stage` in the `# Project profile` of `AGENTS.md` (`forjar-workflow`) and adapt: without users there is no rollout machinery.

## Stance

- **The plan is a hypothesis.** Working software in users' hands is the only progress. The plan is replaced when facts contradict it.
- **Maximize the work not done.** Every item names the outcome it serves. One that cannot is deleted, not parked.
- **Outcome over output.** A bet is a behavior change with a number, not a feature list.
- **Finish before starting.** Work in progress is inventory. An old item in progress outranks any new one.
- **Fixed scope budget, variable scope.** The bet states what enters and what stays out before it is designed. When the budget is exceeded, scope is cut, never quality.
- **Detail follows proximity.** What is next is sliced, what is later is one line. Nothing is done until it is measured.

## The loop

`frame → cut → scope → map → order → ship → decide`, and again.

### 1. Frame the bet

First check whether not building it is an option. If not (a law, a contract, a security fix), go to "Work that is not a bet". When the user only asked how to break something down, the frame is one line.

```
Outcome       who does what differently, in one sentence
Hypothesis    We believe <change> for <who> will result in <outcome>.
              We will know when <signal> reaches <threshold> over <window of events or users>.
Decision      what happens if it does not: remove, adjust or stop
Scope budget  what enters and what stays out, set before designing. Ask for it;
              never add up the scopes to get it. Never in time units
Riskiest      the assumption that, if false, makes the rest worthless
```

- Write the threshold and the decision before building. Afterwards any number looks like success.
- The signal is already measurable, or measuring it is part of the first scope. If the baseline is unknown, measuring it comes first and the threshold is a change over it, never an invented number.
- Test the riskiest assumption without building when possible: a fake door, a concierge by hand, a prototype, a query on existing data.

Done when: someone outside the team can tell what success looks like and what would make us stop.

### 2. Cut the MVP

- The smallest thing that tests the riskiest assumption with real users: **one user, one job, one path, end to end, deployed and measured.**
- Narrow, not shoddy: cut features, rules, variations and automation (do it by hand), never tests, security or the signal.
- With no path to production yet, the first scope is a walking skeleton: the thinnest piece through every layer, its pipeline and one metric.
- What did not make the cut is one line in Later: not sliced, not ticketed. A breakdown opens with the cut: what is in, what is by hand, what is Later.

Done when: the MVP fits the scope budget and removing any part would make the hypothesis untestable.

### 3. Scope

- **Cohesive vertical scopes.** A scope delivers behavior someone can observe through every layer it needs and lands as **one solid PR**. Bad: "Alerts API", "Alerts UI", "Alerts tests". Good: "A shopper asks for an alert and gets the email when the product is back".
- **Never split sibling operations of one flow** (create/read from update/delete): split by step, rule or interface only when each part is observable alone. Split a scope only for risk, a hard dependency or a point where the user must validate before the rest, never to hit a size.
- **Right-size, not estimate.** A scope fits when one agent session or person can finish it and a human can read its diff in one sitting. That is a filter, never a number on the scope. If the only split is horizontal, keep it whole and say so.
- One scope, one owner, even across backend, frontend and QA: never a ticket per role. Other ways to cut: `resources/techniques.md`.
- A technical ticket is allowed only when it unblocks two or more scopes or removes a named risk, and it says which. Otherwise the enabling work travels in the first scope that needs it.

```
Title       the outcome, as a behavior sentence
Why         the bet it belongs to (a link or one line)
Done when   2 to 5 observable checks with concrete values
Signal      per Stage (forjar-workflow): none in prototype; the event, log or metric that shows it working
Blocked by  hard dependencies only
Out         what this scope deliberately leaves for later
```

Done when: every scope could be demoed alone and none is "part 1 of".

### 4. Map dependencies

- Only **hard** dependencies (cannot be built or verified without the other) are recorded, with the tool's "blocked by" or a `Blocked by:` line. Sharing files is an ordering constraint: different waves.
- A dependency is a cost. Try to remove it first with a contract agreed up front, a reorder, or a seam; a flag only when `Stage` allows it. Techniques: `resources/techniques.md`.

Done when: every "blocked by" is hard and none could be removed with a contract or a reorder.

### 5. Order and parallelize

A scope goes in the first wave where its hard blockers are done; a wave runs at once. Order: what unblocks the most, then what tests the riskiest assumption, then what costs most to delay. The rest waits in Next.

- Scopes run in parallel only on disjoint files with an agreed contract, each verifiable alone. Otherwise sequence them.
- The work-in-progress limit is review capacity, not hands. At each wave's end integrate, learn and re-plan. Each scope names its files, contract and "done when".

Done when: wave 0 is small, every scope in the current wave has an owner, and work in progress fits review capacity.

### 6. Ship and instrument

- Done follows `Stage` (`forjar-workflow`); in `live` it is production with its signal visible. Merged is not done (a plan's `status: done` means merged, not this).
- In `live`: instrumentation is part of the scope: one event per core step plus success, errors of the new path, and one dashboard or query linked from the ticket. Name one guardrail metric that must not worsen.
- `live`: release apart from deploy, with a rollback known before. `pre-users`: ship directly. `prototype`: just run it.

Done when: anyone can answer "does it work?" right after shipping, and in live "is it used?".

### 7. Measure and decide

- When the window closes, apply the decision of step 1: **double down, adjust or remove**, deleting code that did not move the number.
- With little traffic compare before and after, or cohorts, and talk to five users; no fake A/B tests.
- Flow metrics (cycle time, work item age, throughput) inform, never target.
- **When will it be ready?** Never a date or a duration from estimates. Answer with the scopes left, the order, the longest hard chain, and what the first finished scopes taught. Forecast from real throughput once three scopes are done. With no history do not invent one.

Done when: the decision is written next to the bet and the roadmap reflects it.

## The roadmap

One page, three horizons: **Now** (bets in progress, one to three: framed, scoped, in waves), **Next** (what starts if Now finished: outcome and scope budget, not sliced), **Later** (options without evidence: one line plus the fact that would bring it forward, pruned each time it is touched).

- A date appears only when real and external (a contract, a regulation), marked as such.
- Triage of a backlog: one argued verdict per item (Now, Next, Later, deleted). Carried-over estimates are discarded.
- Choosing what enters Now: does it serve the goal; what is lost without it against its scope budget; first what teaches most. Argue the top three in a sentence each.
- Use the tool's own vocabulary (`resources/techniques.md`). Agree scopes and order before publishing and check duplicates; publishing follows `forjar-workflow/resources/decisions.md`.

## Work that is not a bet

| Kind | Treatment |
|---|---|
| A defect that hurts users or data | Fixed now, ahead of any bet, as a scope with checks and a signal |
| An obligation (law, contract, security fix) | The smallest version that complies, with a checkpoint early enough to cut scope. Its longest chain starts first |
| Technical work (rewrite, migration, upgrade) | Names the measured problem and the number that shows it solved; otherwise deleted |

Worked bet: `resources/example.md`. Origins of these rules: `resources/lineage.md`.

## What is not done

- Story points, time estimates, velocity targets; dates derived from estimates.
- Scoring spreadsheets fed with invented numbers.
- Horizontal or phase tickets ("backend", "QA"), or a last wave for tests.
- Flags, rollout or shims for a project without users.

## Checklist

- [ ] Does the bet state outcome, threshold, window, scope budget and what happens if missed?
- [ ] Was the riskiest assumption tested in the cheapest way?
- [ ] Is each scope cohesive, one PR, with observable checks, a signal and no duration written on it?
- [ ] Are only hard dependencies recorded, each one tried for removal?
- [ ] Does the breakdown open with the cut, with wave 0 a user step end to end, and is rollout adapted to `Stage`?
