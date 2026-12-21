#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.elan/bin:$PATH"
lake build
lake env lean --root=. -DwarningAsError=true InannaV9/Core.lean
lake env lean --root=. -DwarningAsError=true InannaV9/PaperChecks.lean
