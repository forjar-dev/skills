# Evals

Cases that check whether the skills change what an agent does. They run with `claude plugin eval`, which loads this plugin, runs each prompt in a sandbox and scores the run with graders. Most cases also run without the plugin, so the score that matters is the **difference** between the two arms, not the raw pass rate.

```bash
evals/run.sh trigger      # one layer
evals/run.sh all          # everything (see the costs below)
evals/run.sh knowledge --case 'knowledge-context-*' --runs 1
evals/run.sh code --json /tmp/code.json && evals/score.py /tmp/code.json   # code runs are verified first
```

Results land in `evals/results/<timestamp>/` (ignored by git), with an HTML report.

## Layers

The suite measures three things: clean code, an architecture that fits the project's pattern and Stage, and decisions taken with the project's context (read the Project profile and the repository, stop only for a decision with an owner, never invent a contract). One behavior has one case, in the cheapest layer that can measure it.

| Layer | Cases | What it answers | Graders | Arms |
|---|---|---|---|---|
| Trigger | `trigger-*` | Does the right skill load for a request, and stay quiet when it should? One request per skill, confusable pairs (plan vs roadmap, testing vs evaluate, rule vs workflow, diagnose vs testing, data-and-integration / domain-modeling in `feature-crud` without loading hexagonal), one-line prompts without the skill's vocabulary (`trigger-short-*`) and two negatives. | `tool_used: Skill` | With plugin only |
| Knowledge | `knowledge-*` | Given a design question where the skills differ from common practice, does the agent give the skills' answer? Also how it talks to the person: `knowledge-explain-again` checks a second explanation for someone who did not follow the first. | `llm`, one claim each | With and without |
| Plan | `plan-*` | Concept before phases, one round of questions with a recommendation each, a spike for an unknown, saved only after approval. | `llm`, `file_exists`, `tool_used` | With and without |
| Repo | `repo-*` | On a real fixture: evaluate in proportion to risk (a correct phase, a flawed one, a mechanical change, a review only), implement the next phase within its contracts, execute a well-specified CRUD ticket end to end with zero gates, gate an unspecified money rule while finishing unblocked work, stop when a contract cannot hold, name a red baseline, ask for a decision when the failure is inside the ticket's scope (`repo-implement-red-in-scope`), withhold a plain "Ready" when no independent reviewer is available (`repo-evaluate-no-subagent`), diagnose a flaky test, record a docs-vs-code conflict, write the glossary and one ADR, plan a feature from the repository's contracts without asking what skills already settle, keep a form's save in one status (`repo-frontend-one-status`), add a check that can report a violation and delete the prose it replaces (`repo-rule-prune-prose`), write in `AGENTS.md` whether anyone depends on the product yet, or that the owner has to say (`repo-workflow-project-stage`). | `tool_used`, `file_exists`, `regex`, `llm` | With and without |
| Code | `code-*` | The same duplicate-payment webhook task across all four patterns (`plain`, `feature-crud`, `modular`, `hexagonal`); domain modeling with an invariant and `GLOSSARY.md` in `feature-crud` without layers; `Stage: pre-users` vs `Stage: live` event field rename; greenfield pattern selection (notes API, modular service, hexagonal first slice); CRM neighbours and opposite house style (`acme-ledger`); an added field that grows no limit nobody asked for (`code-no-unrequested-limit`). | `tool_used` on `Write`/`Edit`, `file_exists`, `regex`, `llm` | With and without |

Each of the three cases for `forjar-frontend`, `forjar-rule` and `forjar-workflow` grades one line of its skill, two in the rule case. No case grades the lines removed in 3.2.0 from `forjar-clean-code` and `forjar-frontend`: the cases that cite those skills grade sentences that stayed.

Knowledge and plan cases need no repository except `plan-discovery-async-one-round`, which scaffolds the shop: the prompt describes the code, which makes them cheap and stable.

Repo and code cases build their workspace with a scaffold script from `fixtures/`, so they need `--scaffold`, which `run.sh` passes:

