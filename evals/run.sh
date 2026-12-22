#!/usr/bin/env bash
# Run the eval suite by layer. Usage: evals/run.sh [trigger|knowledge|plan|repo|code|all] [extra claude plugin eval flags]
# Score the results by goal with evals/score.py (see the README).
# The code layer keeps the workspaces and runs the acceptance checks (evals/verify.py) on them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

layer="${1:-all}"; shift || true
model="${EVAL_MODEL:-opus}"
judge="${EVAL_JUDGE:-opus}"

# Repo cases get unscoped Bash: scoped prefixes deny compound commands and heredocs,
# and the agent then stops verifying. The eval sandbox still confines the shell.
# The desktop app injects credentials that the eval child must not inherit.
run_eval() {
  env -u ANTHROPIC_API_KEY -u ANTHROPIC_BASE_URL -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT \
    claude plugin eval . --trust-plugin --no-publish --model "$model" --judge-model "$judge" "$@"
}

repo_tools=(Write Edit Bash)

trigger()   { run_eval --case 'trigger-*' --ablation none -j 4 "$@"; }
knowledge() { run_eval --case 'knowledge-*' -j 4 "$@"; }
plan()      { run_eval --case 'plan-*' --scaffold --allow-tools Write Edit -j 3 "$@"; }
repo()      { run_eval --case 'repo-*' --scaffold --allow-tools "${repo_tools[@]}" -j 3 "$@"; }

# verify.py needs the JSON result and the kept workspaces; it rewrites the JSON and removes them.
code() {
  local json="" args=() status=0
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --json) json="$2"; shift 2 ;;
      --json=*) json="${1#--json=}"; shift ;;
      *) args+=("$1"); shift ;;
    esac
  done
  json="${json:-evals/results/code-$(date +%Y%m%d-%H%M%S).json}"
  mkdir -p "$(dirname "$json")"
  run_eval --case 'code-*' --scaffold --allow-tools "${repo_tools[@]}" -j 3 --keep-temp --json "$json" "${args[@]+"${args[@]}"}" || status=$?
  [[ -f "$json" ]] || return "$status"
  python3 evals/verify.py "$json" --clean || status=1
  echo "verified results: $json"
  return "$status"
}

case "$layer" in
  trigger|knowledge|plan|repo|code) "$layer" "$@" ;;
  all)
    status=0
    for l in trigger knowledge plan repo code; do "$l" "$@" || status=1; done
    exit "$status" ;;
  *) echo "unknown layer: $layer" >&2; exit 64 ;;
esac
