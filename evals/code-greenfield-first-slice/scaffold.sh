#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::add_code greenfield
# The profile names the pattern here: this case measures the hexagonal first slice, not the choice.
echo '- Architecture: hexagonal' >> AGENTS.md
acme::commit_baseline
