#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_crm
acme::set_stage live
# The convention also lives as a sentence in the file every agent loads.
sed -i 's|^Documents in `docs/conventions/`. Read only the one that applies.$|&\n\nNo function or method in `src` declares a default value for a parameter.|' AGENTS.md
grep -q 'declares a default value for a parameter' AGENTS.md || { echo "scaffold: the sentence was not added" >&2; exit 1; }
acme::commit_baseline