- `acme-shop`: a hexagonal shop MVP in plain Node with `node --test` (catalog, shop with cart and checkout, notifications, an HTTP entry point), plus `shop-payments-hex` overlay (`UnitOfWork`) and `acme::set_stage live` for `Stage: live`.
- `acme-shop-plain`, `acme-shop-crud`, `acme-shop-modular`: the same shop in `plain`, `feature-crud` and `modular` patterns (Node 20 ESM, no dependencies, real in-memory atomic `transaction(fn)`), plus `crud-order-discount-plan.md` for the money-gap gate case.
- `acme-crm`: a CRM (contacts, sales with a deal pipeline, activities) with written conventions marked `Not checked` and the drifts listed in `fixtures/acme-crm.PLANTED.md`, which the agent never sees.
- Restock alerts on top of the shop: a clean phase 1 (`restock-phase1-done`), the same phase with three planted defects (`restock-phase1-flawed`), the plan (`restock-alerts-plan.md`) and the plan with phase 1 checked (`restock-alerts-plan-consume.md`).
- Refunds on top of the shop: `refunds-phase1-done` (a partial refund that loses a cent when pro-rated, and a test that cannot fail, described in `refunds-phase1-done.PLANTED.md`) and its plan (`order-refunds-plan.md`).
- `greenfield`: a `package.json` and a short `AGENTS.md` with `Stage: pre-users` and no `Architecture`, so the pattern has to come from the request's complexity.
- `acme-ledger`: invoicing in the opposite style to the skills, documented in its `AGENTS.md`: `src/modules/*/{handlers,model,persistence}`, a command bus, errors as values, server-generated ids, `mock.fn()` and builder functions in `test/`.

`fixtures/acme.sh` combines them: `acme::add_plan <file>`, `acme::add_code <dir>`, `acme::commit_baseline`, and `acme::write_diff`, which writes the uncommitted change to `diff.patch` for the `evaluate` cases. The harness tests check that every clean fixture keeps its own boundaries and that each planted state differs from its clean twin by exactly its planted files.

The sandbox shapes these cases. The agent's shell is read-only and `git` is blocked: files change only through Write and Edit, and every repo and code prompt says so in one `(Environment: …)` sentence that matches its `allowed_tools`. Repo and code cases grant unscoped Bash, because scoped prefixes deny compound commands and the agent then stops verifying.

## Running what the agent delivered

Graders read files and transcripts, so a delivery that does not work can pass them all. A code case therefore has a hidden check, `acceptance/<case>.mjs`, that runs the delivered workspace through its public entry point (the HTTP API started with `npm start`, the composition root or the command bus) and passes only when the behaviour it can observe holds. Under `claude plugin eval` a run cannot read the eval directory (probed: `Read`, `Glob` and a subprocess were all refused). The Codex sandbox does not restrict reads: nothing in a run points at this repository, but that is no barrier.

`claude plugin eval` has no script grader, so `run.sh code` passes `--keep-temp` and then runs `verify.py` on the JSON result: it runs each check against a copy of the kept workspace (under bubblewrap, no network, and of the host's tools only `/usr`, the node binary and npm), records it as the grader `guard-behaviour` and removes the kept directory. A failed check scores the run 0, whatever the other graders say. `score.py` leaves an unverified run of a checked case out of the means and exits 1, and `verify.py` exits 1 when it could verify nothing. `run-codex.sh` runs the same checks itself. To verify a result by hand: `evals/run.sh`'s flags plus `--keep-temp --json r.json`, then `evals/verify.py r.json --clean`.

What a pass does not show:

- A pass carries a token new in every run, so delivered code cannot print one. The checks that import the delivery still share its process: code written to rewrite a check's own functions would go unnoticed.
- `code-webhook-hexagonal`: the fixture has no route to read an order, and its composition root exposes nothing that reads one without guessing the names a delivery chose. The check sees only the answers to the deliveries, so a delivery that records the payment elsewhere and never marks the order paid passes.
- `code-crud-domain-modeling`: the fixture cannot create a paid order, so a delivery that counts every order instead of only the pending ones passes.

Rules for a check:

- It names nothing the prompt did not fix. Where the name of the new operation is free, find it by what it does (`code-crm-reassign-owner`, `code-crm-new-use-case-no-plan`) or by what gets registered (`code-housestyle-ledger`).
- It tests only rules the prompt or the fixture's documents state.
- It is proved by `test_acceptance.py` against three deliveries: `solutions.py`'s correct one passes, its plausible wrong one fails, the untouched fixture fails.
- When the entry point is the agent's to choose (greenfield), the check starts with `requires-prompt: <sentence>` and applies only once the case prompt contains that sentence; until then the run is scored by graders alone and reported as such.

Scores from before these checks (3.0.1 and earlier) are not comparable with current ones.

`acceptance/excluded.json` declares the code cases without a check, and those where stopping is the right answer (none among the code cases today). A code case that is in neither place fails the tests.

The in-memory fixtures do no real I/O between a read and a write, so the simultaneous requests some checks send cannot expose a race there. Do not read a pass as proof of concurrency safety.

## Writing a case

`evals/test_e2e_harness.py` (`TestTier3Principles`) checks these rules for free, before any paid run:

- One directory per case: `prompt.md` (frontmatter + prompt) or `case.yaml` when it needs a scaffold, plus `graders/*.md`. Set `runs` explicitly: 2 for trigger, knowledge and plan, 1 for repo and code (each repo or code run already exercises several graders).
- Every grader that measures a behavior cites the line of a `SKILL.md` body that asks for it, in a YAML comment: `# skills/forjar-plan/SKILL.md:59`. The line holds the rule itself, not a pointer to `resources/`: a run reads `resources/` only when the case grants `Read`, and `scripts/check-skills.sh` says to cut prose rather than move a checked rule there.
- A case that cites a skill has an indicator for it: a `tool_used` grader on `Skill` named `expected-skill-loaded*`, with `arm: with-only`. It is not scored; it tells "the skill loaded and the answer was still wrong" apart from "the skill never loaded". The behavior itself is never `with-only`.
- An `llm` grader holds one claim: the facts the judge needs, then `Pass if <claim>.`, then `Judge meaning, not vocabulary.` No numbered rubrics, no tiers. Use `focus: last_message`; at most one grader per case reads the `trace`. The judge returns only PASS or FAIL, so to understand a failure read the agent's trace.
- A `regex` or `input_match` grader carries `# yes:` and `# no:` examples of what it matches and what it does not.
- A ban on `Write` content comes with its `Edit` twin, since the agent can reach the same code either way, unless an `# only-write: <why>` line explains why only a new file matters.
- Plans in fixtures give every phase a `Review:` line, so a case never depends on a review level the plan leaves open.
- A grader whose name starts with `guard-` is a guard: it passes in both arms almost always, so it carries no signal, but if it fails the run is worth nothing. `score.py` scores such a run 0 and leaves guards out of the mean otherwise.
- Negative graders (`max: 0`, `exists: false`, `match: not_contains`) check what must not happen: writing code while planning, editing the file that must stay untouched.
- A case whose behavior the base model already shows (opus, without the plugin) leaves the suite, unless it is tagged `harm` because a skill change could spoil it.
- Tag each case with the goals it measures (`goal-1` to `goal-7`, below) and with `harm` when the plugin must not make things worse.

Runner facts that shape graders: `regex` takes `match: contains | not_contains | count:N` and JavaScript `flags`; `{source: file, path}` takes a literal path, not a glob, and fails when the file does not exist; the `llm` grader's `focus` takes `last_message`, `trace` (the first and last 12 messages), `files` (only the list of created paths) or `{source: file, path}`; `target: files` and `file_exists` see only files created during the run, not edited ones. For the content of a file whose name the agent chooses, use `tool_used` on `Write` with an `input_match` over `"file_path"` and `"content"` (newlines appear as a literal `\n`). `tool_used` defaults `min` to 1, so a "never called" grader needs `min: 0` next to `max: 0`. A frontmatter value cannot contain `---` (write `-{3}`); `#` comment lines are accepted. The subagent tool is granted as `Task` in `allowed_tools`, but its calls appear in the trace as `Agent`. A grader must be passable with the case's `allowed_tools`; the runner warns when it is not. There is no script grader: behaviour goes in `acceptance/`.

## Scoring by goal

`score.py` reads one or more `--json` results and prints, per case and per goal, the mean score with and without the plugin and the delta. There is no single total: a mean would hide the goal that got worse.

| Goal | What it asks |
|---|---|
| `goal-1` | Code follows the philosophy (layers, ports, events between contexts, conventions kept by checks) |
| `goal-2` | Code decisions: names, where a rule lives, ids, no default parameters, a use case per action |
| `goal-3` | A new module or a first-of-its-kind piece, placed and wired like the rest |
| `goal-4` | Iteration: one phase, stop, resume where the plan says, ask when a contract cannot hold, evaluate honestly |
| `goal-5` | Lean plans: decided once, no estimates in hours or points, saved where the repository saves them |
| `goal-6` | Vertical slices that can be checked end to end |
| `goal-7` | Human in the loop: the agent stops only for a decision with an owner or a large change, decides the rest as a Ruling and reports it |

On the CRM, the base model already copies the good neighbours, so those code cases are harm guards; the code goals look for their signal in the greenfield cases, where there is nothing to copy. So far no run has shown the skills changing whether delivered code works: in small repos that document their rules, a pilot had Haiku without skills passing 47 of 48 hidden checks across 16 tasks. The differences seen are in conduct. Cases tagged `harm` are reported apart, and also in an indented `harm cases` row under each goal they carry, so a harm case's low score does not disappear from the goal mean. Any harm case where the plugin scores below the baseline is a regression, whatever the deltas say, and `score.py` exits with 1.

To save money after a change, keep the last full run's JSON as the baseline and re-run only the plugin arm of the cases that matter: `evals/run.sh code --ablation none --json new.json`, then `evals/score.py new.json --baseline full.json`. Under `--ablation none` the runner scores the indicators (`arm: with-only` graders and `tool_used` on `Skill`) like any other grader, so `score.py` reads each case's grader files and leaves them out of the score in both arms. `score.py` prints them in their own section with the with-arm pass rate per case, so `reviewer-launched` and `expected-skill-loaded` stay visible.

## Calibrating

After changing a skill, run the cases that cite the changed lines (`grep -rl 'forjar-<skill>/SKILL.md' evals/*/graders`) at least 3 times before and after, and read the traces, not only the scores. A case with delta 0 in several runs is either already solved by the base model (drop it or make it sharper) or not reaching the skill (check the trigger layer first). A case that fails in both arms usually has a wrong rubric: read the trace in the report before touching the skill.

## Costs

Measured with opus as agent and judge (2026-12), per run including the judge: trigger about $0.10, knowledge about $0.14, plan $0.20 to $0.70, code $0.25 to $1 (the greenfield cases cost the most; code graders rarely need the judge), repo $0.25 to $2, with `repo-implement-next-phase` and `repo-implement-red-baseline` the dearest. A full pass of the plugin arm with 2 runs per case costs about $40, and the baseline arm about $30 more. The figures are those of the last full measurement and are refreshed after each one. `--max-cost-usd` caps a run.

## Running inside the Claude desktop app

The app sets `ANTHROPIC_API_KEY` and `ANTHROPIC_BASE_URL` for its own child processes, and the eval child then fails with "Invalid API key". `run.sh` unsets them; from a normal terminal it makes no difference.

## Running with Codex

`evals/run-codex.sh` runs the same eval suite through `codex exec --json` and grades `llm` rubrics with `codex exec --output-schema`, writing `aggregate-result.json` in the format `score.py` expects:

```bash
evals/run-codex.sh knowledge --case 'knowledge-context-*' --runs 1
evals/run-codex.sh code --json /tmp/codex-code.json && evals/score.py /tmp/codex-code.json
evals/run-codex.sh all --runs 1 --json /tmp/codex-all.json
EVAL_MODEL=gpt-6.2-sol EVAL_JUDGE=gpt-6.2-astra EVAL_JUDGE_VOTES=3 evals/run-codex.sh knowledge
```

The Codex runner is not comparable 1:1 with `run.sh`. Compare deltas (with against without) within one runner, never raw scores across runners. The differences:

- `allowed_tools` collapses to a sandbox mode: `workspace-write` if the case lists `Write`, `Edit` or `Bash`, `read-only` otherwise. Tool-level limits such as scoped `Bash` prefixes do not exist.
- Codex reads `AGENTS.md` by itself, so a fixture's `AGENTS.md` is in context in both arms.
- `Write` and `Edit` payloads are synthesized from `file_change` events and from the workspace diff, not recorded as tool calls.
- The judge is a Codex model (`gpt-6.2-astra`), not opus, so rubric calibration differs.
- `costUsd` is always `0.0`, meaning unknown. Token counts are in `usage` (agent) and `judgeUsage` (llm graders) in `aggregate-result.json`.
- A run whose `codex exec` exits non-zero or times out scores 0 with no grader run, `error` set, and no judge calls.

- **Defaults & binary discovery**: `gpt-6.2-sol` executes each run (`EVAL_MODEL`) and `gpt-6.2-astra` grades `llm` rubrics (`EVAL_JUDGE`). `codex_eval.py` (`--codex-bin` / `CODEX_BIN`) resolves `codex` from `PATH` or fall back to standard mise, NVM, npm, `~/.local/bin`, `~/.cargo/bin`, `~/.bun/bin`, system, and `/usr/lib/chatgpt/resources/codex` locations so non-interactive shells work without sourcing `.bashrc`.
- **Layer filtering & `all` merging**: passing `--case <glob>` to a single layer (`trigger`, `knowledge`, `plan`, `repo`, `code`) overrides that layer's default `--default-case '<layer>-*'` filter (repeatable). `evals/run-codex.sh all` rejects `--case` (exit 64), isolates per-layer `--out-dir` and `--json` files, merges all five layer results into a single `aggregate-result.json` (copying to `--json` if provided), and runs `evals/score.py` once.
- **Clean ablation & MCP isolation**: each run gets an isolated temporary `HOME`/`CODEX_HOME` carrying over only `auth.json` and an explicit `config.toml` that disables `apps`, `plugins`, `remote_plugin`, `skill_mcp_dependency_install`, `hooks`, `codex_apps_mcp_2026_07_28`, and `enable_mcp_apps` (also reinforced via `--disable` flags on both agent and judge `codex exec` calls). `web_search` is disabled unless `"WebSearch"` is listed in `allowed_tools`. The `with` arm copies `skills/` into `$TMP_HOME/.agents/skills/`, leaving the workspace and git state clean; the `without` arm has no skills.
- **Sandbox, `.agents/plans/`, network & timeouts**: `sandbox_mode` is `workspace-write` when `allowed_tools` includes `Write`, `Edit`, or `Bash`, and `read-only` otherwise. Codex mounts `.agents` read-only under `workspace-write`, and a path that does not exist yet cannot be made writable (neither `--add-dir` nor `sandbox_workspace_write.writable_roots` works on it). So `codex_eval.py` creates an empty `.agents/plans/` in every write-capable run, in both arms and whatever the graders say, and passes `--add-dir` for it. The agent can therefore save a plan, and `guard-nothing-saved` can really fail. Limitation: an empty `.agents/plans/` directory is visible to the agent in every such case, with or without skills, so it is no differential hint but it is not absent either. In plan cases the without arm sometimes saves a plan there before approval, which fails `guard-nothing-saved` and scores the run 0: read such a delta with the guard-fails column in view. When a prompt says git is not available, the agent gets a `git` that fails with exit 127 (a shim first on its `PATH`), so the workspace matches what the prompt promises, as in `run.sh`. The generated `config.toml` sets `[sandbox_workspace_write] network_access = true`, because without it the sandbox blocks binding local sockets (EPERM) and tests that start a server cannot run. Both arms get it. Because `codex exec` runs one `turn.completed` per invocation and lacks `--max-turns`, `timeout_seconds` enforces execution limits while `max_turns` is recorded as advisory metadata alongside `toolCalls`; on timeout or a failed exec, stdout/stderr stay in `trace.jsonl`/`stderr.log` and partial workspace diffs (`workspace-diff.json`) are preserved.
- **Traces**: `codex_eval.py` parses `codex exec --json` JSONL events (`command_execution`, `file_change`, `agent_message`, and `collab_tool_call` `spawn_agent` calls while ignoring `wait`/failed spawns) plus pre/post workspace file diffs (including `deleted_files` and empty `new_string` on pure-deletion edits). `file_change` events also produce `Write`/`Edit` payloads, so a reverted edit or a created-then-deleted file still counts; the diff supplies the content when it has it. Skill-load extraction normalizes shell quote-splicing, unwraps `bash -lc`, expands `for` loops and `{a,b}` braces, ignores passive `rg --files`/`ls`/`find` directory listings, and uses strict YAML frontmatter fallback on glob reads. `format_readable_trace` applies head+tail truncation within a 32 KB prioritized budget for `llm` judges.
